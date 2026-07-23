"""
Conversation Entity — Domain Layer.

Represents a named thread of Messages between a user and the AI Copilot.
Acts as the aggregate root — messages are always accessed through their
parent conversation.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
from uuid import UUID, uuid4

from src.domain.errors.validation_error import DomainValidationError

_MAX_TITLE_LENGTH = 200
_DEFAULT_TITLE = "New Conversation"


@dataclass
class Conversation:
    """A conversation thread (aggregate root).

    Attributes:
        id:         Unique conversation identifier.
        user_id:    Owner of the conversation.
        title:      Human-readable conversation title (1–200 chars).
        created_at: UTC creation timestamp.
        updated_at: UTC timestamp of the last modification or message.
    """

    id: UUID
    user_id: UUID
    title: str
    created_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
    updated_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))

    # ── Factory ──────────────────────────────────────────────────────────────

    @classmethod
    def create(cls, user_id: UUID, title: str | None = None) -> "Conversation":
        """Create a new Conversation with a generated UUID.

        Args:
            user_id: The owning user's UUID.
            title:   Optional title. Defaults to 'New Conversation'.

        Returns:
            New Conversation entity.
        """
        resolved_title = (title or _DEFAULT_TITLE).strip() or _DEFAULT_TITLE
        return cls(
            id=uuid4(),
            user_id=user_id,
            title=resolved_title[:_MAX_TITLE_LENGTH],
        )

    # ── Business Methods ─────────────────────────────────────────────────────

    def update_title(self, title: str) -> None:
        """Update the conversation title.

        Args:
            title: New title (must be non-empty).

        Raises:
            DomainValidationError: If title is empty or whitespace.
        """
        clean = title.strip()
        if not clean:
            raise DomainValidationError("Conversation title cannot be empty.")
        self.title = clean[:_MAX_TITLE_LENGTH]
        self._touch()

    def touch(self) -> None:
        """Update `updated_at` to now.

        Called whenever a message is added to this conversation so the
        conversation list stays sorted by most-recent activity.
        """
        self._touch()

    # ── Internal Helpers ─────────────────────────────────────────────────────

    def _touch(self) -> None:
        self.updated_at = datetime.now(timezone.utc)
