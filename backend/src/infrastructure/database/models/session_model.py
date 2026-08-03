"""
SessionModel — Infrastructure Layer (SQLAlchemy ORM).

Maps the `sessions` table to the Session domain entity.
"""
from __future__ import annotations

from datetime import datetime
from uuid import UUID, uuid4

from sqlalchemy import Boolean, DateTime, ForeignKey, Index, String, Text, UUID as GenericUUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from src.infrastructure.database.base import Base


class SessionModel(Base):
    """SQLAlchemy ORM model for the `sessions` table."""

    __tablename__ = "sessions"
    __table_args__ = (
        Index("ix_sessions_expires_revoked", "expires_at", "is_revoked"),
    )

    id: Mapped[UUID] = mapped_column(
        GenericUUID(as_uuid=True), primary_key=True, default=uuid4
    )
    user_id: Mapped[UUID] = mapped_column(
        GenericUUID(as_uuid=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    refresh_token: Mapped[str] = mapped_column(
        Text, nullable=False, unique=True, index=True
    )
    is_revoked: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    expires_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)

    user: Mapped["UserModel"] = relationship(  # type: ignore[name-defined]
        "UserModel", back_populates="sessions", lazy="noload"
    )
