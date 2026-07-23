"""
SQLAlchemySessionRepository — Infrastructure Layer.

Concrete implementation of ISessionRepository using SQLAlchemy AsyncSession.
"""
from __future__ import annotations

from datetime import datetime, timezone
from uuid import UUID

from sqlalchemy import delete, select, update
from sqlalchemy.ext.asyncio import AsyncSession

from src.domain.entities.session import Session
from src.domain.repositories.i_session_repository import ISessionRepository
from src.infrastructure.database.models.session_model import SessionModel


class SQLAlchemySessionRepository(ISessionRepository):
    """SQLAlchemy implementation of ISessionRepository."""

    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    # ── Mapping ───────────────────────────────────────────────────────────────

    @staticmethod
    def _to_entity(model: SessionModel) -> Session:
        return Session(
            id=model.id,
            user_id=model.user_id,
            refresh_token=model.refresh_token,
            expires_at=model.expires_at,
            created_at=model.created_at,
            is_revoked=model.is_revoked,
        )

    @staticmethod
    def _to_model(sess: Session) -> SessionModel:
        return SessionModel(
            id=sess.id,
            user_id=sess.user_id,
            refresh_token=sess.refresh_token,
            expires_at=sess.expires_at,
            created_at=sess.created_at,
            is_revoked=sess.is_revoked,
        )

    # ── Repository Methods ───────────────────────────────────────────────────

    async def create(self, session: Session) -> Session:
        model = self._to_model(session)
        self._session.add(model)
        await self._session.flush()
        return self._to_entity(model)

    async def get_by_refresh_token(self, refresh_token: str) -> Session | None:
        stmt = select(SessionModel).where(SessionModel.refresh_token == refresh_token)
        result = await self._session.execute(stmt)
        model = result.scalar_one_or_none()
        return self._to_entity(model) if model else None

    async def get_by_user_id(self, user_id: UUID) -> list[Session]:
        stmt = (
            select(SessionModel)
            .where(SessionModel.user_id == user_id)
            .order_by(SessionModel.created_at.desc())
        )
        result = await self._session.execute(stmt)
        models = result.scalars().all()
        return [self._to_entity(m) for m in models]

    async def update(self, session: Session) -> Session:
        stmt = select(SessionModel).where(SessionModel.id == session.id)
        result = await self._session.execute(stmt)
        model = result.scalar_one_or_none()

        if model:
            model.is_revoked = session.is_revoked
            model.expires_at = session.expires_at
            await self._session.flush()
            return self._to_entity(model)
        else:
            return await self.create(session)

    async def delete_expired(self) -> int:
        now = datetime.now(timezone.utc)
        stmt = delete(SessionModel).where(
            (SessionModel.expires_at <= now) | (SessionModel.is_revoked == True)
        )
        result = await self._session.execute(stmt)
        await self._session.flush()
        return result.rowcount

    async def revoke_all_for_user(self, user_id: UUID) -> int:
        stmt = (
            update(SessionModel)
            .where(
                (SessionModel.user_id == user_id) & (SessionModel.is_revoked == False)
            )
            .values(is_revoked=True)
        )
        result = await self._session.execute(stmt)
        await self._session.flush()
        return result.rowcount
