"""
BcryptPasswordService — Infrastructure Layer.

Concrete implementation of IPasswordService using the standard `bcrypt` library.
Handles secure password hashing and constant-time verification.
"""
from __future__ import annotations

import bcrypt

from src.application.ports.i_security_services import IPasswordService
from src.domain.errors.validation_error import DomainValidationError

# Bcrypt maximum input limit is 72 bytes
_MAX_BCRYPT_BYTES = 72


class BcryptPasswordService(IPasswordService):
    """Bcrypt password hashing and verification service."""

    @staticmethod
    def _to_bytes(password: str) -> bytes:
        """Encode password to bytes and truncate to max 72 bytes."""
        return password.encode("utf-8")[:_MAX_BCRYPT_BYTES]

    def hash_password(self, password: str) -> str:
        """Hash a plaintext password with bcrypt salt.

        Args:
            password: Raw plaintext password string.

        Returns:
            Hashed password string.

        Raises:
            DomainValidationError: If password is empty or too short (< 8 chars).
        """
        if not password or len(password) < 8:
            raise DomainValidationError(
                "Password must be at least 8 characters long."
            )

        pwd_bytes = self._to_bytes(password)
        salt = bcrypt.gensalt()
        hashed = bcrypt.hashpw(pwd_bytes, salt)
        return hashed.decode("utf-8")

    def verify_password(self, plain_password: str, hashed_password: str) -> bool:
        """Verify a plaintext password against a stored bcrypt hash.

        Args:
            plain_password:  Raw plaintext password string.
            hashed_password: Stored bcrypt hash string.

        Returns:
            True if password matches, False otherwise.
        """
        if not plain_password or not hashed_password:
            return False
        try:
            plain_bytes = self._to_bytes(plain_password)
            hash_bytes = hashed_password.encode("utf-8")
            return bcrypt.checkpw(plain_bytes, hash_bytes)
        except Exception:
            return False
