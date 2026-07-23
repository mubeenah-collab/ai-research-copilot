"""
Logger Factory — Infrastructure Layer.

Provides two things:
  1. JSONFormatter  — structured JSON log records for production
  2. get_logger()   — factory function all modules use to obtain a logger

Usage in any module:
    from src.infrastructure.logging.logger import get_logger

    logger = get_logger(__name__)

    logger.info("Document processed", extra={"extra": {"doc_id": "abc", "chunks": 42}})
    logger.error("Retrieval failed", extra={"extra": {"query": "...", "error": str(exc)}})
"""
from __future__ import annotations

import json
import logging
import traceback
from datetime import datetime, timezone
from typing import Any


class JSONFormatter(logging.Formatter):
    """Formats log records as single-line JSON objects.

    Each record contains:
      timestamp  : ISO-8601 UTC timestamp
      level      : Log level name (INFO, ERROR, etc.)
      logger     : Logger name (usually module __name__)
      message    : The formatted log message
      module     : Python module filename
      function   : Function name where logging call was made
      line       : Line number of the logging call
      exception  : Structured exception info (only when exc_info is set)
      *extra     : Any fields passed via the `extra` dict are merged in

    Example output (single line, formatted here for readability):
    {
      "timestamp": "2025-01-15T10:30:45.123456+00:00",
      "level": "INFO",
      "logger": "src.infrastructure.ai.rag.rag_chain",
      "message": "RAG retrieval complete",
      "module": "rag_chain",
      "function": "retrieve",
      "line": 87,
      "doc_id": "a1b2c3",
      "retrieved_chunks": 5,
      "retrieval_time_ms": 42.3
    }
    """

    def format(self, record: logging.LogRecord) -> str:
        log_obj: dict[str, Any] = {
            "timestamp": datetime.now(tz=timezone.utc).isoformat(),
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
            "module": record.module,
            "function": record.funcName,
            "line": record.lineno,
        }

        # Structured exception info
        if record.exc_info and record.exc_info[0] is not None:
            exc_type, exc_value, exc_tb = record.exc_info
            log_obj["exception"] = {
                "type": exc_type.__name__,
                "message": str(exc_value),
                "traceback": traceback.format_exception(exc_type, exc_value, exc_tb),
            }

        # Merge caller-supplied extra fields
        # Convention: pass as extra={"extra": {"key": "value"}}
        # This avoids colliding with logging.LogRecord built-in attributes
        if hasattr(record, "extra") and isinstance(record.extra, dict):
            log_obj.update(record.extra)

        return json.dumps(log_obj, default=str, ensure_ascii=False)


def get_logger(name: str) -> logging.Logger:
    """Return a named Python logger.

    All modules in the project should obtain their logger through this
    function rather than calling logging.getLogger() directly.
    This allows future centralized changes (e.g. adding OpenTelemetry).

    Args:
        name: Logger name — always pass `__name__` from the calling module.

    Returns:
        logging.Logger instance for the given name.

    Example:
        logger = get_logger(__name__)
        logger.info("Service started")
        logger.warning("Low disk space", extra={"extra": {"free_gb": 2.1}})
        logger.error("DB error", exc_info=True)
    """
    return logging.getLogger(name)
