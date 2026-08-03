"""
RAGChain — Infrastructure Layer.

Complete End-to-End RAG Pipeline:
  1. Ingest Document:
     - DocumentLoader reads raw text pages
     - DocumentTextSplitter produces Chunk entities
     - IEmbeddingService generates embeddings
     - IVectorRepository stores embeddings in ChromaDB
     - IChunkRepository stores chunks in SQL database

  2. Grounded Query Retrieval & Answer Generation:
     - IEmbeddingService embeds query string
     - IVectorRepository searches top-N relevant chunks
     - PromptRegistry formats context passages with source headers
     - ILLMService generates grounded response
     - Maps retrieved chunks to domain Source citations
"""
from __future__ import annotations

from dataclasses import dataclass
from uuid import UUID

from src.config.ai_config import RAGConfig, get_ai_config
from src.domain.entities.chunk import Chunk
from src.domain.entities.document import Document
from src.domain.entities.message import Source
from src.domain.repositories.i_chunk_repository import IChunkRepository
from src.domain.repositories.i_vector_repository import (
    IVectorRepository,
    RetrievedChunk,
)
from src.domain.services.i_embedding_service import IEmbeddingService
from src.domain.services.i_llm_service import ILLMService
from src.domain.services.i_vision_service import IVisionService
from src.infrastructure.ai.prompts.prompt_registry import PromptRegistry
from src.infrastructure.ai.rag.document_loader import DocumentLoader
from src.infrastructure.ai.rag.text_splitter import DocumentTextSplitter
from src.infrastructure.logging.logger import get_logger

logger = get_logger(__name__)


@dataclass(frozen=True)
class RAGResponse:
    """End-to-end RAG query response payload."""
    answer: str
    sources: list[Source]
    retrieved_chunks: list[RetrievedChunk]


class RAGChain:
    """Orchestrator for RAG ingestion and retrieval."""

    def __init__(
        self,
        llm_service: ILLMService,
        embedding_service: IEmbeddingService,
        vector_repository: IVectorRepository,
        chunk_repository: IChunkRepository,
        vision_service: IVisionService | None = None,
        config: RAGConfig | None = None,
    ) -> None:
        self._llm = llm_service
        self._embedding = embedding_service
        self._vector_repo = vector_repository
        self._chunk_repo = chunk_repository
        self._vision = vision_service
        self._config = config or get_ai_config().rag
        self._splitter = DocumentTextSplitter(config=self._config)

    async def ingest_document(self, document: Document) -> list[Chunk]:
        """Ingest a Document: extract text, split into chunks, generate embeddings, and store in vector store + DB.

        Args:
            document: Document domain entity with valid file_path.

        Returns:
            List of created Chunk domain entities.
        """
        logger.info("Starting RAG ingestion for document %s (%s)", document.id, document.original_name)

        # 1. Handle image vs text document loading
        if document.is_image_document:
            if not self._vision:
                raise ValueError("IVisionService is required to ingest image documents.")
            desc_text = await self._vision.describe_for_rag(document.file_path)
            from src.infrastructure.ai.rag.document_loader import LoadedPage
            pages = [LoadedPage(content=desc_text, metadata={"is_image_ocr": True})]
        else:
            import asyncio
            pages = await asyncio.to_thread(DocumentLoader.load, document.file_path, document.document_type)

        # 2. Split pages into Chunk entities
        chunks = self._splitter.split_pages_into_chunks(
            document_id=document.id,
            pages=pages,
            original_filename=document.original_name,
        )
        if not chunks:
            logger.warning("No text chunks generated for document %s", document.id)
            return []

        # 3. Store chunks in SQL Database
        saved_chunks = await self._chunk_repo.create_many(chunks)

        # 4. Generate embeddings
        texts = [c.content for c in saved_chunks]
        embeddings = await self._embedding.embed_documents(texts)

        # 5. Store in ChromaDB vector repository
        ids = [c.chroma_id() for c in saved_chunks]
        metadatas = [c.to_vector_metadata() for c in saved_chunks]

        await self._vector_repo.upsert(
            ids=ids,
            embeddings=embeddings,
            documents=texts,
            metadatas=metadatas,
        )

        logger.info("Successfully ingested %d chunks for document %s", len(saved_chunks), document.id)
        return saved_chunks

    async def query(
        self,
        question: str,
        document_id: UUID | None = None,
        top_k: int | None = None,
    ) -> RAGResponse:
        """Execute grounded semantic query against ChromaDB and LLM.

        Args:
            question:    User question.
            document_id: Optional filter for a specific document.
            top_k:       Number of relevant chunks to retrieve.

        Returns:
            RAGResponse containing grounded answer and Source citations.
        """
        k = top_k or self._config.max_retrieval_docs

        # 1. Embed query
        query_vec = await self._embedding.embed_query(question)

        # 2. Build metadata filter if document_id is provided
        filter_meta = {"document_id": str(document_id)} if document_id else None

        # 3. Similarity search in vector repo
        retrieved = await self._vector_repo.similarity_search(
            query_embedding=query_vec,
            n_results=k,
            filter_metadata=filter_meta,
        )

        # Filter by similarity threshold
        relevant_chunks = [
            rc for rc in retrieved
            if rc.relevance_score >= self._config.similarity_threshold
        ]

        # Fall back to top retrieved if none met strict threshold
        if not relevant_chunks and retrieved:
            relevant_chunks = retrieved[:3]

        if not relevant_chunks:
            return RAGResponse(
                answer="I cannot find sufficient information in the uploaded documents to answer this question.",
                sources=[],
                retrieved_chunks=[],
            )

        # 4. Format context for prompt
        context_dicts = [
            {
                "document_name": rc.document_name,
                "page_number": rc.page_number,
                "content": rc.content,
            }
            for rc in relevant_chunks
        ]
        context_str = PromptRegistry.format_context_passages(context_dicts)

        system_prompt, user_prompt = PromptRegistry.get_rag_prompts(
            context=context_str,
            question=question,
        )

        # 5. Generate grounded response with LLM
        try:
            answer = await self._llm.generate(
                prompt=user_prompt,
                system_prompt=system_prompt,
            )
        except Exception as exc:
            error_type = type(exc).__name__
            # Surface rate-limit and quota errors clearly
            if "429" in str(exc) or "quota" in str(exc).lower() or "rate" in str(exc).lower():
                answer = (
                    "⚠️ **Gemini API rate limit reached.** "
                    "The retrieved context is shown in the citations below, but the AI could not generate "
                    "a response right now. Please wait a moment and try again.\n\n"
                    "_Tip: The free tier allows 20 requests/day. Consider upgrading your Google AI plan._"
                )
            else:
                answer = (
                    f"⚠️ **AI service error** (`{error_type}`): The language model could not generate a response. "
                    "The retrieved context is available in the source citations below."
                )
            logger.error("LLM generation failed during RAG query: %s", str(exc))

        # 5b. Post-process: ensure source attribution is always visible.
        # If Gemini did not include any [Source N] tags, append a source
        # attribution footer so the user always knows which documents were used.
        answer = self._inject_source_footer(answer, relevant_chunks)

        # 6. Map retrieved chunks to Source citations
        sources = [
            Source(
                document_id=rc.document_id,
                document_name=rc.document_name,
                chunk_content=rc.content[:200] + "..." if len(rc.content) > 200 else rc.content,
                relevance_score=rc.relevance_score,
                chunk_index=rc.chunk_index,
                page_number=rc.page_number,
            )
            for rc in relevant_chunks
        ]

        return RAGResponse(
            answer=answer,
            sources=sources,
            retrieved_chunks=relevant_chunks,
        )

    # ── Private helpers ───────────────────────────────────────────────────────

    @staticmethod
    def _inject_source_footer(answer: str, chunks: list) -> str:
        """Ensure the answer always attributes its sources.

        If the LLM already included [Source N] inline tags, trust it and
        return the answer unchanged.  Otherwise, append a compact source
        attribution block that maps each unique document + page to the
        corresponding [Source N] number the frontend will render as a badge.
        """
        import re

        # Check if the model already added citation tags
        if re.search(r"\[Source\s+\d+\]", answer, re.IGNORECASE):
            return answer  # Model cited correctly — nothing to do

        # Build a deduplicated list of sources: (Source N, doc name, page)
        seen: set[tuple[str, str | None]] = set()
        attribution_lines: list[str] = []
        for i, rc in enumerate(chunks, 1):
            key = (rc.document_name, str(rc.page_number) if rc.page_number else None)
            if key not in seen:
                seen.add(key)
                page_str = f", p. {rc.page_number}" if rc.page_number else ""
                attribution_lines.append(f"[Source {i}] {rc.document_name}{page_str}")

        if not attribution_lines:
            return answer

        footer = "\n\n---\n**Sources used in this answer:**\n" + "\n".join(
            f"- {line}" for line in attribution_lines
        )
        return answer.rstrip() + footer
