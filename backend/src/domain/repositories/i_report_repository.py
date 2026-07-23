"""
IReportRepository — Domain Layer.

Abstract repository interface for Report persistence.
"""
from __future__ import annotations

from abc import ABC, abstractmethod
from uuid import UUID

from src.domain.entities.report import Report


class IReportRepository(ABC):
    """Contract for Report data persistence."""

    @abstractmethod
    async def create(self, report: Report) -> Report:
        """Persist a new Report."""
        ...

    @abstractmethod
    async def get_by_id(self, report_id: UUID) -> Report | None:
        """Retrieve a Report by primary key. Returns None if not found."""
        ...

    @abstractmethod
    async def get_by_user_id(
        self,
        user_id: UUID,
        skip: int = 0,
        limit: int = 50,
    ) -> list[Report]:
        """Retrieve all Reports owned by a user (newest first).

        Args:
            user_id: Owner's UUID.
            skip:    Offset for pagination.
            limit:   Maximum number to return.
        """
        ...

    @abstractmethod
    async def update(self, report: Report) -> Report:
        """Persist changes to an existing Report (e.g. after regeneration)."""
        ...

    @abstractmethod
    async def delete(self, report_id: UUID) -> None:
        """Hard-delete a Report by primary key."""
        ...

    @abstractmethod
    async def count_by_user_id(self, user_id: UUID) -> int:
        """Return the total number of Reports owned by a user."""
        ...
