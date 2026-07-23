"""
DocumentTextSplitter — Infrastructure Layer.

Splits extracted document pages into Chunk domain entities using
LangChain's RecursiveCharacterTextSplitter.
"""
from __future__ import annotations

from uuid import UUID

from langchain_text_splitters import RecursiveCharacterTextSplitter

from src.config.ai_config import AIConfig, RAGConfig, get_ai_config
from src.domain.entities.chunk import Chunk
from src.infrastructure.ai.rag.document_loader import LoadedPage
from src.infrastructure.logging.logger import get_logger

logger = get_logger(__name__)


class DocumentTextSplitter:
    """Text splitter for generating Chunk entities from LoadedPage items."""

    def __init__(self, config: RAGConfig | None = None) -> None:
        if config is None:
            full_config: AIConfig = get_ai_config()
            config = full_config.rag
        self._config = config

        self._splitter = RecursiveCharacterTextSplitter(
            chunk_size=self._config.chunk_size,
            chunk_overlap=self._config.chunk_overlap,
            length_function=len,
            separators=["\n\n", "\n", ". ", " ", ""],
        )

    def split_pages_into_chunks(
        self,
        document_id: UUID,
        pages: list[LoadedPage],
        original_filename: str = "",
    ) -> list[Chunk]:
        """Split pages into domain Chunk entities.

        Args:
            document_id:       Parent Document UUID.
            pages:             List of LoadedPage objects from DocumentLoader.
            original_filename: Source document filename for metadata.

        Returns:
            List of Chunk entities ready for DB and ChromaDB insertion.
        """
        chunks: list[Chunk] = []
        chunk_index = 0

        for page in pages:
            if not page.content or not page.content.strip():
                continue

            raw_chunks = self._splitter.split_text(page.content)
            for raw_text in raw_chunks:
                text_clean = raw_text.strip()
                if not text_clean:
                    continue

                metadata = {
                    "document_name": original_filename,
                    **page.metadata,
                }
                if page.page_number is not None:
                    metadata["page_number"] = page.page_number

                # Estimate token count (~4 chars per token)
                approx_tokens = len(text_clean) // 4

                chunk = Chunk.create(
                    document_id=document_id,
                    content=text_clean,
                    chunk_index=chunk_index,
                    token_count=approx_tokens,
                    metadata=metadata,
                )
                chunks.append(chunk)
                chunk_index += 1

        logger.debug(
            "Split document %s into %d chunks (chunk_size=%d, overlap=%d)",
            str(document_id),
            len(chunks),
            self._config.chunk_size,
            self._config.chunk_overlap,
        )
        return chunks
