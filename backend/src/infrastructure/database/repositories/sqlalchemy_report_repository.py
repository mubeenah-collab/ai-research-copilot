"""
SQLAlchemyReportRepository — Infrastructure Layer.

Concrete implementation of IReportRepository using SQLAlchemy AsyncSession.
"""
from __future__ import annotations

from uuid import UUID

from sqlalchemy import delete, func, select
from sqlalchemy.ext.asyncio import AsyncSession

from src.domain.entities.report import Report
from src.domain.repositories.i_report_repository import IReportRepository
from src.infrastructure.database.models.report_model import ReportModel


class SQLAlchemyReportRepository(IReportRepository):
    """SQLAlchemy implementation of IReportRepository."""

    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    # ── Mapping ───────────────────────────────────────────────────────────────

    @staticmethod
    def _to_entity(model: ReportModel) -> Report:
        doc_ids = [UUID(doc_id) for doc_id in (model.document_ids or [])]
        return Report(
            id=model.id,
            user_id=model.user_id,
            title=model.title,
            content=model.content,
            summary=model.summary,
            document_ids=doc_ids,
            created_at=model.created_at,
        )

    @staticmethod
    def _to_model(report: Report) -> ReportModel:
        doc_ids_str = [str(doc_id) for doc_id in report.document_ids]
        return ReportModel(
            id=report.id,
            user_id=report.user_id,
            title=report.title,
            content=report.content,
            summary=report.summary,
            document_ids=doc_ids_str,
            created_at=report.created_at,
        )

    # ── Repository Methods ───────────────────────────────────────────────────

    async def create(self, report: Report) -> Report:
        model = self._to_model(report)
        self._session.add(model)
        await self._session.flush()
        return self._to_entity(model)

    async def get_by_id(self, report_id: UUID) -> Report | None:
        stmt = select(ReportModel).where(ReportModel.id == report_id)
        result = await self._session.execute(stmt)
        model = result.scalar_one_or_none()
        return self._to_entity(model) if model else None

    async def get_by_user_id(
        self,
        user_id: UUID,
        skip: int = 0,
        limit: int = 50,
    ) -> list[Report]:
        stmt = (
            select(ReportModel)
            .where(ReportModel.user_id == user_id)
            .order_by(ReportModel.created_at.desc())
            .offset(skip)
            .limit(limit)
        )
        result = await self._session.execute(stmt)
        models = result.scalars().all()
        return [self._to_entity(m) for m in models]

    async def update(self, report: Report) -> Report:
        stmt = select(ReportModel).where(ReportModel.id == report.id)
        result = await self._session.execute(stmt)
        model = result.scalar_one_or_none()

        if model:
            model.title = report.title
            model.content = report.content
            model.summary = report.summary
            model.document_ids = [str(doc_id) for doc_id in report.document_ids]
            await self._session.flush()
            return self._to_entity(model)
        else:
            return await self.create(report)

    async def delete(self, report_id: UUID) -> None:
        stmt = delete(ReportModel).where(ReportModel.id == report_id)
        await self._session.execute(stmt)
        await self._session.flush()

    async def count_by_user_id(self, user_id: UUID) -> int:
        stmt = (
            select(func.count())
            .select_from(ReportModel)
            .where(ReportModel.user_id == user_id)
        )
        result = await self._session.execute(stmt)
        return result.scalar_one()
