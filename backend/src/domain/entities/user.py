"""
User Entity — Domain Layer.

Represents a registered user of the AI Copilot system.

Design notes:
  - Passwords are stored ONLY as hashes. Hashing logic lives in
    infrastructure/auth/bcrypt_password_service.py.
  - The entity owns state-transition methods (activate/deactivate)
    that enforce business invariants.
  - Email is a value object for validated, normalised access.
  - No references to SQLAlchemy, FastAPI, or any external library.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
from uuid import UUID, uuid4

from src.domain.errors.validation_error import DomainValidationError
from src.domain.value_objects.email import Email

_MAX_FULL_NAME_LENGTH = 100


@dataclass
class User:
    """Authenticated user entity.

    Attributes:
        id:              Unique user identifier.
        email:           Validated email value object.
        hashed_password: bcrypt-hashed password. Never the plaintext.
        full_name:       Display name (1–100 characters).
        is_active:       Whether the account is active.
        created_at:      UTC timestamp when the record was created.
        updated_at:      UTC timestamp of the last modification.
    """

    id: UUID
    email: Email
    hashed_password: str
    full_name: str
    is_active: bool = True
    created_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
    updated_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))

    # ── Factory ──────────────────────────────────────────────────────────────

    @classmethod
    def create(
        cls,
        email: str,
        hashed_password: str,
        full_name: str,
    ) -> "User":
        """Create a new User with a generated UUID.

        Args:
            email:           Raw email string — validated by Email value object.
            hashed_password: Pre-hashed password (bcrypt).
            full_name:       User's display name.

        Returns:
            New User entity ready to be persisted.

        Raises:
            ValueError:           If the email is invalid.
            DomainValidationError: If full_name is empty.
        """
        clean_name = full_name.strip()
        if not clean_name:
            raise DomainValidationError("Full name cannot be empty.")

        return cls(
            id=uuid4(),
            email=Email(email),
            hashed_password=hashed_password,
            full_name=clean_name[:_MAX_FULL_NAME_LENGTH],
        )

    # ── Business Methods ─────────────────────────────────────────────────────

    def deactivate(self) -> None:
        """Deactivate the user account.

        Raises:
            DomainValidationError: If the account is already inactive.
        """
        if not self.is_active:
            raise DomainValidationError(
                f"User '{self.email}' is already deactivated."
            )
        self.is_active = False
        self._touch()

    def activate(self) -> None:
        """Reactivate a previously deactivated user account.

        Raises:
            DomainValidationError: If the account is already active.
        """
        if self.is_active:
            raise DomainValidationError(
                f"User '{self.email}' is already active."
            )
        self.is_active = True
        self._touch()

    def update_full_name(self, full_name: str) -> None:
        """Update the user's display name.

        Args:
            full_name: New display name (1–100 characters).

        Raises:
            DomainValidationError: If full_name is empty.
        """
        clean = full_name.strip()
        if not clean:
            raise DomainValidationError("Full name cannot be empty.")
        self.full_name = clean[:_MAX_FULL_NAME_LENGTH]
        self._touch()

    # ── Computed Properties ──────────────────────────────────────────────────

    @property
    def email_str(self) -> str:
        """Email as a plain string (convenience shortcut)."""
        return str(self.email)

    # ── Internal Helpers ─────────────────────────────────────────────────────

    def _touch(self) -> None:
        """Update the `updated_at` timestamp to now."""
        self.updated_at = datetime.now(timezone.utc)
