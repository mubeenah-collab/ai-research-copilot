"""Prompt Registry — public API."""
from src.infrastructure.ai.prompts.prompt_registry import (
    RAG_SYSTEM_PROMPT,
    RAG_USER_PROMPT,
    REPORT_SYSTEM_PROMPT,
    SUMMARY_SYSTEM_PROMPT,
    VISION_SYSTEM_PROMPT,
    PromptRegistry,
)

__all__ = [
    "PromptRegistry",
    "RAG_SYSTEM_PROMPT",
    "RAG_USER_PROMPT",
    "VISION_SYSTEM_PROMPT",
    "SUMMARY_SYSTEM_PROMPT",
    "REPORT_SYSTEM_PROMPT",
]
