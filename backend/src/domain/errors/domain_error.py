"""
Domain Error — Domain Layer.

Base exception class for all domain-level errors.

Design principles:
  - All custom exceptions inherit from DomainError.
  - DomainError itself is never raised directly; use a specific subclass.
  - Domain errors carry a human-readable message.
  - They contain NO references to HTTP status codes — that mapping
    happens in the Presentation layer (exception handlers in app.py).
"""
from __future__ import annotations


class DomainError(Exception):
    """Base class for all domain errors in the AI Copilot system.

    Subclass this for every specific error condition the domain can raise.
    The Presentation layer maps subclasses to appropriate HTTP status codes.

    Args:
        message: Human-readable description of what went wrong.
    """

    def __init__(self, message: str) -> None:
        super().__init__(message)
        self.message = message

    def __repr__(self) -> str:
        return f"{self.__class__.__name__}(message={self.message!r})"

    def __str__(self) -> str:
        return self.message
