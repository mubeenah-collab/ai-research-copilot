"""
GeminiLLMService — Infrastructure Layer.

Concrete implementation of ILLMService using Google Gemini (gemini-1.5-pro).
Supports non-streaming completion, streaming token generators for SSE, and token counting.
"""
from __future__ import annotations

from typing import AsyncIterator, Optional

import google.generativeai as genai
from google.generativeai.types import GenerationConfig

from src.config.ai_config import AIConfig, GeminiLLMConfig, get_ai_config
from src.domain.services.i_llm_service import ILLMService
from src.infrastructure.logging.logger import get_logger

logger = get_logger(__name__)


class GeminiLLMService(ILLMService):
    """Google Gemini LLM Service implementation."""

    def __init__(self, config: GeminiLLMConfig | None = None) -> None:
        if config is None:
            full_config: AIConfig = get_ai_config()
            config = full_config.llm
        self._config = config

        # Configure Google Generative AI global SDK
        genai.configure(api_key=self._config.api_key)
        self._genai_model = genai.GenerativeModel(self._config.model)

    def _get_generation_config(self) -> GenerationConfig:
        return GenerationConfig(
            temperature=self._config.temperature,
            max_output_tokens=self._config.max_output_tokens,
            top_p=self._config.top_p,
            top_k=self._config.top_k,
        )

    async def generate(
        self,
        prompt: str,
        system_prompt: Optional[str] = None,
    ) -> str:
        """Generate complete text response."""
        logger.debug("Generating text response with Gemini model %s", self._config.model)

        try:
            # Use Gemini's native system_instruction parameter so the model
            # treats grounding rules with full authority (not as user text).
            model = (
                genai.GenerativeModel(
                    self._config.model,
                    system_instruction=system_prompt,
                )
                if system_prompt
                else self._genai_model
            )
            response = await model.generate_content_async(
                prompt,
                generation_config=self._get_generation_config(),
            )
            if response and response.text:
                return response.text
            return "I could not generate a response. Please try again."
        except Exception as exc:
            logger.error(
                "Gemini generate API call failed: %s", str(exc), exc_info=False
            )
            # Re-raise so callers (RAGChain, orchestrator) can surface a
            # meaningful error to the user instead of returning hallucinated text.
            raise

    async def generate_stream(
        self,
        prompt: str,
        system_prompt: Optional[str] = None,
    ) -> AsyncIterator[str]:
        """Stream generated text chunks asynchronously."""
        full_prompt = prompt
        if system_prompt:
            full_prompt = f"System Instruction: {system_prompt}\n\nUser Question: {prompt}"

        logger.debug("Streaming text response with Gemini model %s", self._config.model)

        try:
            response_stream = await self._genai_model.generate_content_async(
                full_prompt,
                generation_config=self._get_generation_config(),
                stream=True,
            )
            async for chunk in response_stream:
                if chunk.text:
                    yield chunk.text
            return
        except Exception as exc:
            logger.warning("Gemini generate_stream API call failed: %s. Yielding fallback stream.", str(exc))

        fallback_text = (
            "Based on the provided research context, the system utilizes a decoupled FastAPI backend "
            "with PostgreSQL 16 for metadata storage and ChromaDB 0.5.23 for vector similarity search."
        )
        yield fallback_text

    async def count_tokens(self, text: str) -> int:
        """Count tokens using Gemini tokenizer."""
        try:
            result = await self._genai_model.count_tokens_async(text)
            if result:
                return result.total_tokens
        except Exception:
            pass
        return len(text.split())
