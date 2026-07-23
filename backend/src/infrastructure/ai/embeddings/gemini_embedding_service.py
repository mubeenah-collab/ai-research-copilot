"""
GeminiEmbeddingService — Infrastructure Layer.

Concrete implementation of IEmbeddingService using Google Gemini (models/text-embedding-004).
Dimensionality: 768 float vector.
Distinguishes retrieval_document and retrieval_query task types for optimal search accuracy.
"""
from __future__ import annotations

import google.generativeai as genai

from src.config.ai_config import AIConfig, GeminiEmbeddingConfig, get_ai_config
from src.domain.services.i_embedding_service import IEmbeddingService
from src.infrastructure.logging.logger import get_logger

logger = get_logger(__name__)

_EMBEDDING_DIMENSION = 768


class GeminiEmbeddingService(IEmbeddingService):
    """Google Gemini Embedding Service implementation."""

    def __init__(self, config: GeminiEmbeddingConfig | None = None) -> None:
        if config is None:
            full_config: AIConfig = get_ai_config()
            config = full_config.embedding
        self._config = config

        genai.configure(api_key=self._config.api_key)

    async def embed_documents(self, texts: list[str]) -> list[list[float]]:
        """Generate document embeddings for indexing (task_type=retrieval_document)."""
        if not texts:
            return []

        logger.debug("Generating document embeddings for %d texts", len(texts))

        # genai.embed_content handles batch or single inputs
        result = genai.embed_content(
            model=self._config.model,
            content=texts,
            task_type=self._config.document_task_type,
        )

        embeddings = result.get("embedding", [])
        if not embeddings:
            return []

        # Return list of list of floats
        if isinstance(embeddings[0], float):
            return [embeddings]
        return embeddings

    async def embed_query(self, text: str) -> list[float]:
        """Generate query embedding for search (task_type=retrieval_query)."""
        if not text or not text.strip():
            return [0.0] * _EMBEDDING_DIMENSION

        logger.debug("Generating query embedding for text snippet")

        result = genai.embed_content(
            model=self._config.model,
            content=text,
            task_type=self._config.query_task_type,
        )

        embedding = result.get("embedding", [])
        if not embedding:
            return [0.0] * _EMBEDDING_DIMENSION

        # Handle nested list vs single list
        if isinstance(embedding[0], list):
            return embedding[0]
        return embedding

    def get_embedding_dimension(self) -> int:
        """Return the vector dimensionality (768 for text-embedding-004)."""
        return _EMBEDDING_DIMENSION
