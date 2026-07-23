"""
SQLAlchemyConversationRepository — Infrastructure Layer.

Concrete implementation of IConversationRepository using SQLAlchemy AsyncSession.
"""
from __future__ import annotations

from uuid import UUID

from sqlalchemy import delete, func, select
from sqlalchemy.ext.asyncio import AsyncSession

from src.domain.entities.conversation import Conversation
from src.domain.repositories.i_conversation_repository import IConversationRepository
from src.infrastructure.database.models.conversation_model import ConversationModel


class SQLAlchemyConversationRepository(IConversationRepository):
    """SQLAlchemy implementation of IConversationRepository."""

    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    # ── Mapping ───────────────────────────────────────────────────────────────

    @staticmethod
    def _to_entity(model: ConversationModel) -> Conversation:
        return Conversation(
            id=model.id,
            user_id=model.user_id,
            title=model.title,
            created_at=model.created_at,
            updated_at=model.updated_at,
        )

    @staticmethod
    def _to_model(conv: Conversation) -> ConversationModel:
        return ConversationModel(
            id=conv.id,
            user_id=conv.user_id,
            title=conv.title,
            created_at=conv.created_at,
            updated_at=conv.updated_at,
        )

    # ── Repository Methods ───────────────────────────────────────────────────

    async def create(self, conversation: Conversation) -> Conversation:
        model = self._to_model(conversation)
        self._session.add(model)
        await self._session.flush()
        return self._to_entity(model)

    async def get_by_id(self, conversation_id: UUID) -> Conversation | None:
        stmt = select(ConversationModel).where(ConversationModel.id == conversation_id)
        result = await self._session.execute(stmt)
        model = result.scalar_one_or_none()
        return self._to_entity(model) if model else None

    async def get_by_user_id(
        self,
        user_id: UUID,
        skip: int = 0,
        limit: int = 50,
    ) -> list[Conversation]:
        stmt = (
            select(ConversationModel)
            .where(ConversationModel.user_id == user_id)
            .order_by(ConversationModel.updated_at.desc())
            .offset(skip)
            .limit(limit)
        )
        result = await self._session.execute(stmt)
        models = result.scalars().all()
        return [self._to_entity(m) for m in models]

    async def update(self, conversation: Conversation) -> Conversation:
        stmt = select(ConversationModel).where(ConversationModel.id == conversation.id)
        result = await self._session.execute(stmt)
        model = result.scalar_one_or_none()

        if model:
            model.title = conversation.title
            model.updated_at = conversation.updated_at
            await self._session.flush()
            return self._to_entity(model)
        else:
            return await self.create(conversation)

    async def delete(self, conversation_id: UUID) -> None:
        stmt = delete(ConversationModel).where(ConversationModel.id == conversation_id)
        await self._session.execute(stmt)
        await self._session.flush()

    async def count_by_user_id(self, user_id: UUID) -> int:
        stmt = (
            select(func.count())
            .select_from(ConversationModel)
            .where(ConversationModel.user_id == user_id)
        )
        result = await self._session.execute(stmt)
        return result.scalar_one()
