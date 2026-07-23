"""
Document Data Transfer Objects — Application Layer.
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from uuid import UUID


@dataclass(frozen=True)
class UploadDocumentRequestDTO:
    """Payload for uploading a document file."""
    user_id: UUID
    original_filename: str
    file_bytes: bytes
    content_type: str


@dataclass(frozen=True)
class DocumentResponseDTO:
    """Output representation of a Document entity."""
    id: UUID
    user_id: UUID
    filename: str
    original_name: str
    document_type: str
    status: str
    size_bytes: int
    size_mb: float
    chunk_count: int
    error_message: str | None
    created_at: datetime
    updated_at: datetime


@dataclass(frozen=True)
class DocumentListResponseDTO:
    """Paginated document list wrapper."""
    documents: list[DocumentResponseDTO]
    total: int
    skip: int
    limit: int
