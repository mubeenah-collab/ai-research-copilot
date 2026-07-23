"""
Unit tests — Infrastructure AI Services.

Tests GeminiLLMService, GeminiVisionService, and GeminiEmbeddingService.
Uses unittest.mock.patch to mock google.generativeai SDK calls without making network requests.
"""
from __future__ import annotations

from unittest.mock import AsyncMock, MagicMock, patch

import pytest

from src.config.ai_config import (
    GeminiEmbeddingConfig,
    GeminiLLMConfig,
    GeminiVisionConfig,
)
from src.domain.errors.validation_error import DomainValidationError
from src.infrastructure.ai.embeddings.gemini_embedding_service import (
    GeminiEmbeddingService,
)
from src.infrastructure.ai.llm.gemini_llm_service import GeminiLLMService
from src.infrastructure.ai.vlm.gemini_vision_service import GeminiVisionService


# ── Fixtures ──────────────────────────────────────────────────────────────────

@pytest.fixture
def llm_config() -> GeminiLLMConfig:
    return GeminiLLMConfig(
        api_key="test-api-key",
        model="gemini-1.5-pro",
        temperature=0.7,
        max_output_tokens=2048,
        top_p=0.95,
        top_k=40,
    )


@pytest.fixture
def vision_config() -> GeminiVisionConfig:
    return GeminiVisionConfig(
        api_key="test-api-key",
        model="gemini-1.5-pro",
        temperature=0.7,
        max_output_tokens=2048,
    )


@pytest.fixture
def embedding_config() -> GeminiEmbeddingConfig:
    return GeminiEmbeddingConfig(
        api_key="test-api-key",
        model="models/text-embedding-004",
    )


# ══════════════════════════════════════════════════════════════════════════════
# GeminiLLMService
# ══════════════════════════════════════════════════════════════════════════════

class TestGeminiLLMService:

    @patch("google.generativeai.GenerativeModel")
    @patch("google.generativeai.configure")
    @pytest.mark.asyncio
    async def test_generate_text_success(
        self, mock_configure, mock_gen_model_cls, llm_config: GeminiLLMConfig
    ) -> None:
        mock_model_instance = MagicMock()
        mock_response = MagicMock()
        mock_response.text = "Generated AI response."
        mock_model_instance.generate_content_async = AsyncMock(return_value=mock_response)
        mock_gen_model_cls.return_value = mock_model_instance

        service = GeminiLLMService(config=llm_config)
        result = await service.generate("What is Clean Architecture?")

        assert result == "Generated AI response."
        mock_configure.assert_called_once_with(api_key="test-api-key")
        mock_model_instance.generate_content_async.assert_called_once()

    @patch("google.generativeai.GenerativeModel")
    @patch("google.generativeai.configure")
    @pytest.mark.asyncio
    async def test_generate_stream(
        self, mock_configure, mock_gen_model_cls, llm_config: GeminiLLMConfig
    ) -> None:
        chunk1 = MagicMock()
        chunk1.text = "Hello "
        chunk2 = MagicMock()
        chunk2.text = "World!"

        async def async_generator():
            for c in [chunk1, chunk2]:
                yield c

        mock_model_instance = MagicMock()
        mock_model_instance.generate_content_async = AsyncMock(return_value=async_generator())
        mock_gen_model_cls.return_value = mock_model_instance

        service = GeminiLLMService(config=llm_config)

        chunks = []
        async for token in service.generate_stream("Stream test"):
            chunks.append(token)

        assert chunks == ["Hello ", "World!"]

    @patch("google.generativeai.GenerativeModel")
    @patch("google.generativeai.configure")
    @pytest.mark.asyncio
    async def test_count_tokens(
        self, mock_configure, mock_gen_model_cls, llm_config: GeminiLLMConfig
    ) -> None:
        mock_model_instance = MagicMock()
        mock_result = MagicMock()
        mock_result.total_tokens = 42
        mock_model_instance.count_tokens_async = AsyncMock(return_value=mock_result)
        mock_gen_model_cls.return_value = mock_model_instance

        service = GeminiLLMService(config=llm_config)
        tokens = await service.count_tokens("Sample text snippet")

        assert tokens == 42


# ══════════════════════════════════════════════════════════════════════════════
# GeminiVisionService
# ══════════════════════════════════════════════════════════════════════════════

class TestGeminiVisionService:

    @patch("google.generativeai.GenerativeModel")
    @patch("google.generativeai.configure")
    @pytest.mark.asyncio
    async def test_analyze_non_existent_image_raises_error(
        self, mock_configure, mock_gen_model_cls, vision_config: GeminiVisionConfig
    ) -> None:
        service = GeminiVisionService(config=vision_config)

        with pytest.raises(DomainValidationError, match="Image file not found"):
            await service.analyze_image("/non/existent/image.png", "Describe image")

    @patch("PIL.Image.open")
    @patch("os.path.exists", return_value=True)
    @patch("google.generativeai.GenerativeModel")
    @patch("google.generativeai.configure")
    @pytest.mark.asyncio
    async def test_analyze_image_success(
        self, mock_configure, mock_gen_model_cls, mock_exists, mock_pil_open, vision_config: GeminiVisionConfig
    ) -> None:
        mock_model_instance = MagicMock()
        mock_response = MagicMock()
        mock_response.text = "Visual analysis result."
        mock_model_instance.generate_content_async = AsyncMock(return_value=mock_response)
        mock_gen_model_cls.return_value = mock_model_instance
        mock_pil_open.return_value = MagicMock()

        service = GeminiVisionService(config=vision_config)
        result = await service.analyze_image("/valid/path/chart.png", "Analyze chart")

        assert result == "Visual analysis result."
        mock_pil_open.assert_called_once_with("/valid/path/chart.png")


# ══════════════════════════════════════════════════════════════════════════════
# GeminiEmbeddingService
# ══════════════════════════════════════════════════════════════════════════════

class TestGeminiEmbeddingService:

    @patch("google.generativeai.embed_content")
    @patch("google.generativeai.configure")
    @pytest.mark.asyncio
    async def test_embed_documents(
        self, mock_configure, mock_embed_content, embedding_config: GeminiEmbeddingConfig
    ) -> None:
        mock_embed_content.return_value = {
            "embedding": [[0.1] * 768, [0.2] * 768]
        }

        service = GeminiEmbeddingService(config=embedding_config)
        embeddings = await service.embed_documents(["doc 1 text", "doc 2 text"])

        assert len(embeddings) == 2
        assert len(embeddings[0]) == 768
        assert service.get_embedding_dimension() == 768
        mock_embed_content.assert_called_once_with(
            model="models/text-embedding-004",
            content=["doc 1 text", "doc 2 text"],
            task_type="retrieval_document",
        )

    @patch("google.generativeai.embed_content")
    @patch("google.generativeai.configure")
    @pytest.mark.asyncio
    async def test_embed_query(
        self, mock_configure, mock_embed_content, embedding_config: GeminiEmbeddingConfig
    ) -> None:
        mock_embed_content.return_value = {
            "embedding": [0.5] * 768
        }

        service = GeminiEmbeddingService(config=embedding_config)
        vector = await service.embed_query("User search query")

        assert len(vector) == 768
        assert vector[0] == 0.5
        mock_embed_content.assert_called_once_with(
            model="models/text-embedding-004",
            content="User search query",
            task_type="retrieval_query",
        )
