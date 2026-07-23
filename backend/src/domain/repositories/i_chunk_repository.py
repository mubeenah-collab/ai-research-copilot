"""
IChunkRepository — Domain Layer.

Abstract repository interface for Chunk (text segment) persistence.
Chunks are bulk-created during RAG ingestion and bulk-deleted when
their parent Document is removed.
"""
from __future__ import annotations

from abc import ABC, abstractmethod
from uuid import UUID

from src.domain.entities.chunk import Chunk


class IChunkRepository(ABC):
    """Contract for Chunk data persistence."""

    @abstractmethod
    async def create_many(self, chunks: list[Chunk]) -> list[Chunk]:
        """Bulk-insert a list of Chunks in a single transaction.

        Significantly more efficient than inserting one at a time.

        Args:
            chunks: List of Chunk entities to persist.

        Returns:
            Persisted Chunk entities.
        """
        ...

    @abstractmethod
    async def get_by_document_id(self, document_id: UUID) -> list[Chunk]:
        """Retrieve all Chunks belonging to a Document, ordered by chunk_index.

        Args:
            document_id: Parent Document UUID.

        Returns:
            Ordered list of Chunk entities.
        """
        ...

    @abstractmethod
    async def get_by_id(self, chunk_id: UUID) -> Chunk | None:
        """Retrieve a single Chunk by primary key.

        Args:
            chunk_id: Chunk UUID.

        Returns:
            Chunk entity, or None if not found.
        """
        ...

    @abstractmethod
    async def delete_by_document_id(self, document_id: UUID) -> int:
        """Delete all Chunks belonging to a Document.

        Called when a Document is deleted so orphaned chunks are cleaned up.

        Args:
            document_id: Parent Document UUID.

        Returns:
            Number of Chunks deleted.
        """
        ...

    @abstractmethod
    async def count_by_document_id(self, document_id: UUID) -> int:
        """Return the number of Chunks for a given Document.

        Args:
            document_id: Parent Document UUID.

        Returns:
            Chunk count (0 if none exist).
        """
        ...
