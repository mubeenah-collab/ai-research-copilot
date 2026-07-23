"""
JwtTokenService — Infrastructure Layer.

Concrete implementation of IJwtTokenService using python-jose.
Encapsulates token signing, expiration calculation, decoding, and claim extraction.
"""
from __future__ import annotations

from datetime import datetime, timedelta, timezone
from typing import Any
from uuid import UUID

from jose import JWTError, jwt

from src.application.ports.i_security_services import IJwtTokenService
from src.config.settings import Settings, get_settings
from src.domain.errors.unauthorized_error import UnauthorizedError
from src.infrastructure.logging.logger import get_logger

logger = get_logger(__name__)


class JwtTokenService(IJwtTokenService):
    """JWT Token management service implementation."""

    def __init__(self, settings: Settings | None = None) -> None:
        self._settings = settings or get_settings()

    def create_access_token(
        self,
        user_id: UUID,
        email: str,
        extra_claims: dict[str, Any] | None = None,
    ) -> str:
        """Create a signed JWT access token.

        Claims embedded:
          sub  : user_id (string)
          email: user email
          type : "access"
          iat  : issued-at timestamp
          exp  : expiration timestamp (now + ACCESS_TOKEN_EXPIRE_MINUTES)
        """
        now = datetime.now(timezone.utc)
        expires_at = now + timedelta(minutes=self._settings.ACCESS_TOKEN_EXPIRE_MINUTES)

        payload: dict[str, Any] = {
            "sub": str(user_id),
            "email": email,
            "type": "access",
            "iat": now,
            "exp": expires_at,
        }
        if extra_claims:
            payload.update(extra_claims)

        token = jwt.encode(
            payload,
            self._settings.SECRET_KEY,
            algorithm=self._settings.ALGORITHM,
        )
        return token

    def create_refresh_token(
        self,
        user_id: UUID,
        extra_claims: dict[str, Any] | None = None,
    ) -> tuple[str, datetime]:
        """Create a signed JWT refresh token.

        Claims embedded:
          sub : user_id (string)
          type: "refresh"
          iat : issued-at timestamp
          exp : expiration timestamp (now + REFRESH_TOKEN_EXPIRE_DAYS)
        """
        now = datetime.now(timezone.utc)
        expires_at = now + timedelta(days=self._settings.REFRESH_TOKEN_EXPIRE_DAYS)

        payload: dict[str, Any] = {
            "sub": str(user_id),
            "type": "refresh",
            "iat": now,
            "exp": expires_at,
        }
        if extra_claims:
            payload.update(extra_claims)

        token = jwt.encode(
            payload,
            self._settings.SECRET_KEY,
            algorithm=self._settings.ALGORITHM,
        )
        return token, expires_at

    def decode_token(self, token: str) -> dict[str, Any]:
        """Decode and validate a JWT token string."""
        try:
            payload = jwt.decode(
                token,
                self._settings.SECRET_KEY,
                algorithms=[self._settings.ALGORITHM],
            )
            return payload
        except JWTError as exc:
            logger.warning("JWT validation failed: %s", str(exc))
            raise UnauthorizedError("Invalid or expired authentication token.") from exc

    def get_user_id_from_token(self, token: str) -> UUID:
        """Extract and parse the user_id UUID from a valid token."""
        payload = self.decode_token(token)
        sub = payload.get("sub")
        if not sub:
            raise UnauthorizedError("Token payload missing subject ('sub') claim.")
        try:
            return UUID(sub)
        except ValueError as exc:
            raise UnauthorizedError("Invalid user_id format in token claim.") from exc
