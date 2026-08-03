"""
Unit tests for the Configuration Layer.

These tests validate that:
  - Settings loads all required fields with correct types
  - Computed properties return the expected values
  - The DATABASE_URL validator rejects invalid schemes

No database connections, AI calls, or file system access.
"""
from __future__ import annotations

import pytest

from src.config.settings import Settings


class TestSettings:
    """Tests for the Pydantic BaseSettings configuration."""

    def test_settings_singleton(self, settings: Settings) -> None:
        """get_settings() should return the same object on repeated calls."""
        from src.config.settings import get_settings
        assert get_settings() is settings

    def test_app_defaults(self, settings: Settings) -> None:
        """Application metadata fields have sensible defaults."""
        assert settings.APP_NAME == "AI Copilot"
        assert settings.APP_VERSION == "1.0.0"
        assert settings.APP_ENV in ("development", "staging", "production")

    def test_computed_env_properties(self, settings: Settings) -> None:
        """Computed is_production / is_development are mutually exclusive for dev/prod."""
        if settings.APP_ENV == "development":
            assert settings.is_development is True
            assert settings.is_production is False
        elif settings.APP_ENV == "production":
            assert settings.is_production is True
            assert settings.is_development is False

    def test_upload_dir_properties(self, settings: Settings) -> None:
        """Upload directory properties build correct sub-paths."""
        assert settings.upload_raw_dir.endswith("raw")
        assert settings.upload_processed_dir.endswith("processed")
        assert settings.upload_cache_dir.endswith("cache")

    def test_max_upload_bytes(self, settings: Settings) -> None:
        """max_upload_bytes correctly converts MB to bytes."""
        assert settings.max_upload_bytes == settings.MAX_UPLOAD_SIZE_MB * 1024 * 1024

    def test_sync_database_url(self, settings: Settings) -> None:
        """sync_database_url replaces asyncpg with psycopg2 driver."""
        assert "psycopg2" in settings.sync_database_url
        assert "asyncpg" not in settings.sync_database_url

    def test_invalid_database_url_scheme(self) -> None:
        """Settings should raise ValidationError for unsupported DATABASE_URL scheme."""
        from pydantic import ValidationError

        with pytest.raises(ValidationError, match="postgresql\\+asyncpg"):
            Settings(
                SECRET_KEY="a" * 32,
                DATABASE_URL="mysql://user:pass@localhost/db",  # Unsupported scheme
                GOOGLE_API_KEY="test-key",
            )

    def test_rag_defaults(self, settings: Settings) -> None:
        """RAG pipeline parameters have sensible defaults."""
        assert settings.CHUNK_SIZE > 0
        assert settings.CHUNK_OVERLAP >= 0
        assert settings.MAX_RETRIEVAL_DOCS >= 1
        assert 0.0 <= settings.SIMILARITY_THRESHOLD <= 1.0


class TestAIConfig:
    """Tests for the AI configuration dataclasses."""

    def test_ai_config_builds(self) -> None:
        """get_ai_config() should return an AIConfig without errors."""
        from unittest.mock import patch

        # Patch settings so we don't need a real GOOGLE_API_KEY in CI
        with patch("src.config.ai_config.get_settings") as mock_settings:
            mock_settings.return_value.GOOGLE_API_KEY = "test-api-key"
            mock_settings.return_value.GEMINI_LLM_MODEL = "gemini-1.5-pro"
            mock_settings.return_value.GEMINI_VISION_MODEL = "gemini-1.5-pro"
            mock_settings.return_value.GEMINI_EMBEDDING_MODEL = "models/text-embedding-004"
            mock_settings.return_value.GEMINI_TEMPERATURE = 0.7
            mock_settings.return_value.GEMINI_MAX_OUTPUT_TOKENS = 8192
            mock_settings.return_value.GEMINI_TOP_P = 0.95
            mock_settings.return_value.GEMINI_TOP_K = 40
            mock_settings.return_value.CHUNK_SIZE = 1000
            mock_settings.return_value.CHUNK_OVERLAP = 200
            mock_settings.return_value.MAX_RETRIEVAL_DOCS = 5
            mock_settings.return_value.SIMILARITY_THRESHOLD = 0.7
            mock_settings.return_value.CREWAI_VERBOSE = False
            mock_settings.return_value.CREWAI_MAX_ITERATIONS = 10

            from src.config.ai_config import get_ai_config
            config = get_ai_config()

        assert config.llm.model == "gemini-1.5-pro"
        assert config.vision.model == "gemini-1.5-pro"
        assert config.embedding.model == "models/text-embedding-004"
        assert config.rag.chunk_size == 1000
        assert config.crewai.max_iterations == 10

    def test_ai_config_is_immutable(self) -> None:
        """AIConfig dataclasses are frozen (cannot be mutated)."""
        from unittest.mock import patch

        with patch("src.config.ai_config.get_settings") as mock_settings:
            mock_settings.return_value.GOOGLE_API_KEY = "key"
            mock_settings.return_value.GEMINI_LLM_MODEL = "gemini-1.5-pro"
            mock_settings.return_value.GEMINI_VISION_MODEL = "gemini-1.5-pro"
            mock_settings.return_value.GEMINI_EMBEDDING_MODEL = "models/text-embedding-004"
            mock_settings.return_value.GEMINI_TEMPERATURE = 0.7
            mock_settings.return_value.GEMINI_MAX_OUTPUT_TOKENS = 8192
            mock_settings.return_value.GEMINI_TOP_P = 0.95
            mock_settings.return_value.GEMINI_TOP_K = 40
            mock_settings.return_value.CHUNK_SIZE = 1000
            mock_settings.return_value.CHUNK_OVERLAP = 200
            mock_settings.return_value.MAX_RETRIEVAL_DOCS = 5
            mock_settings.return_value.SIMILARITY_THRESHOLD = 0.7
            mock_settings.return_value.CREWAI_VERBOSE = False
            mock_settings.return_value.CREWAI_MAX_ITERATIONS = 10

            from src.config.ai_config import get_ai_config
            config = get_ai_config()

        with pytest.raises((AttributeError, TypeError)):
            config.llm = None  # type: ignore[misc]


class TestDomainErrors:
    """Tests for Domain Layer error hierarchy."""

    def test_not_found_error_message(self) -> None:
        """NotFoundError formats a clear human-readable message."""
        from src.domain.errors.not_found_error import NotFoundError

        err = NotFoundError("Document", "abc-123")
        assert "Document" in str(err)
        assert "abc-123" in str(err)
        assert err.resource == "Document"
        assert err.identifier == "abc-123"

    def test_unauthorized_error_default_message(self) -> None:
        """UnauthorizedError has a sensible default message."""
        from src.domain.errors.unauthorized_error import UnauthorizedError

        err = UnauthorizedError()
        assert "Unauthorized" in str(err)

    def test_domain_errors_are_exceptions(self) -> None:
        """All domain errors are catchable as Exception."""
        from src.domain.errors.domain_error import DomainError
        from src.domain.errors.not_found_error import NotFoundError
        from src.domain.errors.validation_error import DomainValidationError
        from src.domain.errors.unauthorized_error import UnauthorizedError

        for err_class in (DomainError, NotFoundError, DomainValidationError, UnauthorizedError):
            assert issubclass(err_class, Exception)

    def test_specific_errors_inherit_from_domain_error(self) -> None:
        """Specific errors inherit from DomainError for unified catching."""
        from src.domain.errors.domain_error import DomainError
        from src.domain.errors.not_found_error import NotFoundError
        from src.domain.errors.validation_error import DomainValidationError
        from src.domain.errors.unauthorized_error import UnauthorizedError

        for err_class in (NotFoundError, DomainValidationError, UnauthorizedError):
            assert issubclass(err_class, DomainError)
