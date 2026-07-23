"""
LogoutUserUseCase — Application Layer.

Orchestrates user logout flow:
  1. Find active Session in ISessionRepository by refresh token or user_id.
  2. Revoke the Session entity.
  3. Update Session state in repository.
  4. (Optionally) Revoke all active sessions for the user if full logout is requested.
"""
from __future__ import annotations

from uuid import UUID

from src.domain.repositories.i_session_repository import ISessionRepository


class LogoutUserUseCase:
    """Use-case for revoking user sessions on logout."""

    def __init__(self, session_repository: ISessionRepository) -> None:
        self._session_repo = session_repository

    async def logout_single_session(self, refresh_token: str) -> None:
        """Revoke a single session by refresh token string.

        Args:
            refresh_token: The refresh token to revoke.
        """
        session = await self._session_repo.get_by_refresh_token(refresh_token)
        if session:
            session.revoke()
            await self._session_repo.update(session)

    async def logout_all_sessions(self, user_id: UUID) -> int:
        """Revoke all active sessions for a user (full logout across all devices).

        Args:
            user_id: User UUID.

        Returns:
            Number of sessions revoked.
        """
        return await self._session_repo.revoke_all_for_user(user_id)
