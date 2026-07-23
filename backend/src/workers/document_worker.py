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
    document_repository: IDocumentRepository,
    rag_chain: RAGChain,
) -> None:
    """Process an uploaded document asynchronously in the background.

    Args:
        document_id:         UUID of the Document entity to process.
        document_repository: IDocumentRepository instance.
        rag_chain:           RAGChain orchestrator instance.
    """
    logger.info("Background worker started for document %s", document_id)

    document = await document_repository.get_by_id(document_id)
    if not document:
        logger.error("Background worker: Document %s not found in DB", document_id)
        return

    try:
        # 1. Transition: PENDING → PROCESSING
        document.mark_processing()
        await document_repository.update(document)

        # 2. Ingest document via RAGChain (extract, split, embed, store)
        chunks = await rag_chain.ingest_document(document)

        # 3. Transition: PROCESSING → COMPLETED
        document.mark_completed(chunk_count=len(chunks))
        await document_repository.update(document)

        logger.info(
            "Background worker completed document %s (%d chunks)",
            document_id,
            len(chunks),
        )
    except Exception as exc:
        logger.exception("Background worker failed for document %s: %s", document_id, str(exc))
        try:
            document.mark_failed(error_message=str(exc))
            await document_repository.update(document)
        except Exception as save_exc:
            logger.error("Failed to mark document %s as FAILED: %s", document_id, str(save_exc))
