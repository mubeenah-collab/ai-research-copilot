"""
Report Entity — Domain Layer.

Represents a generated AI report, typically produced by the
POST /report endpoint using the CrewAI synthesis pipeline.

A report aggregates findings from one or more source documents into
a structured, exportable document.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
from uuid import UUID, uuid4

from src.domain.errors.validation_error import DomainValidationError

_MAX_TITLE_LENGTH = 300


@dataclass
class Report:
    """A generated AI analysis report.

    Attributes:
        id:           Unique report identifier.
        user_id:      User who requested the report.
        title:        Report title (1–300 chars).
        content:      Full Markdown report body.
        summary:      Optional executive summary (shorter than content).
        document_ids: UUIDs of source documents used to generate the report.
        created_at:   UTC creation timestamp.
    """

    id: UUID
    user_id: UUID
    title: str
    content: str
    summary: str | None = None
    document_ids: list[UUID] = field(default_factory=list)
    created_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))

    # ── Factory ──────────────────────────────────────────────────────────────

    @classmethod
    def create(
        cls,
        user_id: UUID,
        title: str,
        content: str,
        document_ids: list[UUID] | None = None,
        summary: str | None = None,
    ) -> "Report":
        """Create a new Report with a generated UUID.

        Args:
            user_id:      Owning user's UUID.
            title:        Report title.
            content:      Full report body (Markdown).
            document_ids: Source document UUIDs.
            summary:      Optional short summary.

        Returns:
            New Report entity.

        Raises:
            DomainValidationError: If title or content is empty.
        """
        if not title or not title.strip():
            raise DomainValidationError("Report title cannot be empty.")
        if not content or not content.strip():
            raise DomainValidationError("Report content cannot be empty.")

        return cls(
            id=uuid4(),
            user_id=user_id,
            title=title.strip()[:_MAX_TITLE_LENGTH],
            content=content,
            summary=summary,
            document_ids=document_ids or [],
        )

    # ── Business Methods ─────────────────────────────────────────────────────

    def update_content(self, content: str, summary: str | None = None) -> None:
        """Replace the report content (e.g. after regeneration).

        Args:
            content: New report body.
            summary: Updated summary, or None to keep existing.

        Raises:
            DomainValidationError: If content is empty.
        """
        if not content or not content.strip():
            raise DomainValidationError("Report content cannot be empty.")
        self.content = content
        if summary is not None:
            self.summary = summary

    # ── Computed Properties ───────────────────────────────────────────────────

    @property
    def word_count(self) -> int:
        """Approximate word count of the report body."""
        return len(self.content.split())

    @property
    def source_document_count(self) -> int:
        """Number of documents referenced in this report."""
        return len(self.document_ids)

    @property
    def has_summary(self) -> bool:
        """True if a separate executive summary was generated."""
        return self.summary is not None and len(self.summary.strip()) > 0
