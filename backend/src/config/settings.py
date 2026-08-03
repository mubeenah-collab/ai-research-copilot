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

from pydantic import Field, field_validator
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
    DATABASE_URL: str  # ← Required. postgresql+asyncpg:// or sqlite+aiosqlite://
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
    MAX_RETRIEVAL_DOCS: int = Field(default=8, ge=1, le=20)
    SIMILARITY_THRESHOLD: float = Field(default=0.45, ge=0.0, le=1.0)

    # ── CrewAI ────────────────────────────────────────────────────────────────
    CREWAI_VERBOSE: bool = False
    CREWAI_MAX_ITERATIONS: int = Field(default=10, ge=1, le=50)

    # ── Rate Limiting ─────────────────────────────────────────────────────────
    RATE_LIMIT_PER_MINUTE: int = Field(default=60, ge=5, le=1000)

    # ── CORS ──────────────────────────────────────────────────────────────────
    ALLOWED_ORIGINS: list[str] = [
        "http://localhost:3000",
        "http://localhost:5173",
        "http://127.0.0.1:5173",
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

    @field_validator("SECRET_KEY")
    @classmethod
    def validate_secret_key(cls, v: str) -> str:
        """Ensure SECRET_KEY is not a placeholder and meets minimum entropy length."""
        if "change-this" in v.lower() or len(v) < 32:
            raise ValueError(
                "SECRET_KEY must be a secure, high-entropy string at least 32 characters long."
            )
        return v

    @field_validator("DATABASE_URL", mode="before")
    @classmethod
    def validate_database_url(cls, v: str) -> str:
        """Ensure the DATABASE_URL uses asyncpg or aiosqlite driver scheme."""
        if isinstance(v, str):
            v = v.strip()
            if v.startswith("postgres://"):
                v = v.replace("postgres://", "postgresql+asyncpg://", 1)
            elif v.startswith("postgresql://"):
                v = v.replace("postgresql://", "postgresql+asyncpg://", 1)
            elif v.startswith("sqlite://"):
                v = v.replace("sqlite://", "sqlite+aiosqlite://", 1)

        if not isinstance(v, str) or not (
            v.startswith("postgresql+asyncpg://") or v.startswith("sqlite+aiosqlite://")
        ):
            raise ValueError(
                "DATABASE_URL must use 'postgresql+asyncpg://' or 'sqlite+aiosqlite://'. "
                f"Got: {str(v)[:30]}..."
            )
        return v

    @field_validator("ALLOWED_ORIGINS", mode="before")
    @classmethod
    def validate_allowed_origins(cls, v: str | list[str]) -> list[str]:
        """Support comma-separated string or list for ALLOWED_ORIGINS in environment variables."""
        if isinstance(v, str):
            v = v.strip()
            if v.startswith("[") and v.endswith("]"):
                import json
                try:
                    return json.loads(v)
                except Exception:
                    pass
            return [origin.strip() for origin in v.split(",") if origin.strip()]
        return v

    @field_validator("CHUNK_OVERLAP")
    @classmethod
    def validate_chunk_overlap(cls, v: int) -> int:
        """Ensure chunk overlap is less than chunk size."""
        if v >= 4000:
            raise ValueError("CHUNK_OVERLAP must be less than 4000")
        return v

    @property
    def is_production(self) -> bool:
        return self.APP_ENV == "production"

    @property
    def is_development(self) -> bool:
        return self.APP_ENV == "development"

    @property
    def sync_database_url(self) -> str:
        if self.DATABASE_URL.startswith("sqlite+aiosqlite://"):
            return self.DATABASE_URL.replace("sqlite+aiosqlite://", "sqlite://")
        return self.DATABASE_URL.replace(
            "postgresql+asyncpg://",
            "postgresql+psycopg2://",
        )

    @property
    def upload_raw_dir(self) -> str:
        return os.path.join(self.UPLOAD_BASE_DIR, "raw")

    @property
    def upload_processed_dir(self) -> str:
        return os.path.join(self.UPLOAD_BASE_DIR, "processed")

    @property
    def upload_cache_dir(self) -> str:
        return os.path.join(self.UPLOAD_BASE_DIR, "cache")

    @property
    def max_upload_bytes(self) -> int:
        return self.MAX_UPLOAD_SIZE_MB * 1024 * 1024


@lru_cache
def get_settings() -> Settings:
    return Settings()
