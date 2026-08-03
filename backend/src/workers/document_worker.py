"""
Document Processing Worker — Workers Layer.

Asynchronous background worker for processing uploaded documents:
  1. Fetch Document from IDocumentRepository.
  2. Transition status: PENDING → PROCESSING.
  3. Run RAGChain.ingest_document() (extracts text/OCR, splits, embeds, stores in ChromaDB & SQL).
  4. Transition status: PROCESSING → COMPLETED (with chunk_count) or FAILED (with error_message).

Can be executed directly via FastAPI BackgroundTasks or run as a standalone async worker function.
"""
from __future__ import annotations

from uuid import UUID

from src.domain.repositories.i_document_repository import IDocumentRepository
from src.infrastructure.ai.rag.rag_chain import RAGChain
from src.infrastructure.logging.logger import get_logger

logger = get_logger(__name__)


async def process_document_background(
    document_id: UUID,
    document_repository: IDocumentRepository | None = None,
    rag_chain: RAGChain | None = None,
) -> None:
    """Process an uploaded document asynchronously in the background with isolated DB session.

    Args:
        document_id:         UUID of the Document entity to process.
        document_repository: Optional IDocumentRepository instance.
        rag_chain:           Optional RAGChain orchestrator instance.
    """
    logger.info("Background worker started for document %s", document_id)

    # If an explicit repository is provided (e.g. in tests), use it directly
    if document_repository is not None:
        document = await document_repository.get_by_id(document_id)
        if not document:
            logger.error("Background worker: Document %s not found in repo", document_id)
            return

        if rag_chain is None:
            from src.presentation.dependencies.container import create_rag_chain
            rag_chain = create_rag_chain()

        try:
            document.mark_processing()
            await document_repository.update(document)

            chunks = await rag_chain.ingest_document(document)

            document.mark_completed(chunk_count=len(chunks))
            await document_repository.update(document)
            logger.info("Background worker completed document %s (%d chunks)", document_id, len(chunks))
        except Exception as exc:
            logger.exception("Background worker failed for document %s: %s", document_id, str(exc))
            document.mark_failed(error_message=str(exc)[:500])
            await document_repository.update(document)
        return

    # Production path: open fresh DB session for background task
    from src.config.database_config import get_session_factory
    from src.infrastructure.database.repositories.sqlalchemy_document_repository import (
        SQLAlchemyDocumentRepository,
    )
    from src.presentation.dependencies.container import create_rag_chain

    session_factory = get_session_factory()
    async with session_factory() as session:
        doc_repo = SQLAlchemyDocumentRepository(session)
        if rag_chain is None:
            rag_chain = create_rag_chain(db=session)

        document = await doc_repo.get_by_id(document_id)
        if not document:
            logger.error("Background worker: Document %s not found in DB", document_id)
            return

        try:
            document.mark_processing()
            await doc_repo.update(document)

            chunks = await rag_chain.ingest_document(document)

            document.mark_completed(chunk_count=len(chunks))
            await doc_repo.update(document)

            logger.info("Background worker completed document %s (%d chunks)", document_id, len(chunks))
        except Exception as exc:
            logger.exception("Background worker failed for document %s: %s", document_id, str(exc))
            try:
                async with session_factory() as fail_session:
                    fail_repo = SQLAlchemyDocumentRepository(fail_session)
                    failed_doc = await fail_repo.get_by_id(document_id)
                    if failed_doc:
                        failed_doc.mark_failed(error_message=str(exc)[:500])
                        await fail_repo.update(failed_doc)
            except Exception as save_exc:
                logger.error("Failed to mark document %s as FAILED: %s", document_id, str(save_exc))
