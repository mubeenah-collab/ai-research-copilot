"""
IPasswordService & IJwtTokenService Ports — Application Layer.

Abstract contracts for security services.

Clean Architecture:
  - Application use-cases depend on these ports (interfaces).
  - Infrastructure implementations (BcryptPasswordService, JwtTokenService) implement these ports.
"""
from __future__ import annotations

from abc import ABC, abstractmethod
from datetime import datetime
from typing import Any
from uuid import UUID


class IPasswordService(ABC):
    """Contract for password hashing and verification."""

    @abstractmethod
    def hash_password(self, password: str) -> str:
        """Hash a plaintext password.

        Args:
            password: Raw plaintext password string.

        Returns:
            Securely hashed password string (e.g. bcrypt hash).
        """
        ...

    @abstractmethod
    def verify_password(self, plain_password: str, hashed_password: str) -> bool:
        """Verify a plaintext password against a stored hash.

        Args:
            plain_password:  Raw plaintext password string.
            hashed_password: Stored bcrypt hash string.

        Returns:
            True if password matches the hash, False otherwise.
        """
        ...


class IJwtTokenService(ABC):
    """Contract for JWT token generation, decoding, and validation."""

    @abstractmethod
    def create_access_token(
        self,
        user_id: UUID,
        email: str,
        extra_claims: dict[str, Any] | None = None,
    ) -> str:
        """Create a signed short-lived JWT access token.

        Args:
            user_id:      User UUID.
            email:        User email address.
            extra_claims: Optional custom claims to embed in payload.

        Returns:
            Signed JWT access token string.
        """
        ...

    @abstractmethod
    def create_refresh_token(
        self,
        user_id: UUID,
        extra_claims: dict[str, Any] | None = None,
    ) -> tuple[str, datetime]:
        """Create a signed long-lived JWT refresh token.

        Args:
            user_id:      User UUID.
            extra_claims: Optional custom claims.

        Returns:
            Tuple of (signed_refresh_token_str, UTC_expiration_datetime).
        """
        ...

    @abstractmethod
    def decode_token(self, token: str) -> dict[str, Any]:
        """Decode and validate a JWT token payload.

        Args:
            token: JWT token string.

        Returns:
            Decoded claims dict.

        Raises:
            UnauthorizedError: If token is expired, invalid, or tampered with.
        """
        ...

    @abstractmethod
    def get_user_id_from_token(self, token: str) -> UUID:
        """Extract and parse the user_id UUID from a valid token.

        Args:
            token: JWT token string.

        Returns:
            User UUID.

        Raises:
            UnauthorizedError: If token is invalid or user_id claim is missing/malformed.
        """
        ...
