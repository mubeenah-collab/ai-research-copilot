"""
Logging Configuration — Configuration Layer.

Configures Python's standard logging framework at application startup.
Supports structured JSON output (production) and human-readable text (development).

Call configure_logging() exactly once before creating any loggers:
    from src.config.logging_config import configure_logging
    from src.config.settings import get_settings

    configure_logging(get_settings())
"""
from __future__ import annotations

import logging
import logging.config
import logging.handlers
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from src.config.settings import Settings


def configure_logging(settings: "Settings") -> None:
    """Set up application-wide structured logging.

    Configures:
      - Console handler (always active)
      - Rotating file handler (if LOG_FILE is set)
      - JSON formatter for production, text for development
      - Suppresses noisy third-party loggers

    Args:
        settings: Validated application settings instance.
    """
    is_json = settings.LOG_FORMAT == "json"

    # Formatter class: our JSON formatter or standard text
    formatter_class: str = (
        "src.infrastructure.logging.logger.JSONFormatter"
        if is_json
        else "logging.Formatter"
    )

    fmt = (
        "%(message)s"  # JSON formatter embeds everything in the JSON object
        if is_json
        else "%(asctime)s | %(levelname)-8s | %(name)s:%(lineno)d | %(message)s"
    )

    # ── Handlers ──────────────────────────────────────────────────────────────
    handlers: dict[str, dict] = {
        "console": {
            "class": "logging.StreamHandler",
            "stream": "ext://sys.stdout",
            "formatter": "default",
            "level": settings.LOG_LEVEL,
        }
    }

    log_file = (settings.LOG_FILE or "").strip()
    if log_file and not log_file.startswith("#"):
        import os
        log_dir = os.path.dirname(log_file)
        if log_dir:
            os.makedirs(log_dir, exist_ok=True)
        handlers["file"] = {
            "class": "logging.handlers.RotatingFileHandler",
            "filename": log_file,
            "maxBytes": 10 * 1024 * 1024,  # 10 MB per file
            "backupCount": 5,              # Keep 5 rotated files
            "formatter": "default",
            "level": settings.LOG_LEVEL,
            "encoding": "utf-8",
        }

    # ── Full logging dict config ───────────────────────────────────────────────
    logging.config.dictConfig(
        {
            "version": 1,
            "disable_existing_loggers": False,
            "formatters": {
                "default": {
                    "()": formatter_class,
                    "fmt": fmt,
                    "datefmt": "%Y-%m-%dT%H:%M:%S",
                }
            },
            "handlers": handlers,
            "root": {
                "level": settings.LOG_LEVEL,
                "handlers": list(handlers.keys()),
            },
            # ── Per-library overrides ──────────────────────────────────────────
            "loggers": {
                # Uvicorn — let uvicorn logs flow through our formatter
                "uvicorn": {"level": settings.LOG_LEVEL, "propagate": True},
                "uvicorn.access": {"level": settings.LOG_LEVEL, "propagate": True},
                "uvicorn.error": {"level": "WARNING", "propagate": True},
                # SQLAlchemy — only log SQL if DATABASE_ECHO=true
                "sqlalchemy.engine": {
                    "level": "DEBUG" if settings.DATABASE_ECHO else "WARNING",
                    "propagate": True,
                },
                "sqlalchemy.pool": {"level": "WARNING", "propagate": True},
                # Suppress noisy third-party loggers
                "httpx": {"level": "WARNING", "propagate": True},
                "httpcore": {"level": "WARNING", "propagate": True},
                "chromadb": {"level": "WARNING", "propagate": True},
                "langchain": {"level": "WARNING", "propagate": True},
                "openai": {"level": "WARNING", "propagate": True},
                "google": {"level": "WARNING", "propagate": True},
            },
        }
    )

    root_logger = logging.getLogger(__name__)
    root_logger.debug(
        "Logging configured: level=%s format=%s file=%s",
        settings.LOG_LEVEL,
        settings.LOG_FORMAT,
        settings.LOG_FILE or "disabled",
    )
