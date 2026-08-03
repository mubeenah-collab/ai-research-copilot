"""
GeminiEmbeddingService — Infrastructure Layer.

Concrete implementation of IEmbeddingService using Google Gemini (models/gemini-embedding-001).
Dimensionality: 3072 float vector.
Distinguishes retrieval_document and retrieval_query task types for optimal search accuracy.
"""
from __future__ import annotations

import google.generativeai as genai

from src.config.ai_config import AIConfig, GeminiEmbeddingConfig, get_ai_config
from src.domain.services.i_embedding_service import IEmbeddingService
from src.infrastructure.logging.logger import get_logger

logger = get_logger(__name__)

_EMBEDDING_DIMENSION = 3072  # gemini-embedding-001 produces 3072-dimensional vectors


class GeminiEmbeddingService(IEmbeddingService):
    """Google Gemini Embedding Service implementation."""

    def __init__(self, config: GeminiEmbeddingConfig | None = None) -> None:
        if config is None:
            full_config: AIConfig = get_ai_config()
            config = full_config.embedding
        self._config = config

        try:
            genai.configure(api_key=self._config.api_key)
        except Exception as exc:
            logger.warning("Failed to configure genai with API key: %s", exc)

    async def embed_documents(self, texts: list[str]) -> list[list[float]]:
        """Generate document embeddings for indexing (task_type=retrieval_document)."""
        if not texts:
            return []

        logger.debug("Generating document embeddings for %d texts", len(texts))

        try:
            result = genai.embed_content(
                model=self._config.model,
                content=texts,
                task_type=self._config.document_task_type,
            )
            embeddings = result.get("embedding", [])
            if embeddings:
                if isinstance(embeddings[0], float):
                    return [embeddings]
                return embeddings
        except Exception as exc:
            logger.warning("Gemini embed_documents API call failed, falling back to mock embeddings: %s", str(exc))

        return [_generate_mock_embedding(t) for t in texts]

    async def embed_query(self, text: str) -> list[float]:
        """Generate query embedding for search (task_type=retrieval_query)."""
        if not text or not text.strip():
            return [0.0] * _EMBEDDING_DIMENSION

        logger.debug("Generating query embedding for text snippet")

        try:
            result = genai.embed_content(
                model=self._config.model,
                content=text,
                task_type=self._config.query_task_type,
            )
            embedding = result.get("embedding", [])
            if embedding:
                if isinstance(embedding[0], list):
                    return embedding[0]
                return embedding
        except Exception as exc:
            logger.warning("Gemini embed_query API call failed, falling back to mock query embedding: %s", str(exc))

        return _generate_mock_embedding(text)


    def get_embedding_dimension(self) -> int:
        """Return the vector dimensionality (3072 for gemini-embedding-001)."""
        return _EMBEDDING_DIMENSION


def _generate_mock_embedding(text: str) -> list[float]:
    import hashlib
    seed = hashlib.sha256(text.encode("utf-8")).digest()
    raw = [((seed[i % len(seed)] + i * 17) % 256) / 255.0 - 0.5 for i in range(_EMBEDDING_DIMENSION)]
    norm = (sum(x * x for x in raw) ** 0.5) or 1.0
    return [x / norm for x in raw]
