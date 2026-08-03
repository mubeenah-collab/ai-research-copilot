"""
ChromaDB Client Manager — Infrastructure Layer.

Manages connection lifecycle to ChromaDB vector store.
Supports both HTTP client mode (production/Docker) and in-process mode (local dev/testing).
"""
from __future__ import annotations

from typing import Any

import chromadb
from chromadb.config import Settings as ChromaSettings

from src.config.chroma_config import ChromaConfig, get_chroma_config
from src.infrastructure.logging.logger import get_logger

logger = get_logger(__name__)

_client_instance: Any = None


def get_chroma_client(config: ChromaConfig | None = None) -> Any:
    """Return ChromaDB client singleton based on configuration.

    If use_http_client is True:
        Creates HttpClient connecting to host:port.
    Else:
        Creates PersistentClient stored at persist_directory (or EphemeralClient if in memory).
    """
    global _client_instance
    if _client_instance is not None:
        return _client_instance

    if config is None:
        config = get_chroma_config()

    if config.use_http_client:
        try:
            logger.info("Connecting to ChromaDB HTTP server at %s", config.http_url)
            client = chromadb.HttpClient(
                host=config.host,
                port=config.port,
                settings=ChromaSettings(anonymized_telemetry=False),
            )
            # Test connection heartbeat
            client.heartbeat()
            _client_instance = client
            return _client_instance
        except Exception as exc:
            logger.warning(
                "Could not connect to ChromaDB HTTP server (%s). "
                "Falling back to embedded PersistentClient at %s",
                str(exc),
                config.persist_directory,
            )

    logger.info(
        "Using in-process ChromaDB PersistentClient at %s",
        config.persist_directory,
    )
    _client_instance = chromadb.PersistentClient(
        path=config.persist_directory,
        settings=ChromaSettings(anonymized_telemetry=False),
    )
    return _client_instance


def reset_chroma_client() -> None:
    """Reset cached ChromaDB client singleton (used in tests)."""
    global _client_instance
    _client_instance = None
