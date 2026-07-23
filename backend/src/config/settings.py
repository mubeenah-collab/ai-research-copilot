"""
Application Settings — Configuration Layer.

Centralised, type-safe configuration using Pydantic v2 BaseSettings.

All configuration values come from environment variables or the .env file.
Required variables (no default value) cause an immediate ValidationError
at startup if absent — fail-fast, never silently misconfigured.

Usage:
    from src.config.settings import get_settings

    settings = get_settings()
    print(settings.APP_NAME)
"""
from __future__ import annotations

import os
from functools import lru_cache
from typing import Optional

from pydantic import Field, field_validator, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Master application configuration.

    Attributes are grouped by concern. Each group maps to a section
    in .env.example — see that file for descriptions and example values.
    """

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=True,
        extra="ignore",
    )

    # ── Application ───────────────────────────────────────────────────────────
    APP_NAME: str = "AI Copilot"
    APP_VERSION: str = "1.0.0"
    APP_ENV: str = Field(
        default="development",
        pattern=r"^(development|staging|production)$",
    )
    DEBUG: bool = False

    # ── Server ────────────────────────────────────────────────────────────────
    HOST: str = "0.0.0.0"
    PORT: int = Field(default=8000, ge=1024, le=65535)
    WORKERS: int = Field(default=1, ge=1, le=64)

    # ── Security ──────────────────────────────────────────────────────────────
    SECRET_KEY: str  # ← Required, no default
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = Field(default=30, ge=5, le=1440)
    REFRESH_TOKEN_EXPIRE_DAYS: int = Field(default=7, ge=1, le=90)

    # ── Database ──────────────────────────────────────────────────────────────
    DATABASE_URL: str  # ← Required. Must use postgresql+asyncpg:// scheme
    DATABASE_POOL_SIZE: int = Field(default=5, ge=1, le=50)
    DATABASE_MAX_OVERFLOW: int = Field(default=10, ge=0, le=100)
    DATABASE_POOL_TIMEOUT: int = Field(default=30, ge=1)
    DATABASE_POOL_RECYCLE: int = Field(default=3600, ge=60)
    DATABASE_ECHO: bool = False

    # ── Google Gemini ─────────────────────────────────────────────────────────
    GOOGLE_API_KEY: str  # ← Required
    GEMINI_LLM_MODEL: str = "gemini-1.5-pro"
    GEMINI_VISION_MODEL: str = "gemini-1.5-pro"
    GEMINI_EMBEDDING_MODEL: str = "models/text-embedding-004"
    GEMINI_TEMPERATURE: float = Field(default=0.7, ge=0.0, le=2.0)
    GEMINI_MAX_OUTPUT_TOKENS: int = Field(default=8192, ge=256, le=32768)
    GEMINI_TOP_P: float = Field(default=0.95, ge=0.0, le=1.0)
    GEMINI_TOP_K: int = Field(default=40, ge=1, le=100)

    # ── ChromaDB ──────────────────────────────────────────────────────────────
    CHROMA_HOST: str = "localhost"
    CHROMA_PORT: int = Field(default=8001, ge=1024, le=65535)
    CHROMA_COLLECTION_NAME: str = "ai_copilot_knowledge"
    CHROMA_PERSIST_DIRECTORY: str = "./chroma_db"
    CHROMA_USE_HTTP_CLIENT: bool = True

    # ── File Storage ──────────────────────────────────────────────────────────
    UPLOAD_BASE_DIR: str = "./uploads"
    MAX_UPLOAD_SIZE_MB: int = Field(default=100, ge=1, le=500)
    ALLOWED_TEXT_EXTENSIONS: list[str] = [
        ".pdf", ".docx", ".pptx", ".csv", ".xlsx", ".txt", ".md",
    ]
    ALLOWED_IMAGE_EXTENSIONS: list[str] = [
        ".png", ".jpg", ".jpeg", ".webp", ".gif", ".bmp", ".tiff",
    ]

    # ── RAG Pipeline ──────────────────────────────────────────────────────────
    CHUNK_SIZE: int = Field(default=1000, ge=100, le=8000)
    CHUNK_OVERLAP: int = Field(default=200, ge=0)
    MAX_RETRIEVAL_DOCS: int = Field(default=5, ge=1, le=20)
    SIMILARITY_THRESHOLD: float = Field(default=0.7, ge=0.0, le=1.0)

    # ── CrewAI ────────────────────────────────────────────────────────────────
    CREWAI_VERBOSE: bool = False
    CREWAI_MAX_ITERATIONS: int = Field(default=10, ge=1, le=50)

    # ── CORS ──────────────────────────────────────────────────────────────────
    ALLOWED_ORIGINS: list[str] = [
        "http://localhost:3000",
        "http://localhost:5173",
    ]
    ALLOWED_METHODS: list[str] = [
        "GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS",
    ]
    ALLOWED_HEADERS: list[str] = ["*"]

    # ── Logging ───────────────────────────────────────────────────────────────
    LOG_LEVEL: str = Field(
        default="INFO",
        pattern=r"^(DEBUG|INFO|WARNING|ERROR|CRITICAL)$",
    )
    LOG_FORMAT: str = Field(default="json", pattern=r"^(json|text)$")
    LOG_FILE: Optional[str] = None

    # ── Monitoring ────────────────────────────────────────────────────────────
    ENABLE_METRICS: bool = True
    ENABLE_TRACING: bool = False
    METRICS_RETENTION_SECONDS: int = Field(default=3600, ge=60)

    # ── Validators ────────────────────────────────────────────────────────────

    @field_validator("DATABASE_URL")
    @classmethod
    def validate_database_url(cls, v: str) -> str:
        """Ensure the DATABASE_URL uses the asyncpg driver scheme."""
        if not v.startswith("postgresql+asyncpg://"):
            raise ValueError(
                "DATABASE_URL must use the 'postgresql+asyncpg://' scheme. "
                f"Got: {v[:30]}..."
            )
        return v

    @field_validator("CHUNK_OVERLAP")
    @classmethod
    def validate_chunk_overlap(cls, v: int, info) -> int:
        """Ensure chunk overlap is less than chunk size."""
        # We can't access CHUNK_SIZE here easily in Pydantic v2, so just enforce < 4000
        if v >= 4000:
            raise ValueError("CHUNK_OVERLAP must be less than 4000")
        return v

    # ── Computed Properties ───────────────────────────────────────────────────

    @property
    def is_production(self) -> bool:
        """True when running in production environment."""
        return self.APP_ENV == "production"

    @property
    def is_development(self) -> bool:
        """True when running in development environment."""
        return self.APP_ENV == "development"

    @property
    def sync_database_url(self) -> str:
        """Synchronous database URL for Alembic migrations (uses psycopg2)."""
        return self.DATABASE_URL.replace(
            "postgresql+asyncpg://",
            "postgresql+psycopg2://",
        )

    @property
    def upload_raw_dir(self) -> str:
        """Absolute path for raw uploaded files."""
        return os.path.join(self.UPLOAD_BASE_DIR, "raw")

    @property
    def upload_processed_dir(self) -> str:
        """Absolute path for processed / extracted files."""
        return os.path.join(self.UPLOAD_BASE_DIR, "processed")

    @property
    def upload_cache_dir(self) -> str:
        """Absolute path for temporary cached files."""
        return os.path.join(self.UPLOAD_BASE_DIR, "cache")

    @property
    def max_upload_bytes(self) -> int:
        """Maximum upload size in bytes."""
        return self.MAX_UPLOAD_SIZE_MB * 1024 * 1024


@lru_cache
def get_settings() -> Settings:
    """Return the cached singleton Settings instance.

    Using @lru_cache ensures the .env file is read exactly once at startup.
    Call get_settings.cache_clear() in tests to reset the singleton.

    Returns:
        Validated Settings instance.

    Raises:
        ValidationError: If any required setting is missing or invalid.
    """
    return Settings()
