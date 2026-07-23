"""
ListDocumentsUseCase & DeleteDocumentUseCase — Application Layer.
"""
from __future__ import annotations

import os
from uuid import UUID

from src.application.dtos.document_dtos import (
    DocumentListResponseDTO,
    DocumentResponseDTO,
)
from src.domain.errors.not_found_error import NotFoundError
from src.domain.errors.unauthorized_error import UnauthorizedError
from src.domain.repositories.i_chunk_repository import IChunkRepository
from src.domain.repositories.i_document_repository import IDocumentRepository
from src.domain.repositories.i_vector_repository import IVectorRepository


class ListDocumentsUseCase:
    """Use-case for listing user documents with pagination."""

    def __init__(self, document_repository: IDocumentRepository) -> None:
        self._doc_repo = document_repository

    async def execute(
        self,
        user_id: UUID,
        skip: int = 0,
        limit: int = 50,
    ) -> DocumentListResponseDTO:
        """Execute paginated user document search."""
        docs = await self._doc_repo.get_by_user_id(user_id, skip=skip, limit=limit)
        total = await self._doc_repo.count_by_user_id(user_id)

        dtos = [
            DocumentResponseDTO(
                id=d.id,
                user_id=d.user_id,
                filename=d.filename,
                original_name=d.original_name,
                document_type=d.document_type.value,
                status=d.status.value,
                size_bytes=d.size_bytes,
                size_mb=d.size_mb,
                chunk_count=d.chunk_count,
                error_message=d.error_message,
                created_at=d.created_at,
                updated_at=d.updated_at,
            )
            for d in docs
        ]

        return DocumentListResponseDTO(
            documents=dtos,
            total=total,
            skip=skip,
            limit=limit,
        )


class DeleteDocumentUseCase:
    """Use-case for deleting a document, its disk file, SQL chunks, and ChromaDB vector embeddings."""

    def __init__(
        self,
        document_repository: IDocumentRepository,
        chunk_repository: IChunkRepository,
        vector_repository: IVectorRepository,
    ) -> None:
        self._doc_repo = document_repository
        self._chunk_repo = chunk_repository
        self._vector_repo = vector_repository

    async def execute(self, document_id: UUID, user_id: UUID) -> None:
        """Execute document deletion.

        Raises:
            NotFoundError: If document does not exist.
            UnauthorizedError: If user does not own the document.
        """
        doc = await self._doc_repo.get_by_id(document_id)
        if not doc:
            raise NotFoundError("Document", document_id)

        if doc.user_id != user_id:
            raise UnauthorizedError("You do not have permission to delete this document.")

        # 1. Delete vectors from ChromaDB
        await self._vector_repo.delete_by_document_id(str(document_id))

        # 2. Delete chunks from SQL DB
        await self._chunk_repo.delete_by_document_id(document_id)

        # 3. Delete file from local filesystem
        if os.path.exists(doc.file_path):
            try:
                os.remove(doc.file_path)
            except OSError:
                pass

        # 4. Delete document record from SQL DB
        await self._doc_repo.delete(document_id)
