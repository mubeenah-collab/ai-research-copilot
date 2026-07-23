"""
IUserRepository — Domain Layer.

Abstract repository interface for User persistence.

All methods are async. Concrete implementations live in:
    src/infrastructure/database/repositories/sqlalchemy_user_repository.py

No application or infrastructure code should be imported here.
"""
from __future__ import annotations

from abc import ABC, abstractmethod
from uuid import UUID

from src.domain.entities.user import User


class IUserRepository(ABC):
    """Contract for User data persistence.

    Concrete implementations must honour these semantics:
      - create()  : persist a new User; return the persisted entity.
      - get_by_id(): return None (not raise) if user not found.
      - get_by_email(): case-insensitive; return None if not found.
      - update()  : persist changes; return the updated entity.
      - delete()  : hard-delete by primary key.
      - exists_by_email(): low-cost existence check (no full SELECT).
    """

    @abstractmethod
    async def create(self, user: User) -> User:
        """Persist a new User.

        Args:
            user: New User entity (id already set by the entity factory).

        Returns:
            The persisted User (may include DB-generated fields).
        """
        ...

    @abstractmethod
    async def get_by_id(self, user_id: UUID) -> User | None:
        """Retrieve a User by primary key.

        Args:
            user_id: User UUID.

        Returns:
            User entity, or None if not found.
        """
        ...

    @abstractmethod
    async def get_by_email(self, email: str) -> User | None:
        """Retrieve a User by email address (case-insensitive).

        Args:
            email: Email address to search.

        Returns:
            User entity, or None if not found.
        """
        ...

    @abstractmethod
    async def update(self, user: User) -> User:
        """Persist changes to an existing User.

        Args:
            user: Modified User entity.

        Returns:
            Updated User entity.
        """
        ...

    @abstractmethod
    async def delete(self, user_id: UUID) -> None:
        """Hard-delete a User by primary key.

        Args:
            user_id: UUID of the User to delete.
        """
        ...

    @abstractmethod
    async def exists_by_email(self, email: str) -> bool:
        """Check whether a User with the given email exists.

        More efficient than get_by_email() when the full entity is not needed.

        Args:
            email: Email address to check.

        Returns:
            True if a User with this email exists.
        """
        ...
