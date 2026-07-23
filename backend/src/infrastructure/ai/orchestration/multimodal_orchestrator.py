"""
MultimodalOrchestrator — Infrastructure Layer.

Unified Multimodal AI Router & Context Fusion Service:
  - Fuses text document RAG findings (RAGChain) and visual understanding (IVisionService).
  - Handles three execution modes:
      1. Pure Text RAG  — question targets indexed text documents.
      2. Pure Image Query — question targets a user-uploaded image file.
      3. Hybrid Query     — question combines indexed text documents + uploaded image.

Guarantees grounded responses with Source citations across all modalities.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Optional
from uuid import UUID

import os
from src.config.settings import get_settings
from src.domain.entities.message import Source
from src.domain.services.i_llm_service import ILLMService
from src.domain.services.i_vision_service import IVisionService
from src.infrastructure.ai.prompts.prompt_registry import (
    RAG_SYSTEM_PROMPT,
    PromptRegistry,
)
from src.infrastructure.ai.rag.rag_chain import RAGChain
from src.infrastructure.logging.logger import get_logger

logger = get_logger(__name__)


def _resolve_image_path(image_path: str | None) -> str | None:
    if not image_path:
        return None
    if os.path.exists(image_path):
        return image_path
    settings = get_settings()
    candidate = os.path.join(str(settings.upload_raw_dir), os.path.basename(image_path))
    if os.path.exists(candidate):
        return candidate
    return image_path


@dataclass(frozen=True)
class MultimodalResponse:
    """Output payload from multimodal context fusion."""
    answer: str
    sources: list[Source]
    image_analysis: Optional[str] = None
    mode: str = "text"  # text | image | hybrid


class MultimodalOrchestrator:
    """Orchestrator for fusing text RAG retrieval and visual VLM analysis."""

    def __init__(
        self,
        rag_chain: RAGChain,
        vision_service: IVisionService,
        llm_service: ILLMService,
    ) -> None:
        self._rag = rag_chain
        self._vision = vision_service
        self._llm = llm_service

    async def execute_query(
        self,
        question: str,
        image_path: Optional[str] = None,
        document_id: Optional[UUID] = None,
    ) -> MultimodalResponse:
        """Execute multimodal query based on input assets.

        Args:
            question:    User query text.
            image_path:  Optional path to an uploaded image.
            document_id: Optional document ID filter for RAG search.

        Returns:
            MultimodalResponse with answer, citations, and image analysis notes.
        """
        has_image = bool(image_path)
        resolved_image_path = _resolve_image_path(image_path) if has_image else None
        exists_check = os.path.exists(resolved_image_path) if resolved_image_path else False
        try:
            file_size = os.path.getsize(resolved_image_path) if (exists_check and resolved_image_path) else 0
        except Exception:
            file_size = 0

        if has_image:
            logger.info(
                "MultimodalOrchestrator path resolution | received_path='%s' | resolved_path='%s' | exists=%s | file_size_bytes=%d",
                image_path,
                resolved_image_path,
                exists_check,
                file_size,
            )

        # ── Mode 1: Pure Image Query (no document_id specified and image provided) ──
        if has_image and not document_id:
            logger.info("Executing Pure Image VLM analysis mode | image_path='%s'", resolved_image_path)
            image_text = await self._vision.analyze_image(resolved_image_path or image_path, question)
            return MultimodalResponse(
                answer=image_text,
                sources=[],
                image_analysis=image_text,
                mode="image",
            )

        # ── Mode 2 & 3: RAG Text Search (with optional Image Fusion) ─────────────
        rag_res = await self._rag.query(question, document_id=document_id)

        if not has_image:
            logger.info("Executing Pure Text RAG mode")
            return MultimodalResponse(
                answer=rag_res.answer,
                sources=rag_res.sources,
                mode="text",
            )

        # ── Mode 3: Hybrid Fusion (Text RAG + Image VLM) ──────────────────────────
        logger.info("Executing Hybrid Fusion mode (Text RAG + Image VLM) | image_path='%s'", resolved_image_path)

        image_analysis = await self._vision.analyze_image(
            resolved_image_path or image_path,
            f"Analyze this image in the context of the user question: {question}",
        )

        # Fuse RAG text answer and Image analysis using LLM
        fusion_prompt = (
            f"User Question: {question}\n\n"
            f"Text Document Findings:\n{rag_res.answer}\n\n"
            f"Attached Image Analysis:\n{image_analysis}\n\n"
            "Provide a single, comprehensive, grounded answer that merges both the document findings and the image insights."
        )

        fused_answer = await self._llm.generate(
            prompt=fusion_prompt,
            system_prompt=RAG_SYSTEM_PROMPT,
        )

        return MultimodalResponse(
            answer=fused_answer,
            sources=rag_res.sources,
            image_analysis=image_analysis,
            mode="hybrid",
        )
