"""
GenerateReportUseCase — Application Layer.

Orchestrates multi-agent report synthesis:
  1. Retrieve source document chunks via IChunkRepository for specified document_ids.
  2. Invoke ReportCrewOrchestrator to synthesize text + visual findings.
  3. Create Report domain entity.
  4. Persist Report entity in IReportRepository.
  5. Return ReportResponseDTO.
"""
from __future__ import annotations

from src.application.dtos.ai_dtos import (
    GenerateReportRequestDTO,
    ReportResponseDTO,
)
from src.domain.entities.report import Report
from src.domain.errors.validation_error import DomainValidationError
from src.domain.repositories.i_chunk_repository import IChunkRepository
from src.domain.repositories.i_report_repository import IReportRepository
from src.infrastructure.ai.agents.crew_orchestrator import ReportCrewOrchestrator


class GenerateReportUseCase:
    """Use-case for synthesizing structured research reports."""

    def __init__(
        self,
        report_repository: IReportRepository,
        chunk_repository: IChunkRepository,
        orchestrator: ReportCrewOrchestrator,
    ) -> None:
        self._report_repo = report_repository
        self._chunk_repo = chunk_repository
        self._orchestrator = orchestrator

    async def execute(self, dto: GenerateReportRequestDTO) -> ReportResponseDTO:
        """Execute report synthesis.

        Args:
            dto: GenerateReportRequestDTO payload.

        Returns:
            ReportResponseDTO.

        Raises:
            DomainValidationError: If document_ids is empty or no content is found.
        """
        if not dto.document_ids:
            raise DomainValidationError("At least one document ID must be specified for report generation.")

        # 1. Fetch text chunks across all requested documents
        passages: list[str] = []
        for doc_id in dto.document_ids:
            chunks = await self._chunk_repo.get_by_document_id(doc_id)
            for c in chunks:
                passages.append(c.content)

        if not passages:
            passages = ["No document text passages available for synthesis."]

        # 2. Run multi-agent report synthesis
        output = await self._orchestrator.generate_report(
            topic_or_title=dto.title,
            context_passages=passages,
        )

        # 3. Create and persist Report entity
        report = Report.create(
            user_id=dto.user_id,
            title=output.title,
            content=output.content,
            summary=output.summary,
            document_ids=dto.document_ids,
        )
        saved_report = await self._report_repo.create(report)

        # 4. Return DTO
        return ReportResponseDTO(
            id=saved_report.id,
            user_id=saved_report.user_id,
            title=saved_report.title,
            content=saved_report.content,
            summary=saved_report.summary,
            document_ids=saved_report.document_ids,
            word_count=saved_report.word_count,
            created_at=saved_report.created_at,
        )
