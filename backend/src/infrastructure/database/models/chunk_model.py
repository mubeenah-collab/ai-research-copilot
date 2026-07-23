"""
ChunkModel — Infrastructure Layer (SQLAlchemy ORM).

Maps the `chunks` table to the Chunk domain entity.

Table: chunks
Indexes:
  - chunks_pkey              : PRIMARY KEY (id)
  - ix_chunks_document_id    : (document_id) — for document-level chunk queries
  - ix_chunks_doc_chunk_index: (document_id, chunk_index) — ordered retrieval
"""
from __future__ import annotations

from datetime import datetime
from uuid import UUID, uuid4

from sqlalchemy import DateTime, ForeignKey, Index, Integer, Text
from sqlalchemy.dialects.postgresql import JSONB, UUID as PGUUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from src.infrastructure.database.base import Base


class ChunkModel(Base):
    """SQLAlchemy ORM model for the `chunks` table."""

    __tablename__ = "chunks"
    __table_args__ = (
        Index("ix_chunks_doc_chunk_index", "document_id", "chunk_index"),
    )

    # ── Columns ───────────────────────────────────────────────────────────────
    id: Mapped[UUID] = mapped_column(
        PGUUID(as_uuid=True), primary_key=True, default=uuid4
    )
    document_id: Mapped[UUID] = mapped_column(
        PGUUID(as_uuid=True),
        ForeignKey("documents.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    content: Mapped[str] = mapped_column(Text, nullable=False)
    chunk_index: Mapped[int] = mapped_column(Integer, nullable=False)
    token_count: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    metadata_: Mapped[dict] = mapped_column(
        "metadata", JSONB, nullable=False, default=dict
    )
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)

    # ── Relationships ────────────────────────────────────────────────────────
    document: Mapped["DocumentModel"] = relationship(  # type: ignore[name-defined]
        "DocumentModel", back_populates="chunks", lazy="noload"
    )
