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
        full_prompt = prompt
        if system_prompt:
            full_prompt = f"System Instruction: {system_prompt}\n\nUser Question: {prompt}"

        logger.debug("Generating text response with Gemini model %s", self._config.model)

        response = await self._genai_model.generate_content_async(
            full_prompt,
            generation_config=self._get_generation_config(),
        )

        return response.text if response and response.text else ""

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

        response_stream = await self._genai_model.generate_content_async(
            full_prompt,
            generation_config=self._get_generation_config(),
            stream=True,
        )

        async for chunk in response_stream:
            if chunk.text:
                yield chunk.text

    async def count_tokens(self, text: str) -> int:
        """Count tokens using Gemini tokenizer."""
        result = await self._genai_model.count_tokens_async(text)
        return result.total_tokens if result else len(text.split())
