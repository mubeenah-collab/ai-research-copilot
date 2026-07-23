"""
Chat Router — Presentation Layer.

FastAPI APIRouter for Conversational Multimodal AI:
  - POST /chat        (Full conversational turn with RAG/VLM/Hybrid)
  - POST /chat/stream (SSE Streaming conversational response)
"""
from __future__ import annotations

import json
from typing import AsyncGenerator

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.responses import StreamingResponse
from sqlalchemy.ext.asyncio import AsyncSession

from src.application.dtos.ai_dtos import ChatRequestDTO
from src.application.use_cases.ai.chat_use_case import ChatUseCase
from src.domain.entities.user import User
from src.domain.errors.domain_error import DomainError
from src.domain.errors.not_found_error import NotFoundError
from src.presentation.api.v1.schemas.chat_schemas import (
    ChatMessageSchema,
    ChatRequest,
    ChatResponse,
    SourceSchema,
)
from src.presentation.dependencies.container import (
    get_conversation_repository,
    get_current_user,
    get_db,
    get_llm_service,
    get_message_repository,
    get_multimodal_orchestrator,
)

router = APIRouter(prefix="/chat", tags=["Chat"])


@router.post(
    "",
    response_model=ChatResponse,
    summary="Send a multimodal question (Text RAG, Image VLM, or Hybrid fusion)",
)
async def chat(
    req: ChatRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
    orchestrator: MultimodalOrchestrator = Depends(get_multimodal_orchestrator),
) -> ChatResponse:
    """Execute a conversational AI turn."""
    use_case = ChatUseCase(
        conversation_repository=get_conversation_repository(db),
        message_repository=get_message_repository(db),
        orchestrator=orchestrator,
    )

    try:
        res = await use_case.execute(
            ChatRequestDTO(
                user_id=current_user.id,
                question=req.question,
                conversation_id=req.conversation_id,
                document_id=req.document_id,
                image_path=req.image_path,
            )
        )

        user_msg = ChatMessageSchema(
            id=res.user_message.id,
            role=res.user_message.role,
            content=res.user_message.content,
            image_path=res.user_message.image_path,
            sources=[],
            created_at=res.user_message.created_at,
        )

        sources = [
            SourceSchema(
                document_id=s["document_id"],
                document_name=s["document_name"],
                chunk_content=s["chunk_content"],
                relevance_score=s["relevance_score"],
                chunk_index=s.get("chunk_index", 0),
                page_number=s.get("page_number"),
            )
            for s in res.assistant_message.sources
        ]

        assistant_msg = ChatMessageSchema(
            id=res.assistant_message.id,
            role=res.assistant_message.role,
            content=res.assistant_message.content,
            image_path=res.assistant_message.image_path,
            sources=sources,
            created_at=res.assistant_message.created_at,
        )

        return ChatResponse(
            conversation_id=res.conversation_id,
            user_message=user_msg,
            assistant_message=assistant_msg,
        )
    except NotFoundError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(exc),
        ) from exc
    except DomainError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(exc),
        ) from exc


@router.post(
    "/stream",
    summary="Stream AI response tokens in real-time via Server-Sent Events (SSE)",
)
async def chat_stream(
    req: ChatRequest,
    current_user: User = Depends(get_current_user),
) -> StreamingResponse:
    """Stream AI chat response via Server-Sent Events (SSE)."""
    llm_service = get_llm_service()

    async def event_generator() -> AsyncGenerator[str, None]:
        try:
            async for token in llm_service.generate_stream(prompt=req.question):
                data = json.dumps({"token": token})
                yield f"data: {data}\n\n"
            yield "data: [DONE]\n\n"
        except Exception as exc:
            err_data = json.dumps({"error": str(exc)})
            yield f"data: {err_data}\n\n"

    return StreamingResponse(
        event_generator(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no",
        },
    )
