"""
Unit tests — AI Use-Cases (Application Layer).

Tests ChatUseCase and GenerateReportUseCase.
"""
from __future__ import annotations

from unittest.mock import AsyncMock, MagicMock
from uuid import uuid4

import pytest

from src.application.dtos.ai_dtos import ChatRequestDTO, GenerateReportRequestDTO
from src.application.use_cases.ai.chat_use_case import ChatUseCase
from src.application.use_cases.ai.generate_report_use_case import GenerateReportUseCase
from src.domain.entities.chunk import Chunk
from src.domain.entities.conversation import Conversation
from src.domain.entities.report import Report
from src.domain.entities.message import Source
from src.domain.errors.validation_error import DomainValidationError
from src.infrastructure.ai.agents.crew_orchestrator import SynthesizedReportOutput
from src.infrastructure.ai.orchestration.multimodal_orchestrator import (
    MultimodalResponse,
)


class TestChatUseCase:

    @pytest.mark.asyncio
    async def test_chat_create_new_conversation(self) -> None:
        user_id = uuid4()
        conv = Conversation.create(user_id=user_id, title="How does RAG work?")

        mock_conv_repo = AsyncMock()
        mock_conv_repo.create.return_value = conv

        mock_msg_repo = AsyncMock()
        mock_msg_repo.create.side_effect = lambda m: m

        mock_orchestrator = AsyncMock()
        mock_orchestrator.execute_query.return_value = MultimodalResponse(
            answer="RAG retrieves relevant passages.",
            sources=[Source(str(uuid4()), "rag.pdf", "text", 0.9)],
            mode="text",
        )

        use_case = ChatUseCase(
            conversation_repository=mock_conv_repo,
            message_repository=mock_msg_repo,
            orchestrator=mock_orchestrator,
        )

        dto = ChatRequestDTO(
            user_id=user_id,
            question="How does RAG work?",
        )

        response = await use_case.execute(dto)

        assert response.conversation_id == conv.id
        assert response.user_message.content == "How does RAG work?"
        assert response.assistant_message.content == "RAG retrieves relevant passages."
        assert len(response.assistant_message.sources) == 1
        mock_conv_repo.create.assert_called_once()
        mock_msg_repo.create.assert_called()


class TestGenerateReportUseCase:

    @pytest.mark.asyncio
    async def test_generate_report_success(self) -> None:
        user_id = uuid4()
        doc_id = uuid4()

        chunk = Chunk.create(doc_id, "Sample passage content for report synthesis.", 0)

        mock_chunk_repo = AsyncMock()
        mock_chunk_repo.get_by_document_id.return_value = [chunk]

        mock_report_repo = AsyncMock()
        mock_report_repo.create.side_effect = lambda r: r

        mock_orchestrator = AsyncMock()
        mock_orchestrator.generate_report.return_value = SynthesizedReportOutput(
            title="Q3 Strategy Report",
            content="## Executive Summary\nStrategic summary content.\n\n## Body\nDetailed analysis.",
            summary="Strategic summary content.",
        )

        use_case = GenerateReportUseCase(
            report_repository=mock_report_repo,
            chunk_repository=mock_chunk_repo,
            orchestrator=mock_orchestrator,
        )

        dto = GenerateReportRequestDTO(
            user_id=user_id,
            title="Q3 Strategy Report",
            document_ids=[doc_id],
        )

        response = await use_case.execute(dto)

        assert response.title == "Q3 Strategy Report"
        assert response.word_count > 0
        assert "Executive Summary" in response.content
        mock_report_repo.create.assert_called_once()

    @pytest.mark.asyncio
    async def test_generate_report_no_document_ids_raises_error(self) -> None:
        use_case = GenerateReportUseCase(
            report_repository=AsyncMock(),
            chunk_repository=AsyncMock(),
            orchestrator=AsyncMock(),
        )

        dto = GenerateReportRequestDTO(user_id=uuid4(), title="Empty Report", document_ids=[])

        with pytest.raises(DomainValidationError, match="At least one document ID"):
            await use_case.execute(dto)
