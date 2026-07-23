"""
Unauthorized Error — Domain Layer.

Raised when an operation requires authentication or a user does not
have the necessary permissions to perform the requested action.

Presentation layer maps this to HTTP 401 Unauthorized.

Examples:
    raise UnauthorizedError()                          # Generic
    raise UnauthorizedError("Token has expired.")      # Specific reason
    raise UnauthorizedError("Insufficient permissions to delete documents.")
"""
from __future__ import annotations

from src.domain.errors.domain_error import DomainError


class UnauthorizedError(DomainError):
    """Raised when authentication or authorisation fails.

    Args:
        message: Optional description of why access was denied.
                 Defaults to "Unauthorized."
    """

    def __init__(self, message: str = "Unauthorized.") -> None:
        super().__init__(message)
