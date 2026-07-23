"""
Domain Validation Error — Domain Layer.

Raised when domain invariants or business rules are violated.

Presentation layer maps this to HTTP 422 Unprocessable Entity.

Examples:
    raise DomainValidationError("Email address is not valid.")
    raise DomainValidationError("Chunk overlap must be less than chunk size.")
    raise DomainValidationError("File type '.exe' is not supported.")
"""
from __future__ import annotations

from src.domain.errors.domain_error import DomainError


class DomainValidationError(DomainError):
    """Raised when input data violates a domain business rule.

    This is distinct from Pydantic validation errors (which catch
    structural/type violations) — DomainValidationError expresses
    semantic rules that only the domain knows about.

    Args:
        message: Human-readable description of the violated rule.
    """

    def __init__(self, message: str) -> None:
        super().__init__(message)
