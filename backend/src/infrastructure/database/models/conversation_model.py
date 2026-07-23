"""
ConversationModel — Infrastructure Layer (SQLAlchemy ORM).

Maps the `conversations` table to the Conversation domain entity.

Table: conversations
Indexes:
  - conversations_pkey              : PRIMARY KEY (id)
  - ix_conversations_user_updated   : (user_id, updated_at DESC) — for user conversation list
"""
from __future__ import annotations

from datetime import datetime
from uuid import UUID, uuid4

from sqlalchemy import DateTime, ForeignKey, Index, String
from sqlalchemy.dialects.postgresql import UUID as PGUUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from src.infrastructure.database.base import Base


class ConversationModel(Base):
    """SQLAlchemy ORM model for the `conversations` table."""

    __tablename__ = "conversations"
    __table_args__ = (
        Index("ix_conversations_user_updated", "user_id", "updated_at"),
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
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)

    # ── Relationships ────────────────────────────────────────────────────────
    user: Mapped["UserModel"] = relationship(  # type: ignore[name-defined]
        "UserModel", back_populates="conversations", lazy="noload"
    )
    messages: Mapped[list["MessageModel"]] = relationship(  # type: ignore[name-defined]
        "MessageModel",
        back_populates="conversation",
        cascade="all, delete-orphan",
        lazy="noload",
    )
