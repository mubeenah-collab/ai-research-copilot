"""
SQLAlchemyMessageRepository — Infrastructure Layer.

Concrete implementation of IMessageRepository using SQLAlchemy AsyncSession.
Converts between domain Message entities and ORM MessageModel records.
Handles JSONB serialization of Source objects.
"""
from __future__ import annotations

from uuid import UUID

from sqlalchemy import delete, func, select
from sqlalchemy.ext.asyncio import AsyncSession

from src.domain.entities.message import Message, Source
from src.domain.repositories.i_message_repository import IMessageRepository
from src.domain.value_objects.message_role import MessageRole
from src.infrastructure.database.models.message_model import MessageModel


class SQLAlchemyMessageRepository(IMessageRepository):
    """SQLAlchemy implementation of IMessageRepository."""

    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    # ── Mapping ───────────────────────────────────────────────────────────────

    @staticmethod
    def _to_entity(model: MessageModel) -> Message:
        sources_data = model.sources or []
        sources = [
            Source(
                document_id=s["document_id"],
                document_name=s["document_name"],
                chunk_content=s["chunk_content"],
                relevance_score=float(s["relevance_score"]),
                chunk_index=int(s.get("chunk_index", 0)),
                page_number=s.get("page_number"),
            )
            for s in sources_data
        ]

        return Message(
            id=model.id,
            conversation_id=model.conversation_id,
            role=MessageRole(model.role),
            content=model.content,
            image_path=model.image_path,
            sources=sources,
            created_at=model.created_at,
        )

    @staticmethod
    def _to_model(msg: Message) -> MessageModel:
        sources_json = [
            {
                "document_id": str(s.document_id),
                "document_name": s.document_name,
                "chunk_content": s.chunk_content,
                "relevance_score": s.relevance_score,
                "chunk_index": s.chunk_index,
                "page_number": s.page_number,
            }
            for s in msg.sources
        ]

        return MessageModel(
            id=msg.id,
            conversation_id=msg.conversation_id,
            role=msg.role.value,
            content=msg.content,
            image_path=msg.image_path,
            sources=sources_json,
            created_at=msg.created_at,
        )

    # ── Repository Methods ───────────────────────────────────────────────────

    async def create(self, message: Message) -> Message:
        model = self._to_model(message)
        self._session.add(model)
        await self._session.flush()
        return self._to_entity(model)

    async def get_by_id(self, message_id: UUID) -> Message | None:
        stmt = select(MessageModel).where(MessageModel.id == message_id)
        result = await self._session.execute(stmt)
        model = result.scalar_one_or_none()
        return self._to_entity(model) if model else None

    async def get_by_conversation_id(
        self,
        conversation_id: UUID,
        skip: int = 0,
        limit: int = 100,
    ) -> list[Message]:
        stmt = (
            select(MessageModel)
            .where(MessageModel.conversation_id == conversation_id)
            .order_by(MessageModel.created_at.asc())
            .offset(skip)
            .limit(limit)
        )
        result = await self._session.execute(stmt)
        models = result.scalars().all()
        return [self._to_entity(m) for m in models]

    async def delete_by_conversation_id(self, conversation_id: UUID) -> int:
        stmt = delete(MessageModel).where(MessageModel.conversation_id == conversation_id)
        result = await self._session.execute(stmt)
        await self._session.flush()
        return result.rowcount

    async def count_by_conversation_id(self, conversation_id: UUID) -> int:
        stmt = (
            select(func.count())
            .select_from(MessageModel)
            .where(MessageModel.conversation_id == conversation_id)
        )
        result = await self._session.execute(stmt)
        return result.scalar_one()
