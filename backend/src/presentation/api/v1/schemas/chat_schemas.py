"""
Chat Schemas — Pydantic v2 models for API request/response validation.
"""
from __future__ import annotations

from datetime import datetime
from typing import Any
from uuid import UUID

from pydantic import BaseModel, Field


class ChatRequest(BaseModel):
    """Chat request payload."""
    question: str = Field(..., min_length=1, json_schema_extra={"example": "What are the key findings in Q3?"})
    conversation_id: UUID | None = Field(default=None, json_schema_extra={"example": "3fa85f64-5717-4562-b3fc-2c963f66afa6"})
    document_id: UUID | None = Field(default=None, json_schema_extra={"example": "3fa85f64-5717-4562-b3fc-2c963f66afa6"})
    image_path: str | None = Field(default=None, json_schema_extra={"example": "/uploads/raw/image.png"})


class UploadChatImageResponse(BaseModel):
    """Chat image upload response schema."""
    image_path: str
    filename: str


class SourceSchema(BaseModel):
    """Citation source schema."""
    document_id: str
    document_name: str
    chunk_content: str
    relevance_score: float
    chunk_index: int = 0
    page_number: int | None = None


class ChatMessageSchema(BaseModel):
    """Single message response schema."""
    id: UUID
    role: str
    content: str
    image_path: str | None = None
    sources: list[SourceSchema] = []
    created_at: datetime


class ChatResponse(BaseModel):
    """Chat turn response schema."""
    conversation_id: UUID
    user_message: ChatMessageSchema
    assistant_message: ChatMessageSchema
