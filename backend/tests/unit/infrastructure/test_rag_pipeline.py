"""
Unit tests — Infrastructure RAG Pipeline.

Tests PromptRegistry, DocumentLoader, DocumentTextSplitter, and RAGChain end-to-end flow.
"""
from __future__ import annotations

import tempfile
from unittest.mock import AsyncMock, MagicMock
from uuid import uuid4

import pytest

from src.config.ai_config import RAGConfig
from src.domain.entities.document import Document
from src.domain.repositories.i_vector_repository import RetrievedChunk
from src.domain.value_objects.document_type import DocumentType
from src.infrastructure.ai.prompts.prompt_registry import PromptRegistry
from src.infrastructure.ai.rag.document_loader import DocumentLoader, LoadedPage
from src.infrastructure.ai.rag.rag_chain import RAGChain
from src.infrastructure.ai.rag.text_splitter import DocumentTextSplitter


# ── PromptRegistry Tests ──────────────────────────────────────────────────────

class TestPromptRegistry:

    def test_format_context_passages(self) -> None:
        chunks = [
            {"document_name": "report.pdf", "page_number": 1, "content": "Revenue grew by 20%."},
            {"document_name": "summary.txt", "page_number": None, "content": "Costs were reduced."},
        ]

        formatted = PromptRegistry.format_context_passages(chunks)

        assert "[Source 1: report.pdf, Page 1]" in formatted
        assert "[Source 2: summary.txt]" in formatted
        assert "Revenue grew by 20%" in formatted

    def test_get_rag_prompts(self) -> None:
        system, user = PromptRegistry.get_rag_prompts("Context text", "User question")

        assert "AI Copilot" in system
        assert "Context text" in user
        assert "User question" in user


# ── DocumentTextSplitter Tests ────────────────────────────────────────────────

class TestDocumentTextSplitter:

    def test_split_pages_into_chunks(self) -> None:
        config = RAGConfig(chunk_size=100, chunk_overlap=20, max_retrieval_docs=5, similarity_threshold=0.7)
        splitter = DocumentTextSplitter(config=config)

        doc_id = uuid4()
        pages = [
            LoadedPage(content="Page one text content that is quite long to be split into multiple chunks.", page_number=1),
            LoadedPage(content="Page two text content.", page_number=2),
        ]

        chunks = splitter.split_pages_into_chunks(doc_id, pages, original_filename="test.pdf")

        assert len(chunks) >= 2
        assert chunks[0].document_id == doc_id
        assert chunks[0].metadata["page_number"] == 1
        assert chunks[0].metadata["document_name"] == "test.pdf"


# ── DocumentLoader Tests ──────────────────────────────────────────────────────

class TestDocumentLoader:

    def test_load_text_file(self) -> None:
        with tempfile.NamedTemporaryFile("w+", suffix=".txt", delete=False, encoding="utf-8") as f:
            f.write("Sample file text content for testing.")
            f.flush()
            file_path = f.name

        pages = DocumentLoader.load(file_path, DocumentType.TXT)

        assert len(pages) == 1
        assert pages[0].content == "Sample file text content for testing."


# ── RAGChain Tests ─────────────────────────────────────────────────────────────

class TestRAGChain:

    @pytest.mark.asyncio
    async def test_ingest_text_document(self) -> None:
        mock_llm = MagicMock()
        mock_embed = AsyncMock()
        mock_embed.embed_documents.return_value = [[0.1] * 3072]

        mock_vector_repo = AsyncMock()
        mock_chunk_repo = AsyncMock()
        mock_chunk_repo.create_many.side_effect = lambda chunks: chunks

        rag = RAGChain(
            llm_service=mock_llm,
            embedding_service=mock_embed,
            vector_repository=mock_vector_repo,
            chunk_repository=mock_chunk_repo,
        )

        with tempfile.NamedTemporaryFile("w+", suffix=".txt", delete=False, encoding="utf-8") as f:
            f.write("Hello world document content for RAG chain testing.")
            f.flush()
            file_path = f.name

        doc = Document.create(
            user_id=uuid4(),
            filename="test.txt",
            original_name="test.txt",
            file_path=file_path,
            document_type=DocumentType.TXT,
            size_bytes=100,
        )

        chunks = await rag.ingest_document(doc)

        assert len(chunks) >= 1
        mock_chunk_repo.create_many.assert_called_once()
        mock_embed.embed_documents.assert_called_once()
        mock_vector_repo.upsert.assert_called_once()

    @pytest.mark.asyncio
    async def test_query_grounded_response(self) -> None:
        mock_llm = AsyncMock()
        mock_llm.generate.return_value = "According to [Source 1], revenue grew 20%."

        mock_embed = AsyncMock()
        mock_embed.embed_query.return_value = [0.1] * 3072

        retrieved_chunk = RetrievedChunk(
            chunk_id="chunk-123",
            document_id=str(uuid4()),
            document_name="q3_report.pdf",
            content="Revenue grew by 20% in Q3.",
            relevance_score=0.92,
            page_number=4,
        )

        mock_vector_repo = AsyncMock()
        mock_vector_repo.similarity_search.return_value = [retrieved_chunk]

        rag = RAGChain(
            llm_service=mock_llm,
            embedding_service=mock_embed,
            vector_repository=mock_vector_repo,
            chunk_repository=AsyncMock(),
        )

        response = await rag.query("How much did revenue grow?")

        assert "revenue grew 20%" in response.answer
        assert len(response.sources) == 1
        assert response.sources[0].document_name == "q3_report.pdf"
        assert response.sources[0].relevance_score == 0.92
        mock_llm.generate.assert_called_once()
