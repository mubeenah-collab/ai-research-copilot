"""
Document Router — Presentation Layer.

FastAPI APIRouter for Document Management:
  - POST /documents/upload  (Multipart form upload)
  - GET  /documents         (Paginated user list)
  - DELETE /documents/{id}  (Delete file + chunks + vectors)

Delegates business logic to Application Use-Cases.
Runs async background worker for file ingestion.
"""
from __future__ import annotations

from uuid import UUID

from fastapi import (
    APIRouter,
    BackgroundTasks,
    Depends,
    File,
    HTTPException,
    Query,
    Response,
    UploadFile,
    status,
)
from sqlalchemy.ext.asyncio import AsyncSession

from src.application.dtos.document_dtos import UploadDocumentRequestDTO
from src.application.use_cases.document.list_documents_use_case import (
    DeleteDocumentUseCase,
    ListDocumentsUseCase,
)
from src.application.use_cases.document.upload_document_use_case import (
    UploadDocumentUseCase,
)
from src.domain.entities.user import User
from src.domain.errors.domain_error import DomainError
from src.domain.errors.not_found_error import NotFoundError
from src.domain.errors.unauthorized_error import UnauthorizedError
from src.presentation.api.v1.schemas.document_schemas import (
    DocumentListResponse,
    DocumentResponse,
)
from src.presentation.dependencies.container import (
    get_chunk_repository,
    get_current_user,
    get_db,
    get_document_repository,
    get_rag_chain,
    get_vector_repository,
)
from src.workers.document_worker import process_document_background

router = APIRouter(prefix="/documents", tags=["Documents"])


@router.post(
    "/upload",
    response_model=DocumentResponse,
    status_code=status.HTTP_202_ACCEPTED,
    summary="Upload a text or image document for AI ingestion",
)
async def upload_document(
    background_tasks: BackgroundTasks,
    file: UploadFile = File(...),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
    doc_repo: IDocumentRepository = Depends(get_document_repository),
    rag_chain: RAGChain = Depends(get_rag_chain),
) -> DocumentResponse:
    """Upload a file and launch background RAG/VLM ingestion."""
    use_case = UploadDocumentUseCase(doc_repo)

    file_bytes = await file.read()

    try:
        res = await use_case.execute(
            UploadDocumentRequestDTO(
                user_id=current_user.id,
                original_filename=file.filename or "uploaded_file",
                file_bytes=file_bytes,
                content_type=file.content_type or "application/octet-stream",
            )
        )

        # Launch background processing worker
        background_tasks.add_task(
            process_document_background,
            document_id=res.id,
            document_repository=doc_repo,
            rag_chain=rag_chain,
        )

        return DocumentResponse(
            id=res.id,
            user_id=res.user_id,
            filename=res.filename,
            original_name=res.original_name,
            document_type=res.document_type,
            status=res.status,
            size_bytes=res.size_bytes,
            size_mb=res.size_mb,
            chunk_count=res.chunk_count,
            error_message=res.error_message,
            created_at=res.created_at,
            updated_at=res.updated_at,
        )
    except DomainError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(exc),
        ) from exc


@router.get(
    "",
    response_model=DocumentListResponse,
    summary="Get paginated list of user's uploaded documents",
)
async def list_documents(
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> DocumentListResponse:
    """List documents for authenticated user."""
    doc_repo = get_document_repository(db)
    use_case = ListDocumentsUseCase(doc_repo)

    res = await use_case.execute(user_id=current_user.id, skip=skip, limit=limit)

    doc_models = [
        DocumentResponse(
            id=d.id,
            user_id=d.user_id,
            filename=d.filename,
            original_name=d.original_name,
            document_type=d.document_type,
            status=d.status,
            size_bytes=d.size_bytes,
            size_mb=d.size_mb,
            chunk_count=d.chunk_count,
            error_message=d.error_message,
            created_at=d.created_at,
            updated_at=d.updated_at,
        )
        for d in res.documents
    ]

    return DocumentListResponse(
        documents=doc_models,
        total=res.total,
        skip=res.skip,
        limit=res.limit,
    )


@router.delete(
    "/{document_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    response_class=Response,
    response_model=None,
    summary="Delete a document, file, chunks, and vector embeddings",
)
async def delete_document(
    document_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> None:
    """Delete a document."""
    use_case = DeleteDocumentUseCase(
        document_repository=get_document_repository(db),
        chunk_repository=get_chunk_repository(db),
        vector_repository=get_vector_repository(),
    )

    try:
        await use_case.execute(document_id=document_id, user_id=current_user.id)
    except NotFoundError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(exc),
        ) from exc
    except UnauthorizedError as exc:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=str(exc),
        ) from exc
