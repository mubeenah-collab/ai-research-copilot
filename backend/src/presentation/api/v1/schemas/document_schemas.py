"""
Document Schemas — Pydantic v2 models for API request/response validation.
"""
from __future__ import annotations

from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, Field


class DocumentResponse(BaseModel):
    """Document metadata response model."""
    id: UUID
    user_id: UUID
    filename: str
    original_name: str
    document_type: str
    status: str
    size_bytes: int
    size_mb: float
    chunk_count: int
    error_message: str | None = None
    created_at: datetime
    updated_at: datetime


class DocumentListResponse(BaseModel):
    """Paginated document listing response model."""
    documents: list[DocumentResponse]
    total: int
    skip: int
    limit: int
