"""
SQLAlchemy Declarative Base.

All ORM model classes must inherit from Base to be:
  - Discovered by Alembic for autogenerate migrations
  - Registered in the SQLAlchemy metadata for schema creation

Usage:
    from src.infrastructure.database.base import Base

    class UserModel(Base):
        __tablename__ = "users"
        ...
"""
from __future__ import annotations

from sqlalchemy.orm import DeclarativeBase


class Base(DeclarativeBase):
    """Shared declarative base for all SQLAlchemy ORM models.

    Provides:
    - Unified metadata (Base.metadata) used by Alembic
    - Common __repr__ for all models
    """

    def __repr__(self) -> str:
        """Generate a readable representation of any model instance."""
        cls_name = self.__class__.__name__
        columns = self.__table__.columns.keys()
        attrs = ", ".join(f"{col}={getattr(self, col)!r}" for col in columns[:3])
        return f"{cls_name}({attrs})"
