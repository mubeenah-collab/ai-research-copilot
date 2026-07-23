"""
IConversationRepository — Domain Layer.

Abstract repository interface for Conversation persistence.
"""
from __future__ import annotations

from abc import ABC, abstractmethod
from uuid import UUID

from src.domain.entities.conversation import Conversation


class IConversationRepository(ABC):
    """Contract for Conversation data persistence."""

    @abstractmethod
    async def create(self, conversation: Conversation) -> Conversation:
        """Persist a new Conversation."""
        ...

    @abstractmethod
    async def get_by_id(self, conversation_id: UUID) -> Conversation | None:
        """Retrieve a Conversation by primary key. Returns None if not found."""
        ...

    @abstractmethod
    async def get_by_user_id(
        self,
        user_id: UUID,
        skip: int = 0,
        limit: int = 50,
    ) -> list[Conversation]:
        """Retrieve all Conversations belonging to a user (newest first).

        Args:
            user_id: Owner's UUID.
            skip:    Offset for pagination.
            limit:   Maximum number to return.

        Returns:
            List of Conversation entities ordered by updated_at desc.
        """
        ...

    @abstractmethod
    async def update(self, conversation: Conversation) -> Conversation:
        """Persist changes to an existing Conversation (title, updated_at)."""
        ...

    @abstractmethod
    async def delete(self, conversation_id: UUID) -> None:
        """Hard-delete a Conversation and cascade to its Messages."""
        ...

    @abstractmethod
    async def count_by_user_id(self, user_id: UUID) -> int:
        """Return the total number of Conversations owned by a user."""
        ...
