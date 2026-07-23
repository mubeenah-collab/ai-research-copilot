"""
Chunk Entity — Domain Layer.

Represents a single text segment produced by splitting a Document
during the RAG ingestion pipeline.

Chunks are the unit of storage in ChromaDB — each chunk gets
independently embedded and retrieved during semantic search.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
from uuid import UUID, uuid4


@dataclass
class Chunk:
    """A text segment of a Document, ready for embedding and retrieval.

    Attributes:
        id:          Unique chunk identifier (also used as ChromaDB document ID).
        document_id: Parent Document this chunk belongs to.
        content:     The actual text content of the chunk.
        chunk_index: Zero-based position of this chunk within the document.
        token_count: Approximate token count (set by the embedding pipeline).
        metadata:    Arbitrary key/value pairs (e.g. page_number, section).
        created_at:  UTC creation timestamp.
    """

    id: UUID
    document_id: UUID
    content: str
    chunk_index: int
    token_count: int = 0
    metadata: dict = field(default_factory=dict)
    created_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))

    # ── Factory ──────────────────────────────────────────────────────────────

    @classmethod
    def create(
        cls,
        document_id: UUID,
        content: str,
        chunk_index: int,
        token_count: int = 0,
        metadata: dict | None = None,
    ) -> "Chunk":
        """Create a new Chunk with a generated UUID.

        Args:
            document_id: UUID of the parent Document.
            content:     Text content of the chunk.
            chunk_index: Position within the document (0-based).
            token_count: Approximate token count.
            metadata:    Optional metadata dict (e.g. {"page": 3}).

        Returns:
            New Chunk entity.
        """
        return cls(
            id=uuid4(),
            document_id=document_id,
            content=content,
            chunk_index=chunk_index,
            token_count=token_count,
            metadata=metadata or {},
        )

    # ── Computed Properties ───────────────────────────────────────────────────

    @property
    def is_empty(self) -> bool:
        """True if the chunk contains no meaningful content."""
        return not self.content or not self.content.strip()

    @property
    def char_count(self) -> int:
        """Number of characters in the chunk content."""
        return len(self.content)

    # ── ChromaDB helpers ─────────────────────────────────────────────────────

    def to_vector_metadata(self) -> dict:
        """Build the metadata dict stored alongside this chunk in ChromaDB.

        Returns:
            Dict with standard chunk fields merged with user-provided metadata.
        """
        return {
            "chunk_id": str(self.id),
            "document_id": str(self.document_id),
            "chunk_index": self.chunk_index,
            "token_count": self.token_count,
            **self.metadata,
        }

    def chroma_id(self) -> str:
        """Return the string ID used as ChromaDB's document identifier."""
        return str(self.id)
