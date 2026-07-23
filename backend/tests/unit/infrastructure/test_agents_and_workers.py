"""
Unit tests — Infrastructure AI Agents & Document Background Worker.

Tests CrewAI agent factories, ReportCrewOrchestrator synthesis, and process_document_background worker state machine.
"""
from __future__ import annotations

import tempfile
from unittest.mock import AsyncMock, MagicMock
from uuid import uuid4

import pytest

from src.domain.entities.document import Document
from src.domain.value_objects.document_type import DocumentStatus, DocumentType
from src.infrastructure.ai.agents.crew_orchestrator import (
    ReportCrewOrchestrator,
    SynthesizedReportOutput,
)
from src.infrastructure.ai.agents.research_agent import create_research_agent
from src.infrastructure.ai.agents.synthesis_agent import create_synthesis_agent
from src.infrastructure.ai.agents.vision_agent import create_vision_agent
from src.workers.document_worker import process_document_background


# ── Agent Factories Tests ─────────────────────────────────────────────────────

class TestAgentFactories:

    def test_create_research_agent(self) -> None:
        agent = create_research_agent()
        if agent is not None:
            assert agent.role == "Senior Document Research Specialist"

    def test_create_vision_agent(self) -> None:
        agent = create_vision_agent()
        if agent is not None:
            assert agent.role == "Multimodal Visual Analyst"

    def test_create_synthesis_agent(self) -> None:
        agent = create_synthesis_agent()
        if agent is not None:
            assert agent.role == "Lead Report Synthesis Editor"


# ── ReportCrewOrchestrator Tests ──────────────────────────────────────────────

class TestReportCrewOrchestrator:

    @pytest.mark.asyncio
    async def test_generate_report_fallback(self) -> None:
        mock_llm = AsyncMock()
        mock_llm.generate.return_value = (
            "## Executive Summary\nThis is a synthesized summary.\n\n"
            "## Findings\nDetails here."
        )

        orchestrator = ReportCrewOrchestrator(llm_service=mock_llm)

        output = await orchestrator.generate_report(
            topic_or_title="Q3 Performance Report",
            context_passages=["Passage 1 text", "Passage 2 text"],
            visual_descriptions=["Chart shows 15% increase"],
        )

        assert isinstance(output, SynthesizedReportOutput)
        assert output.title == "Q3 Performance Report"
        assert "Executive Summary" in output.content
        assert output.summary is not None
        mock_llm.generate.assert_called_once()

    def test_extract_summary(self) -> None:
        text = "## Executive Summary\nFirst summary sentence. Second summary sentence.\n\n## Main Body\nBody text."
        summary = ReportCrewOrchestrator._extract_summary(text)
        assert "First summary sentence." in summary


# ── Document Worker Tests ─────────────────────────────────────────────────────

class TestDocumentWorker:

    @pytest.mark.asyncio
    async def test_process_document_success(self) -> None:
        doc = Document.create(
            user_id=uuid4(),
            filename="abc.pdf",
            original_name="report.pdf",
            file_path="/tmp/report.pdf",
            document_type=DocumentType.PDF,
            size_bytes=1024,
        )

        mock_doc_repo = AsyncMock()
        mock_doc_repo.get_by_id.return_value = doc
        mock_doc_repo.update.side_effect = lambda d: d

        mock_rag_chain = AsyncMock()
        mock_rag_chain.ingest_document.return_value = [MagicMock(), MagicMock()]  # 2 chunks

        await process_document_background(
            document_id=doc.id,
            document_repository=mock_doc_repo,
            rag_chain=mock_rag_chain,
        )

        assert doc.status == DocumentStatus.COMPLETED
        assert doc.chunk_count == 2
        assert doc.error_message is None
        mock_rag_chain.ingest_document.assert_called_once_with(doc)

    @pytest.mark.asyncio
    async def test_process_document_failure(self) -> None:
        doc = Document.create(
            user_id=uuid4(),
            filename="abc.pdf",
            original_name="report.pdf",
            file_path="/tmp/report.pdf",
            document_type=DocumentType.PDF,
            size_bytes=1024,
        )

        mock_doc_repo = AsyncMock()
        mock_doc_repo.get_by_id.return_value = doc
        mock_doc_repo.update.side_effect = lambda d: d

        mock_rag_chain = AsyncMock()
        mock_rag_chain.ingest_document.side_effect = RuntimeError("PDF parsing error")

        await process_document_background(
            document_id=doc.id,
            document_repository=mock_doc_repo,
            rag_chain=mock_rag_chain,
        )

        assert doc.status == DocumentStatus.FAILED
        assert "PDF parsing error" in doc.error_message
