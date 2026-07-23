"""
Report Schemas — Pydantic v2 models for API request/response validation.
"""
from __future__ import annotations

from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, Field


class GenerateReportRequest(BaseModel):
    """Report generation request payload."""
    title: str = Field(..., min_length=1, max_length=300, json_schema_extra={"example": "Q3 Comprehensive Research Synthesis"})
    document_ids: list[UUID] = Field(..., min_length=1)


class ReportResponse(BaseModel):
    """Report response schema."""
    id: UUID
    user_id: UUID
    title: str
    content: str
    summary: str | None = None
    document_ids: list[UUID]
    word_count: int
    created_at: datetime
