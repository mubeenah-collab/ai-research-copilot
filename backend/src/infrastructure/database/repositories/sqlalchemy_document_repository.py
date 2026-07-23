"""
SQLAlchemyDocumentRepository — Infrastructure Layer.

Concrete implementation of IDocumentRepository using SQLAlchemy AsyncSession.
"""
from __future__ import annotations

from uuid import UUID

from sqlalchemy import delete, func, select
from sqlalchemy.ext.asyncio import AsyncSession

from src.domain.entities.document import Document
from src.domain.repositories.i_document_repository import IDocumentRepository
from src.domain.value_objects.document_type import DocumentStatus, DocumentType
from src.infrastructure.database.models.document_model import DocumentModel


class SQLAlchemyDocumentRepository(IDocumentRepository):
    """SQLAlchemy implementation of IDocumentRepository."""

    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    # ── Mapping ───────────────────────────────────────────────────────────────

    @staticmethod
    def _to_entity(model: DocumentModel) -> Document:
        return Document(
            id=model.id,
            user_id=model.user_id,
            filename=model.filename,
            original_name=model.original_name,
            file_path=model.file_path,
            document_type=DocumentType(model.document_type),
            status=DocumentStatus(model.status),
            size_bytes=model.size_bytes,
            chunk_count=model.chunk_count,
            error_message=model.error_message,
            created_at=model.created_at,
            updated_at=model.updated_at,
        )

    @staticmethod
    def _to_model(doc: Document) -> DocumentModel:
        return DocumentModel(
            id=doc.id,
            user_id=doc.user_id,
            filename=doc.filename,
            original_name=doc.original_name,
            file_path=doc.file_path,
            document_type=doc.document_type.value,
            status=doc.status.value,
            size_bytes=doc.size_bytes,
            chunk_count=doc.chunk_count,
            error_message=doc.error_message,
            created_at=doc.created_at,
            updated_at=doc.updated_at,
        )

    # ── Repository Methods ───────────────────────────────────────────────────

    async def create(self, document: Document) -> Document:
        model = self._to_model(document)
        self._session.add(model)
        await self._session.commit()
        await self._session.refresh(model)
        return self._to_entity(model)

    async def get_by_id(self, document_id: UUID) -> Document | None:
        stmt = select(DocumentModel).where(DocumentModel.id == document_id)
        result = await self._session.execute(stmt)
        model = result.scalar_one_or_none()
        return self._to_entity(model) if model else None

    async def get_by_user_id(
        self,
        user_id: UUID,
        skip: int = 0,
        limit: int = 50,
    ) -> list[Document]:
        stmt = (
            select(DocumentModel)
            .where(DocumentModel.user_id == user_id)
            .order_by(DocumentModel.created_at.desc())
            .offset(skip)
            .limit(limit)
        )
        result = await self._session.execute(stmt)
        models = result.scalars().all()
        return [self._to_entity(m) for m in models]

    async def update(self, document: Document) -> Document:
        stmt = select(DocumentModel).where(DocumentModel.id == document.id)
        result = await self._session.execute(stmt)
        model = result.scalar_one_or_none()

        if model:
            model.status = document.status.value
            model.chunk_count = document.chunk_count
            model.error_message = document.error_message
            model.updated_at = document.updated_at
            await self._session.commit()
            await self._session.refresh(model)
            return self._to_entity(model)
        else:
            return await self.create(document)

    async def delete(self, document_id: UUID) -> None:
        stmt = delete(DocumentModel).where(DocumentModel.id == document_id)
        await self._session.execute(stmt)
        await self._session.commit()

    async def count_by_user_id(self, user_id: UUID) -> int:
        stmt = (
            select(func.count())
            .select_from(DocumentModel)
            .where(DocumentModel.user_id == user_id)
        )
        result = await self._session.execute(stmt)
        return result.scalar_one()

    async def get_by_status(
        self,
        status: DocumentStatus,
        limit: int = 100,
    ) -> list[Document]:
        stmt = (
            select(DocumentModel)
            .where(DocumentModel.status == status.value)
            .order_by(DocumentModel.created_at.asc())
            .limit(limit)
        )
        result = await self._session.execute(stmt)
        models = result.scalars().all()
        return [self._to_entity(m) for m in models]
