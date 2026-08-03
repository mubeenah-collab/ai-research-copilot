"""
IEmbeddingService — Domain Layer.

Abstract interface for converting text into vector embeddings.

Concrete implementation:
    src/infrastructure/ai/embeddings/gemini_embedding_service.py
    Uses: google-generativeai (models/gemini-embedding-001)
          + LangChain (GoogleGenerativeAIEmbeddings)

Two task types are distinguished because Gemini's embedding model
uses task-specific optimisation:
  - embed_documents()  → task_type="retrieval_document" (for indexing chunks)
  - embed_query()      → task_type="retrieval_query"    (for search queries)

Using the wrong task type produces suboptimal retrieval accuracy.
"""
from __future__ import annotations

from abc import ABC, abstractmethod


class IEmbeddingService(ABC):
    """Contract for text-to-vector embedding generation."""

    @abstractmethod
    async def embed_documents(self, texts: list[str]) -> list[list[float]]:
        """Generate embeddings for a list of text documents (for indexing).

        Uses task_type="retrieval_document" for optimal retrieval performance.
        Called during document ingestion when chunks are being stored.

        Args:
            texts: List of text strings to embed.

        Returns:
            List of float vectors, one per input text.
            Each vector has the same dimension (see get_embedding_dimension()).
        """
        ...

    @abstractmethod
    async def embed_query(self, text: str) -> list[float]:
        """Generate an embedding for a single search query.

        Uses task_type="retrieval_query" for optimal retrieval performance.
        Called during the RAG retrieval step.

        Args:
            text: The user's query string.

        Returns:
            Single float vector representing the query.
        """
        ...

    @abstractmethod
    def get_embedding_dimension(self) -> int:
        """Return the dimensionality of the embedding vectors.

        For models/gemini-embedding-001: 3072 dimensions.
        ChromaDB uses this value to validate incoming embeddings.

        Returns:
            Integer vector dimension (e.g. 3072).
        """
        ...
