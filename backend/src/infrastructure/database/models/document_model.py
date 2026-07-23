"""
DocumentModel — Infrastructure Layer (SQLAlchemy ORM).

Maps the `documents` table to the Document domain entity.

Table: documents
Indexes:
  - documents_pkey         : PRIMARY KEY (id)
  - ix_documents_user_id   : (user_id) — user's document list
  - ix_documents_status    : (status)  — background worker polling
  - ix_documents_user_status: (user_id, status) — filtered listing
"""
from __future__ import annotations

from datetime import datetime
from uuid import UUID, uuid4

from sqlalchemy import BigInteger, DateTime, ForeignKey, Index, Integer, String, Text
from sqlalchemy.dialects.postgresql import UUID as PGUUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from src.infrastructure.database.base import Base


class DocumentModel(Base):
    """SQLAlchemy ORM model for the `documents` table."""

    __tablename__ = "documents"
    __table_args__ = (
        Index("ix_documents_user_status", "user_id", "status"),
    )

    # ── Columns ───────────────────────────────────────────────────────────────
    id: Mapped[UUID] = mapped_column(
        PGUUID(as_uuid=True), primary_key=True, default=uuid4
    )
    user_id: Mapped[UUID] = mapped_column(
        PGUUID(as_uuid=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    filename: Mapped[str] = mapped_column(String(255), nullable=False)
    original_name: Mapped[str] = mapped_column(String(255), nullable=False)
    file_path: Mapped[str] = mapped_column(Text, nullable=False)
    document_type: Mapped[str] = mapped_column(String(20), nullable=False)
    status: Mapped[str] = mapped_column(
        String(20), nullable=False, default="pending", index=True
    )
    size_bytes: Mapped[int] = mapped_column(BigInteger, nullable=False, default=0)
    chunk_count: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    error_message: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)

    # ── Relationships ────────────────────────────────────────────────────────
    user: Mapped["UserModel"] = relationship(  # type: ignore[name-defined]
        "UserModel", back_populates="documents", lazy="noload"
    )
    chunks: Mapped[list["ChunkModel"]] = relationship(  # type: ignore[name-defined]
        "ChunkModel",
        back_populates="document",
        cascade="all, delete-orphan",
        lazy="noload",
    )
