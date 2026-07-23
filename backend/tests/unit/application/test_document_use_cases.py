"""
Unit tests — Document Use-Cases (Application Layer).

Tests UploadDocumentUseCase, ListDocumentsUseCase, and DeleteDocumentUseCase.
"""
from __future__ import annotations

from unittest.mock import AsyncMock, patch
from uuid import uuid4

import pytest

from src.application.dtos.document_dtos import UploadDocumentRequestDTO
from src.application.use_cases.document.list_documents_use_case import (
    DeleteDocumentUseCase,
    ListDocumentsUseCase,
)
from src.application.use_cases.document.upload_document_use_case import (
    UploadDocumentUseCase,
)
from src.domain.entities.document import Document
from src.domain.errors.not_found_error import NotFoundError
from src.domain.errors.unauthorized_error import UnauthorizedError
from src.domain.errors.validation_error import DomainValidationError
from src.domain.value_objects.document_type import DocumentType


class TestUploadDocumentUseCase:

    @patch("builtins.open", create=True)
    @patch("os.makedirs")
    @pytest.mark.asyncio
    async def test_upload_document_success(self, mock_makedirs, mock_open) -> None:
        mock_repo = AsyncMock()
        mock_repo.create.side_effect = lambda d: d

        use_case = UploadDocumentUseCase(document_repository=mock_repo)

        dto = UploadDocumentRequestDTO(
            user_id=uuid4(),
            original_filename="report.pdf",
            file_bytes=b"%PDF-1.4 sample pdf content",
            content_type="application/pdf",
        )

        res = await use_case.execute(dto)

        assert res.original_name == "report.pdf"
        assert res.document_type == "pdf"
        assert res.status == "pending"
        mock_repo.create.assert_called_once()

    @pytest.mark.asyncio
    async def test_upload_unsupported_file_type_raises_error(self) -> None:
        use_case = UploadDocumentUseCase(document_repository=AsyncMock())

        dto = UploadDocumentRequestDTO(
            user_id=uuid4(),
            original_filename="malicious.exe",
            file_bytes=b"MZ...",
            content_type="application/octet-stream",
        )

        with pytest.raises(DomainValidationError, match="Unsupported file extension"):
            await use_case.execute(dto)


class TestDeleteDocumentUseCase:

    @pytest.mark.asyncio
    async def test_delete_document_success(self) -> None:
        user_id = uuid4()
        doc = Document.create(user_id, "file.pdf", "file.pdf", "/tmp/file.pdf", DocumentType.PDF, 100)

        mock_doc_repo = AsyncMock()
        mock_doc_repo.get_by_id.return_value = doc

        mock_chunk_repo = AsyncMock()
        mock_vector_repo = AsyncMock()

        use_case = DeleteDocumentUseCase(
            document_repository=mock_doc_repo,
            chunk_repository=mock_chunk_repo,
            vector_repository=mock_vector_repo,
        )

        await use_case.execute(document_id=doc.id, user_id=user_id)

        mock_vector_repo.delete_by_document_id.assert_called_once_with(str(doc.id))
        mock_chunk_repo.delete_by_document_id.assert_called_once_with(doc.id)
        mock_doc_repo.delete.assert_called_once_with(doc.id)

    @pytest.mark.asyncio
    async def test_delete_non_existent_document_raises_not_found(self) -> None:
        mock_doc_repo = AsyncMock()
        mock_doc_repo.get_by_id.return_value = None

        use_case = DeleteDocumentUseCase(
            document_repository=mock_doc_repo,
            chunk_repository=AsyncMock(),
            vector_repository=AsyncMock(),
        )

        with pytest.raises(NotFoundError):
            await use_case.execute(document_id=uuid4(), user_id=uuid4())

    @pytest.mark.asyncio
    async def test_delete_document_unauthorized_user_raises_error(self) -> None:
        doc = Document.create(uuid4(), "file.pdf", "file.pdf", "/tmp/file.pdf", DocumentType.PDF, 100)

        mock_doc_repo = AsyncMock()
        mock_doc_repo.get_by_id.return_value = doc

        use_case = DeleteDocumentUseCase(
            document_repository=mock_doc_repo,
            chunk_repository=AsyncMock(),
            vector_repository=AsyncMock(),
        )

        with pytest.raises(UnauthorizedError):
            await use_case.execute(document_id=doc.id, user_id=uuid4())
