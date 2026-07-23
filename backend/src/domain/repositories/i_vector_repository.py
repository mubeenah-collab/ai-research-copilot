"""
IVectorRepository — Domain Layer.

Abstract repository interface for semantic vector storage (ChromaDB).

This interface is intentionally different from the SQL repositories:
  - It operates on embeddings (float vectors) rather than ORM entities.
  - It returns RetrievedChunk value objects with similarity scores.
  - Concrete implementation: ChromaVectorRepository (infrastructure layer).

RetrievedChunk is defined here alongside the interface because it IS
part of the domain contract — application use-cases receive and process
RetrievedChunk objects.
"""
from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass


# ── RetrievedChunk value object ───────────────────────────────────────────────

@dataclass(frozen=True)
class RetrievedChunk:
    """A text chunk returned from a semantic similarity search.

    Immutable — produced by the vector store, consumed by the RAG chain.

    Attributes:
        chunk_id:        ChromaDB document ID (matches Chunk.id as string).
        document_id:     Parent Document UUID as a string.
        document_name:   Original filename of the source document.
        content:         Text content of the retrieved chunk.
        relevance_score: Cosine similarity (0.0–1.0; higher = more relevant).
        chunk_index:     Position of this chunk within the source document.
        page_number:     PDF page number, if available.
        metadata:        Raw metadata dict as stored in ChromaDB.
    """

    chunk_id: str
    document_id: str
    document_name: str
    content: str
    relevance_score: float
    chunk_index: int = 0
    page_number: int | None = None
    metadata: dict = None  # type: ignore[assignment]

    def __post_init__(self) -> None:
        # Provide a default empty dict for metadata (frozen dataclass workaround)
        if self.metadata is None:
            object.__setattr__(self, "metadata", {})


# ── Interface ─────────────────────────────────────────────────────────────────

class IVectorRepository(ABC):
    """Contract for vector embedding storage and similarity search.

    Operations are keyed by string IDs matching the Chunk.id UUIDs.
    All operations target the single collection configured in settings
    (CHROMA_COLLECTION_NAME).
    """

    @abstractmethod
    async def upsert(
        self,
        ids: list[str],
        embeddings: list[list[float]],
        documents: list[str],
        metadatas: list[dict],
    ) -> None:
        """Store or update embeddings in the vector collection.

        Insert if the ID is new; update if it already exists.

        Args:
            ids:        Unique string IDs (Chunk UUID strings).
            embeddings: Corresponding float vectors.
            documents:  Raw text content for each embedding.
            metadatas:  Metadata dicts (document_id, chunk_index, etc.).
        """
        ...

    @abstractmethod
    async def similarity_search(
        self,
        query_embedding: list[float],
        n_results: int,
        filter_metadata: dict | None = None,
    ) -> list[RetrievedChunk]:
        """Find the top-N most similar chunks to a query embedding.

        Args:
            query_embedding: Embedding of the search query.
            n_results:       Number of results to return.
            filter_metadata: Optional ChromaDB `where` clause
                             (e.g. {"document_id": "abc"}).

        Returns:
            List of RetrievedChunk objects, sorted by descending relevance.
        """
        ...

    @abstractmethod
    async def delete_by_document_id(self, document_id: str) -> None:
        """Remove all vector entries associated with a Document.

        Called when a Document is deleted to keep ChromaDB consistent.

        Args:
            document_id: Parent Document UUID as a string.
        """
        ...

    @abstractmethod
    async def get_collection_count(self) -> int:
        """Return the total number of embeddings in the collection.

        Used for health checks and monitoring dashboards.
        """
        ...
