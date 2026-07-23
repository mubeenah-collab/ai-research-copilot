"""
Message Entity — Domain Layer.

Represents a single turn in a Conversation — authored by either the
user or the AI assistant.

Key design decisions:
  - Source (citation) is a frozen value object so AI responses can
    carry verifiable, immutable references back to source documents.
  - Multimodal messages (text + image) are modelled with an optional
    image_path — the VLM pipeline reads this during processing.
  - Factory classmethods enforce the correct role for each message type.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
from uuid import UUID, uuid4

from src.domain.value_objects.message_role import MessageRole


# ── Source (Citation) ─────────────────────────────────────────────────────────

@dataclass(frozen=True)
class Source:
    """An immutable citation attached to an AI response.

    Provides grounded references so users can verify which source
    documents informed the AI's answer.

    Attributes:
        document_id:     UUID of the source Document as a string.
        document_name:   Human-readable document filename.
        chunk_content:   The exact text excerpt retrieved from ChromaDB.
        relevance_score: Cosine similarity score (0.0–1.0; higher = more relevant).
        chunk_index:     Zero-based position of the chunk within the document.
        page_number:     Optional page number (set for PDF sources).
    """

    document_id: str
    document_name: str
    chunk_content: str
    relevance_score: float
    chunk_index: int = 0
    page_number: int | None = None


# ── Message ───────────────────────────────────────────────────────────────────

@dataclass
class Message:
    """A single conversational turn in a Conversation.

    Attributes:
        id:              Unique message identifier.
        conversation_id: The Conversation this message belongs to.
        role:            Author role (USER, ASSISTANT, SYSTEM).
        content:         Text content of the message.
        image_path:      Path to an uploaded image file (USER messages only).
        sources:         List of citation Source objects (ASSISTANT messages only).
        created_at:      UTC creation timestamp.
    """

    id: UUID
    conversation_id: UUID
    role: MessageRole
    content: str
    image_path: str | None = None
    sources: list[Source] = field(default_factory=list)
    created_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))

    # ── Factories ─────────────────────────────────────────────────────────────

    @classmethod
    def create_user_message(
        cls,
        conversation_id: UUID,
        content: str,
        image_path: str | None = None,
    ) -> "Message":
        """Create a message authored by the end user.

        Args:
            conversation_id: Parent conversation UUID.
            content:         Text message content.
            image_path:      Optional path to an uploaded image.

        Returns:
            New Message with role=USER.
        """
        return cls(
            id=uuid4(),
            conversation_id=conversation_id,
            role=MessageRole.USER,
            content=content,
            image_path=image_path,
        )

    @classmethod
    def create_assistant_message(
        cls,
        conversation_id: UUID,
        content: str,
        sources: list[Source] | None = None,
    ) -> "Message":
        """Create an AI-generated assistant response.

        Args:
            conversation_id: Parent conversation UUID.
            content:         Generated response text.
            sources:         Citation list from RAG/VLM retrieval.

        Returns:
            New Message with role=ASSISTANT.
        """
        return cls(
            id=uuid4(),
            conversation_id=conversation_id,
            role=MessageRole.ASSISTANT,
            content=content,
            sources=sources or [],
        )

    @classmethod
    def create_system_message(
        cls,
        conversation_id: UUID,
        content: str,
    ) -> "Message":
        """Create a hidden system-level instruction message.

        Args:
            conversation_id: Parent conversation UUID.
            content:         System prompt or instruction.

        Returns:
            New Message with role=SYSTEM.
        """
        return cls(
            id=uuid4(),
            conversation_id=conversation_id,
            role=MessageRole.SYSTEM,
            content=content,
        )

    # ── Business Methods ─────────────────────────────────────────────────────

    def add_source(self, source: Source) -> None:
        """Append a citation to the message's source list.

        Args:
            source: Immutable Source citation value object.
        """
        self.sources.append(source)

    # ── Computed Properties ───────────────────────────────────────────────────

    @property
    def has_image(self) -> bool:
        """True when a user-uploaded image is attached to this message."""
        return self.image_path is not None

    @property
    def has_sources(self) -> bool:
        """True when the AI response includes document citations."""
        return len(self.sources) > 0

    @property
    def is_multimodal(self) -> bool:
        """True when this is a user message that contains both text and an image."""
        return self.role.is_human and self.has_image

    @property
    def top_source(self) -> Source | None:
        """The highest-relevance source, or None if no sources exist."""
        if not self.sources:
            return None
        return max(self.sources, key=lambda s: s.relevance_score)
