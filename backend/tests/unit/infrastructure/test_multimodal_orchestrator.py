"""
Unit tests — MultimodalOrchestrator.

Tests pure text RAG, pure image VLM, and hybrid query fusion execution modes.
"""
from __future__ import annotations

from unittest.mock import AsyncMock, MagicMock
from uuid import uuid4

import pytest

from src.domain.entities.message import Source
from src.infrastructure.ai.orchestration.multimodal_orchestrator import (
    MultimodalOrchestrator,
    MultimodalResponse,
)
from src.infrastructure.ai.rag.rag_chain import RAGResponse


class TestMultimodalOrchestrator:

    @pytest.mark.asyncio
    async def test_pure_text_query_mode(self) -> None:
        mock_rag = AsyncMock()
        mock_rag.query.return_value = RAGResponse(
            answer="Text document answer.",
            sources=[Source(str(uuid4()), "doc.pdf", "text", 0.9)],
            retrieved_chunks=[],
        )

        mock_vision = AsyncMock()
        mock_llm = AsyncMock()

        orchestrator = MultimodalOrchestrator(
            rag_chain=mock_rag,
            vision_service=mock_vision,
            llm_service=mock_llm,
        )

        response = await orchestrator.execute_query(question="What is the strategy?")

        assert isinstance(response, MultimodalResponse)
        assert response.mode == "text"
        assert response.answer == "Text document answer."
        assert len(response.sources) == 1
        mock_rag.query.assert_called_once_with("What is the strategy?", document_id=None)
        mock_vision.analyze_image.assert_not_called()

    @pytest.mark.asyncio
    async def test_pure_image_query_mode(self, tmp_path) -> None:
        test_img = tmp_path / "diagram.png"
        test_img.write_bytes(b"fake image data")

        mock_rag = AsyncMock()
        mock_vision = AsyncMock()
        mock_vision.analyze_image.return_value = "Image shows a architecture flowchart."
        mock_llm = AsyncMock()

        orchestrator = MultimodalOrchestrator(
            rag_chain=mock_rag,
            vision_service=mock_vision,
            llm_service=mock_llm,
        )

        response = await orchestrator.execute_query(
            question="Describe this diagram",
            image_path=str(test_img),
        )

        assert isinstance(response, MultimodalResponse)
        assert response.mode == "image"
        assert "architecture flowchart" in response.answer
        mock_vision.analyze_image.assert_called_once_with(str(test_img), "Describe this diagram")
        mock_rag.query.assert_not_called()

    @pytest.mark.asyncio
    async def test_hybrid_query_fusion_mode(self, tmp_path) -> None:
        test_img = tmp_path / "chart.png"
        test_img.write_bytes(b"fake chart data")

        doc_id = uuid4()
        mock_rag = AsyncMock()
        mock_rag.query.return_value = RAGResponse(
            answer="Text findings indicate 20% growth.",
            sources=[Source(str(doc_id), "report.pdf", "text", 0.95)],
            retrieved_chunks=[],
        )

        mock_vision = AsyncMock()
        mock_vision.analyze_image.return_value = "Chart confirms upward trend."

        mock_llm = AsyncMock()
        mock_llm.generate.return_value = "Fused answer: Both document text and chart confirm 20% growth."

        orchestrator = MultimodalOrchestrator(
            rag_chain=mock_rag,
            vision_service=mock_vision,
            llm_service=mock_llm,
        )

        response = await orchestrator.execute_query(
            question="Validate the growth claims",
            image_path=str(test_img),
            document_id=doc_id,
        )

        assert isinstance(response, MultimodalResponse)
        assert response.mode == "hybrid"
        assert "Fused answer" in response.answer
        assert len(response.sources) == 1
        assert response.image_analysis == "Chart confirms upward trend."
        mock_rag.query.assert_called_once_with("Validate the growth claims", document_id=doc_id)
        mock_vision.analyze_image.assert_called_once()
        mock_llm.generate.assert_called_once()
