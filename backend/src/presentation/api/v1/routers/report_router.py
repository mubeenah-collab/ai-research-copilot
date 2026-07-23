"""
Report Router — Presentation Layer.

FastAPI APIRouter for Multi-Agent AI Report Synthesis:
  - POST /reports/generate (Synthesize Markdown report from document_ids)
  - GET  /reports/{id}     (Retrieve Report by primary key)
"""
from __future__ import annotations

from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from src.application.dtos.ai_dtos import GenerateReportRequestDTO
from src.application.use_cases.ai.generate_report_use_case import GenerateReportUseCase
from src.domain.entities.user import User
from src.domain.errors.domain_error import DomainError
from src.domain.errors.not_found_error import NotFoundError
from src.infrastructure.ai.agents.crew_orchestrator import ReportCrewOrchestrator
from src.presentation.api.v1.schemas.report_schemas import (
    GenerateReportRequest,
    ReportResponse,
)
from src.presentation.dependencies.container import (
    get_chunk_repository,
    get_crew_orchestrator,
    get_current_user,
    get_db,
    get_report_repository,
)

router = APIRouter(prefix="/reports", tags=["Reports"])


@router.post(
    "/generate",
    response_model=ReportResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Synthesize a comprehensive Markdown research report using CrewAI agents",
)
async def generate_report(
    req: GenerateReportRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
    orchestrator: ReportCrewOrchestrator = Depends(get_crew_orchestrator),
) -> ReportResponse:
    """Synthesize Markdown report from document sources."""
    use_case = GenerateReportUseCase(
        report_repository=get_report_repository(db),
        chunk_repository=get_chunk_repository(db),
        orchestrator=orchestrator,
    )

    try:
        res = await use_case.execute(
            GenerateReportRequestDTO(
                user_id=current_user.id,
                title=req.title,
                document_ids=req.document_ids,
            )
        )
        return ReportResponse(
            id=res.id,
            user_id=res.user_id,
            title=res.title,
            content=res.content,
            summary=res.summary,
            document_ids=res.document_ids,
            word_count=res.word_count,
            created_at=res.created_at,
        )
    except DomainError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(exc),
        ) from exc


@router.get(
    "/{report_id}",
    response_model=ReportResponse,
    summary="Retrieve a generated Report by ID",
)
async def get_report(
    report_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> ReportResponse:
    """Retrieve Report by primary key."""
    report_repo = get_report_repository(db)
    report = await report_repo.get_by_id(report_id)

    if not report or report.user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Report with ID '{report_id}' not found.",
        )

    return ReportResponse(
        id=report.id,
        user_id=report.user_id,
        title=report.title,
        content=report.content,
        summary=report.summary,
        document_ids=report.document_ids,
        word_count=report.word_count,
        created_at=report.created_at,
    )
