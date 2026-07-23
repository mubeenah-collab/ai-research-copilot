"""
ChatUseCase — Application Layer.

Orchestrates conversational chat:
  1. Retrieve or create Conversation aggregate root.
  2. Create and persist user Message domain record.
  3. Execute MultimodalOrchestrator (handles Text RAG, Image VLM, or Hybrid fusion).
  4. Create and persist assistant Message domain record with Source citations.
  5. Touch Conversation updated_at timestamp.
  6. Return ChatResponseDTO.
"""
from __future__ import annotations

from uuid import UUID

from src.application.dtos.ai_dtos import (
    ChatMessageDTO,
    ChatRequestDTO,
    ChatResponseDTO,
)
from src.domain.entities.conversation import Conversation
from src.domain.entities.message import Message
from src.domain.errors.not_found_error import NotFoundError
from src.domain.errors.unauthorized_error import UnauthorizedError
from src.domain.repositories.i_conversation_repository import IConversationRepository
from src.domain.repositories.i_message_repository import IMessageRepository
from src.infrastructure.ai.orchestration.multimodal_orchestrator import (
    MultimodalOrchestrator,
)


class ChatUseCase:
    """Use-case for interactive multimodal chat turns."""

    def __init__(
        self,
        conversation_repository: IConversationRepository,
        message_repository: IMessageRepository,
        orchestrator: MultimodalOrchestrator,
    ) -> None:
        self._conv_repo = conversation_repository
        self._msg_repo = message_repository
        self._orchestrator = orchestrator

    async def execute(self, dto: ChatRequestDTO) -> ChatResponseDTO:
        """Execute a conversational chat turn.

        Args:
            dto: ChatRequestDTO payload.

        Returns:
            ChatResponseDTO with user and assistant turns.
        """
        # 1. Retrieve or create Conversation
        if dto.conversation_id:
            conv = await self._conv_repo.get_by_id(dto.conversation_id)
            if not conv:
                raise NotFoundError("Conversation", dto.conversation_id)
            if conv.user_id != dto.user_id:
                raise UnauthorizedError("You do not have access to this conversation.")
        else:
            # Auto-title conversation using first 50 chars of question
            title = dto.question[:50] + ("..." if len(dto.question) > 50 else "")
            conv = Conversation.create(user_id=dto.user_id, title=title)
            conv = await self._conv_repo.create(conv)

        # 2. Create and persist USER Message
        user_msg = Message.create_user_message(
            conversation_id=conv.id,
            content=dto.question,
            image_path=dto.image_path,
        )
        saved_user_msg = await self._msg_repo.create(user_msg)

        # 3. Execute Multimodal AI Orchestrator
        ai_res = await self._orchestrator.execute_query(
            question=dto.question,
            image_path=dto.image_path,
            document_id=dto.document_id,
        )

        # 4. Create and persist ASSISTANT Message
        assistant_msg = Message.create_assistant_message(
            conversation_id=conv.id,
            content=ai_res.answer,
            sources=ai_res.sources,
        )
        saved_assistant_msg = await self._msg_repo.create(assistant_msg)

        # 5. Touch Conversation activity timestamp
        conv.touch()
        await self._conv_repo.update(conv)

        # 6. Return DTO response
        return ChatResponseDTO(
            conversation_id=conv.id,
            user_message=self._to_msg_dto(saved_user_msg),
            assistant_message=self._to_msg_dto(saved_assistant_msg),
        )

    @staticmethod
    def _to_msg_dto(msg: Message) -> ChatMessageDTO:
        sources_list = [
            {
                "document_id": str(s.document_id),
                "document_name": s.document_name,
                "chunk_content": s.chunk_content,
                "relevance_score": s.relevance_score,
                "chunk_index": s.chunk_index,
                "page_number": s.page_number,
            }
            for s in msg.sources
        ]
        return ChatMessageDTO(
            id=msg.id,
            role=msg.role.value,
            content=msg.content,
            image_path=msg.image_path,
            sources=sources_list,
            created_at=msg.created_at,
        )
