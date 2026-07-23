"""
Not Found Error — Domain Layer.

Raised when a requested resource does not exist in the system.

Presentation layer maps this to HTTP 404 Not Found.

Example:
    raise NotFoundError("Document", document_id)
    # → "Document with id 'abc-123' was not found."
"""
from __future__ import annotations

from src.domain.errors.domain_error import DomainError


class NotFoundError(DomainError):
    """Raised when a repository lookup returns no result.

    Args:
        resource:   Resource type name (e.g. "Document", "User", "Conversation")
        identifier: The ID or key that was not found.
    """

    def __init__(self, resource: str, identifier: str | int) -> None:
        super().__init__(f"{resource} with id '{identifier}' was not found.")
        self.resource = resource
        self.identifier = identifier
