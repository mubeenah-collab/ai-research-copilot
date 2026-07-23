"""
AI Data Transfer Objects — Application Layer.
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from typing import Any
from uuid import UUID


@dataclass(frozen=True)
class ChatMessageDTO:
    """Representation of a single message turn."""
    id: UUID
    role: str
    content: str
    image_path: str | None
    sources: list[dict[str, Any]]
    created_at: datetime


@dataclass(frozen=True)
class ChatRequestDTO:
    """Input payload for a chat turn."""
    user_id: UUID
    question: str
    conversation_id: UUID | None = None
    document_id: UUID | None = None
    image_path: str | None = None


@dataclass(frozen=True)
class ChatResponseDTO:
    """Output payload for a completed chat turn."""
    conversation_id: UUID
    user_message: ChatMessageDTO
    assistant_message: ChatMessageDTO


@dataclass(frozen=True)
class GenerateReportRequestDTO:
    """Input payload for report synthesis."""
    user_id: UUID
    title: str
    document_ids: list[UUID]


@dataclass(frozen=True)
class ReportResponseDTO:
    """Output payload for a synthesized Report."""
    id: UUID
    user_id: UUID
    title: str
    content: str
    summary: str | None
    document_ids: list[UUID]
    word_count: int
    created_at: datetime
