"""
UploadDocumentUseCase — Application Layer.

Orchestrates document upload:
  1. Validate file size and extension (DocumentType).
  2. Save uploaded bytes to local storage folder.
  3. Create Document domain entity in PENDING state.
  4. Persist Document in IDocumentRepository.
  5. Launch process_document_background task for ingestion.
  6. Return DocumentResponseDTO.
"""
from __future__ import annotations

import os
from uuid import uuid4

from src.application.dtos.document_dtos import (
    DocumentResponseDTO,
    UploadDocumentRequestDTO,
)
from src.config.settings import get_settings
from src.domain.entities.document import Document
from src.domain.errors.validation_error import DomainValidationError
from src.domain.repositories.i_document_repository import IDocumentRepository
from src.domain.value_objects.document_type import DocumentType


class UploadDocumentUseCase:
    """Use-case for uploading and queuing document processing."""

    def __init__(self, document_repository: IDocumentRepository) -> None:
        self._doc_repo = document_repository
        self._settings = get_settings()

    async def execute(self, dto: UploadDocumentRequestDTO) -> DocumentResponseDTO:
        """Execute document upload and queuing.

        Args:
            dto: UploadDocumentRequestDTO payload.

        Returns:
            DocumentResponseDTO.

        Raises:
            DomainValidationError: If file size exceeds MAX_UPLOAD_SIZE_BYTES or type is unsupported.
        """
        # 1. Validate file size
        size_bytes = len(dto.file_bytes)
        if size_bytes > self._settings.max_upload_bytes:
            raise DomainValidationError(
                f"File size ({size_bytes / (1024*1024):.1f} MB) exceeds maximum allowed size "
                f"({self._settings.MAX_UPLOAD_SIZE_MB} MB)."
            )

        # 2. Determine extension and DocumentType
        ext = os.path.splitext(dto.original_filename)[1].lower()
        doc_type = DocumentType.from_extension(ext)
        if not doc_type.is_supported:
            raise DomainValidationError(f"Unsupported file extension '{ext}'.")

        # 3. Store file on disk
        stored_filename = f"{uuid4().hex}{ext}"
        upload_dir = str(self._settings.upload_raw_dir)
        os.makedirs(upload_dir, exist_ok=True)
        file_path = os.path.join(upload_dir, stored_filename)

        with open(file_path, "wb") as f:
            f.write(dto.file_bytes)

        # 4. Create Document domain entity
        doc = Document.create(
            user_id=dto.user_id,
            filename=stored_filename,
            original_name=dto.original_filename,
            file_path=file_path,
            document_type=doc_type,
            size_bytes=size_bytes,
        )

        saved_doc = await self._doc_repo.create(doc)
        return self._to_dto(saved_doc)

    @staticmethod
    def _to_dto(doc: Document) -> DocumentResponseDTO:
        return DocumentResponseDTO(
            id=doc.id,
            user_id=doc.user_id,
            filename=doc.filename,
            original_name=doc.original_name,
            document_type=doc.document_type.value,
            status=doc.status.value,
            size_bytes=doc.size_bytes,
            size_mb=doc.size_mb,
            chunk_count=doc.chunk_count,
            error_message=doc.error_message,
            created_at=doc.created_at,
            updated_at=doc.updated_at,
        )
