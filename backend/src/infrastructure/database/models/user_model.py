"""
UserModel — Infrastructure Layer (SQLAlchemy ORM).

Maps the `users` table to the User domain entity.

Table: users
Indexes:
  - users_pkey        : PRIMARY KEY (id)
  - uq_users_email    : UNIQUE (email)
  - ix_users_is_active: (is_active) — for filtering active/inactive users
"""
from __future__ import annotations

from datetime import datetime, timezone
from uuid import UUID, uuid4

from sqlalchemy import Boolean, DateTime, Index, String
from sqlalchemy.dialects.postgresql import UUID as PGUUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from src.infrastructure.database.base import Base


class UserModel(Base):
    """SQLAlchemy ORM model for the `users` table."""

    __tablename__ = "users"
    __table_args__ = (
        Index("ix_users_is_active", "is_active"),
    )

    # ── Columns ───────────────────────────────────────────────────────────────
    id: Mapped[UUID] = mapped_column(
        PGUUID(as_uuid=True),
        primary_key=True,
        default=uuid4,
    )
    email: Mapped[str] = mapped_column(
        String(255),
        unique=True,
        nullable=False,
        index=True,
    )
    hashed_password: Mapped[str] = mapped_column(String(255), nullable=False)
    full_name: Mapped[str] = mapped_column(String(100), nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False
    )

    # ── Relationships (lazy="noload" → prevents accidental N+1 in async) ─────
    documents: Mapped[list["DocumentModel"]] = relationship(  # type: ignore[name-defined]
        "DocumentModel",
        back_populates="user",
        cascade="all, delete-orphan",
        lazy="noload",
    )
    conversations: Mapped[list["ConversationModel"]] = relationship(  # type: ignore[name-defined]
        "ConversationModel",
        back_populates="user",
        cascade="all, delete-orphan",
        lazy="noload",
    )
    reports: Mapped[list["ReportModel"]] = relationship(  # type: ignore[name-defined]
        "ReportModel",
        back_populates="user",
        cascade="all, delete-orphan",
        lazy="noload",
    )
    sessions: Mapped[list["SessionModel"]] = relationship(  # type: ignore[name-defined]
        "SessionModel",
        back_populates="user",
        cascade="all, delete-orphan",
        lazy="noload",
    )
