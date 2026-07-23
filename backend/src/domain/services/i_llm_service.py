"""
ILLMService — Domain Layer.

Abstract interface for text generation via a Large Language Model.

Concrete implementation:
    src/infrastructure/ai/llm/gemini_llm_service.py
    Uses: google-generativeai + LangChain (ChatGoogleGenerativeAI)

Design notes:
  - generate()        returns a complete response (use for short exchanges).
  - generate_stream() is an async generator for SSE streaming (use for chat).
  - count_tokens()    enables pre-flight token budget checks.

All implementations must NOT store state between calls — each call
is independently stateful based on the prompt provided.
"""
from __future__ import annotations

from abc import ABC, abstractmethod
from typing import AsyncIterator


class ILLMService(ABC):
    """Contract for LLM text generation (Gemini 1.5 Pro)."""

    @abstractmethod
    async def generate(
        self,
        prompt: str,
        system_prompt: str | None = None,
    ) -> str:
        """Generate a complete text response for the given prompt.

        Use this for non-interactive tasks (summarisation, classification)
        where you do not need streaming.

        Args:
            prompt:        The user/query prompt.
            system_prompt: Optional system-level instruction prepended
                           to the conversation context.

        Returns:
            Complete generated response string.
        """
        ...

    @abstractmethod
    def generate_stream(
        self,
        prompt: str,
        system_prompt: str | None = None,
    ) -> AsyncIterator[str]:
        """Stream generated text tokens as they are produced.

        Returns an async iterator — callers use:
            async for token in service.generate_stream(prompt):
                yield token

        Args:
            prompt:        The user/query prompt.
            system_prompt: Optional system-level instruction.

        Returns:
            AsyncIterator yielding text chunks (not full sentences).
        """
        ...

    @abstractmethod
    async def count_tokens(self, text: str) -> int:
        """Estimate the number of tokens the model will use for the given text.

        Useful for pre-flight checks to avoid exceeding context limits.

        Args:
            text: The input text to count tokens for.

        Returns:
            Estimated token count.
        """
        ...
