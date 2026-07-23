"""
SQLAlchemyUserRepository — Infrastructure Layer.

Concrete implementation of IUserRepository using SQLAlchemy AsyncSession.
Converts between domain User entities and ORM UserModel records.
"""
from __future__ import annotations

from uuid import UUID

from sqlalchemy import delete, func, select
from sqlalchemy.ext.asyncio import AsyncSession

from src.domain.entities.user import User
from src.domain.repositories.i_user_repository import IUserRepository
from src.domain.value_objects.email import Email
from src.infrastructure.database.models.user_model import UserModel


class SQLAlchemyUserRepository(IUserRepository):
    """SQLAlchemy implementation of IUserRepository."""

    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    # ── Mapping ───────────────────────────────────────────────────────────────

    @staticmethod
    def _to_entity(model: UserModel) -> User:
        """Map ORM UserModel to domain User entity."""
        return User(
            id=model.id,
            email=Email(model.email),
            hashed_password=model.hashed_password,
            full_name=model.full_name,
            is_active=model.is_active,
            created_at=model.created_at,
            updated_at=model.updated_at,
        )

    @staticmethod
    def _to_model(user: User) -> UserModel:
        """Map domain User entity to ORM UserModel."""
        return UserModel(
            id=user.id,
            email=user.email_str,
            hashed_password=user.hashed_password,
            full_name=user.full_name,
            is_active=user.is_active,
            created_at=user.created_at,
            updated_at=user.updated_at,
        )

    # ── Repository Methods ───────────────────────────────────────────────────

    async def create(self, user: User) -> User:
        model = self._to_model(user)
        self._session.add(model)
        await self._session.flush()
        return self._to_entity(model)

    async def get_by_id(self, user_id: UUID) -> User | None:
        stmt = select(UserModel).where(UserModel.id == user_id)
        result = await self._session.execute(stmt)
        model = result.scalar_one_or_none()
        return self._to_entity(model) if model else None

    async def get_by_email(self, email: str) -> User | None:
        normalised = email.strip().lower()
        stmt = select(UserModel).where(func.lower(UserModel.email) == normalised)
        result = await self._session.execute(stmt)
        model = result.scalar_one_or_none()
        return self._to_entity(model) if model else None

    async def update(self, user: User) -> User:
        stmt = select(UserModel).where(UserModel.id == user.id)
        result = await self._session.execute(stmt)
        model = result.scalar_one_or_none()

        if model:
            model.email = user.email_str
            model.hashed_password = user.hashed_password
            model.full_name = user.full_name
            model.is_active = user.is_active
            model.updated_at = user.updated_at
            await self._session.flush()
            return self._to_entity(model)
        else:
            return await self.create(user)

    async def delete(self, user_id: UUID) -> None:
        stmt = delete(UserModel).where(UserModel.id == user_id)
        await self._session.execute(stmt)
        await self._session.flush()

    async def exists_by_email(self, email: str) -> bool:
        normalised = email.strip().lower()
        stmt = select(func.count()).select_from(UserModel).where(
            func.lower(UserModel.email) == normalised
        )
        result = await self._session.execute(stmt)
        count = result.scalar_one()
        return count > 0
