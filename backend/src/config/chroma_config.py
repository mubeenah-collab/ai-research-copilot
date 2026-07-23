"""
ChromaDB Configuration — Configuration Layer.

Provides connection parameters for ChromaDB vector store.
Supports two connection modes:

  HTTP Client mode  (CHROMA_USE_HTTP_CLIENT=true):
    Connects to a running ChromaDB server (Docker or remote).
    Recommended for production and multi-process deployments.

  In-process mode (CHROMA_USE_HTTP_CLIENT=false):
    Runs ChromaDB embedded in the FastAPI process.
    Recommended for local development without Docker.

The ChromaDB client is instantiated in:
    src/infrastructure/vector_store/chroma_client.py
"""
from __future__ import annotations

from dataclasses import dataclass

from src.config.settings import get_settings


@dataclass(frozen=True)
class ChromaConfig:
    """ChromaDB connection configuration.

    Attributes:
        host:               Hostname of the ChromaDB HTTP server.
        port:               Port of the ChromaDB HTTP server.
        collection_name:    Name of the ChromaDB collection to use.
        persist_directory:  Local path for in-process persistence (non-HTTP mode).
        use_http_client:    If True, use HttpClient; otherwise EphemeralClient/PersistentClient.
    """
    host: str
    port: int
    collection_name: str
    persist_directory: str
    use_http_client: bool

    @property
    def http_url(self) -> str:
        """Full HTTP URL for the ChromaDB server."""
        return f"http://{self.host}:{self.port}"


def get_chroma_config() -> ChromaConfig:
    """Build and return ChromaDB configuration from application settings.

    Returns:
        Immutable ChromaConfig dataclass.
    """
    s = get_settings()
    return ChromaConfig(
        host=s.CHROMA_HOST,
        port=s.CHROMA_PORT,
        collection_name=s.CHROMA_COLLECTION_NAME,
        persist_directory=s.CHROMA_PERSIST_DIRECTORY,
        use_http_client=s.CHROMA_USE_HTTP_CLIENT,
    )
