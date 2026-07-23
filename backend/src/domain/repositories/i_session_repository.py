"""
ISessionRepository — Domain Layer.

Abstract repository interface for Session (refresh token) persistence.
"""
from __future__ import annotations

from abc import ABC, abstractmethod
from uuid import UUID

from src.domain.entities.session import Session


class ISessionRepository(ABC):
    """Contract for Session data persistence."""

    @abstractmethod
    async def create(self, session: Session) -> Session:
        """Persist a new Session."""
        ...

    @abstractmethod
    async def get_by_refresh_token(self, refresh_token: str) -> Session | None:
        """Retrieve a Session by its refresh token string.

        Used during token refresh to validate and look up the session.

        Args:
            refresh_token: Opaque refresh token string.

        Returns:
            Session entity, or None if no matching session exists.
        """
        ...

    @abstractmethod
    async def get_by_user_id(self, user_id: UUID) -> list[Session]:
        """Retrieve all Sessions for a user.

        Used to revoke all sessions on a full logout.

        Args:
            user_id: Owner's UUID.

        Returns:
            List of Session entities (active and revoked).
        """
        ...

    @abstractmethod
    async def update(self, session: Session) -> Session:
        """Persist changes to a Session (e.g. after revoking)."""
        ...

    @abstractmethod
    async def delete_expired(self) -> int:
        """Delete all expired and revoked sessions.

        Background maintenance task — keeps the sessions table lean.

        Returns:
            Number of Sessions deleted.
        """
        ...

    @abstractmethod
    async def revoke_all_for_user(self, user_id: UUID) -> int:
        """Revoke all active Sessions for a user (full logout).

        Args:
            user_id: User whose sessions should all be revoked.

        Returns:
            Number of Sessions revoked.
        """
        ...
