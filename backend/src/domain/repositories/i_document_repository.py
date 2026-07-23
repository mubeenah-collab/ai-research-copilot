"""
IDocumentRepository — Domain Layer.

Abstract repository interface for Document persistence.
"""
from __future__ import annotations

from abc import ABC, abstractmethod
from uuid import UUID

from src.domain.entities.document import Document
from src.domain.value_objects.document_type import DocumentStatus


class IDocumentRepository(ABC):
    """Contract for Document data persistence."""

    @abstractmethod
    async def create(self, document: Document) -> Document:
        """Persist a new Document."""
        ...

    @abstractmethod
    async def get_by_id(self, document_id: UUID) -> Document | None:
        """Retrieve a Document by primary key. Returns None if not found."""
        ...

    @abstractmethod
    async def get_by_user_id(
        self,
        user_id: UUID,
        skip: int = 0,
        limit: int = 50,
    ) -> list[Document]:
        """Retrieve all Documents owned by a user (paginated).

        Args:
            user_id: Owner's UUID.
            skip:    Number of records to skip (offset-based pagination).
            limit:   Maximum number of records to return.

        Returns:
            Ordered list of Document entities (newest first).
        """
        ...

    @abstractmethod
    async def update(self, document: Document) -> Document:
        """Persist changes to an existing Document (e.g. status updates)."""
        ...

    @abstractmethod
    async def delete(self, document_id: UUID) -> None:
        """Hard-delete a Document by primary key."""
        ...

    @abstractmethod
    async def count_by_user_id(self, user_id: UUID) -> int:
        """Return the total number of Documents owned by a user."""
        ...

    @abstractmethod
    async def get_by_status(
        self,
        status: DocumentStatus,
        limit: int = 100,
    ) -> list[Document]:
        """Retrieve Documents by processing status.

        Used by background workers to pick up PENDING documents.

        Args:
            status: Target DocumentStatus.
            limit:  Maximum number to return.

        Returns:
            List of matching Document entities.
        """
        ...
