"""
IMessageRepository — Domain Layer.

Abstract repository interface for Message persistence.
"""
from __future__ import annotations

from abc import ABC, abstractmethod
from uuid import UUID

from src.domain.entities.message import Message


class IMessageRepository(ABC):
    """Contract for Message data persistence."""

    @abstractmethod
    async def create(self, message: Message) -> Message:
        """Persist a new Message."""
        ...

    @abstractmethod
    async def get_by_id(self, message_id: UUID) -> Message | None:
        """Retrieve a Message by primary key. Returns None if not found."""
        ...

    @abstractmethod
    async def get_by_conversation_id(
        self,
        conversation_id: UUID,
        skip: int = 0,
        limit: int = 100,
    ) -> list[Message]:
        """Retrieve all Messages for a Conversation ordered chronologically.

        Args:
            conversation_id: Parent Conversation UUID.
            skip:            Offset for pagination.
            limit:           Maximum number to return.

        Returns:
            List of Message entities ordered by created_at asc.
        """
        ...

    @abstractmethod
    async def delete_by_conversation_id(self, conversation_id: UUID) -> int:
        """Delete all Messages belonging to a Conversation.

        Args:
            conversation_id: Parent Conversation UUID.

        Returns:
            Number of Messages deleted.
        """
        ...

    @abstractmethod
    async def count_by_conversation_id(self, conversation_id: UUID) -> int:
        """Return the number of Messages in a Conversation."""
        ...
