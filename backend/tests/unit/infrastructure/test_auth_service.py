"""
Unit tests — Infrastructure Auth Services.

Tests BcryptPasswordService hashing and verification,
and JwtTokenService access/refresh token generation, decoding, expiry, and error handling.
"""
from __future__ import annotations

from uuid import uuid4

import pytest

from src.domain.errors.unauthorized_error import UnauthorizedError
from src.domain.errors.validation_error import DomainValidationError
from src.infrastructure.auth.bcrypt_password_service import BcryptPasswordService
from src.infrastructure.auth.jwt_token_service import JwtTokenService


class TestBcryptPasswordService:

    def test_hash_and_verify_password(self) -> None:
        service = BcryptPasswordService()
        password = "SecurePassword123!"

        hashed = service.hash_password(password)
        assert hashed != password
        assert service.verify_password(password, hashed) is True

    def test_verify_wrong_password_returns_false(self) -> None:
        service = BcryptPasswordService()
        hashed = service.hash_password("CorrectPassword123")

        assert service.verify_password("WrongPassword123", hashed) is False

    def test_short_password_raises_validation_error(self) -> None:
        service = BcryptPasswordService()
        with pytest.raises(DomainValidationError, match="at least 8 characters"):
            service.hash_password("short")

    def test_empty_password_verify(self) -> None:
        service = BcryptPasswordService()
        assert service.verify_password("", "somehash") is False


class TestJwtTokenService:

    def test_create_and_decode_access_token(self) -> None:
        jwt_service = JwtTokenService()
        user_id = uuid4()
        email = "user@example.com"

        token = jwt_service.create_access_token(user_id=user_id, email=email)
        assert isinstance(token, str)

        payload = jwt_service.decode_token(token)
        assert payload["sub"] == str(user_id)
        assert payload["email"] == email
        assert payload["type"] == "access"

    def test_get_user_id_from_token(self) -> None:
        jwt_service = JwtTokenService()
        user_id = uuid4()

        token = jwt_service.create_access_token(user_id=user_id, email="test@example.com")
        extracted_id = jwt_service.get_user_id_from_token(token)

        assert extracted_id == user_id

    def test_create_and_decode_refresh_token(self) -> None:
        jwt_service = JwtTokenService()
        user_id = uuid4()

        token, expires_at = jwt_service.create_refresh_token(user_id=user_id)
        assert isinstance(token, str)
        assert expires_at is not None

        payload = jwt_service.decode_token(token)
        assert payload["sub"] == str(user_id)
        assert payload["type"] == "refresh"

    def test_decode_invalid_token_raises_unauthorized(self) -> None:
        jwt_service = JwtTokenService()
        with pytest.raises(UnauthorizedError, match="Invalid or expired"):
            jwt_service.decode_token("invalid.jwt.token")

    def test_decode_tampered_token_raises_unauthorized(self) -> None:
        jwt_service = JwtTokenService()
        token = jwt_service.create_access_token(uuid4(), "test@example.com")
        tampered_token = token[:-5] + "XXXXX"

        with pytest.raises(UnauthorizedError):
            jwt_service.decode_token(tampered_token)
