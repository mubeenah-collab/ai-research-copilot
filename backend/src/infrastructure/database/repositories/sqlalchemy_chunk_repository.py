"""
SQLAlchemyChunkRepository — Infrastructure Layer.

Concrete implementation of IChunkRepository using SQLAlchemy AsyncSession.
Supports bulk insertion for high-performance document ingestion.
"""
from __future__ import annotations

from uuid import UUID

from sqlalchemy import delete, func, select
from sqlalchemy.ext.asyncio import AsyncSession

from src.domain.entities.chunk import Chunk
from src.domain.repositories.i_chunk_repository import IChunkRepository
from src.infrastructure.database.models.chunk_model import ChunkModel


class SQLAlchemyChunkRepository(IChunkRepository):
    """SQLAlchemy implementation of IChunkRepository."""

    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    # ── Mapping ───────────────────────────────────────────────────────────────

    @staticmethod
    def _to_entity(model: ChunkModel) -> Chunk:
        return Chunk(
            id=model.id,
            document_id=model.document_id,
            content=model.content,
            chunk_index=model.chunk_index,
            token_count=model.token_count,
            metadata=dict(model.metadata_),
            created_at=model.created_at,
        )

    @staticmethod
    def _to_model(chunk: Chunk) -> ChunkModel:
        return ChunkModel(
            id=chunk.id,
            document_id=chunk.document_id,
            content=chunk.content,
            chunk_index=chunk.chunk_index,
            token_count=chunk.token_count,
            metadata_=chunk.metadata,
            created_at=chunk.created_at,
        )

    # ── Repository Methods ───────────────────────────────────────────────────

    async def create_many(self, chunks: list[Chunk]) -> list[Chunk]:
        models = [self._to_model(c) for c in chunks]
        self._session.add_all(models)
        await self._session.commit()
        return [self._to_entity(m) for m in models]

    async def get_by_document_id(self, document_id: UUID) -> list[Chunk]:
        stmt = (
            select(ChunkModel)
            .where(ChunkModel.document_id == document_id)
            .order_by(ChunkModel.chunk_index.asc())
        )
        result = await self._session.execute(stmt)
        models = result.scalars().all()
        return [self._to_entity(m) for m in models]

    async def get_by_id(self, chunk_id: UUID) -> Chunk | None:
        stmt = select(ChunkModel).where(ChunkModel.id == chunk_id)
        result = await self._session.execute(stmt)
        model = result.scalar_one_or_none()
        return self._to_entity(model) if model else None

    async def delete_by_document_id(self, document_id: UUID) -> int:
        stmt = delete(ChunkModel).where(ChunkModel.document_id == document_id)
        result = await self._session.execute(stmt)
        await self._session.commit()
        return result.rowcount

    async def count_by_document_id(self, document_id: UUID) -> int:
        stmt = (
            select(func.count())
            .select_from(ChunkModel)
            .where(ChunkModel.document_id == document_id)
        )
        result = await self._session.execute(stmt)
        return result.scalar_one()
