"""
Unit tests — Application Layer Auth Use-Cases.

Tests RegisterUserUseCase, LoginUserUseCase, RefreshTokenUseCase, and LogoutUserUseCase.
Uses AsyncMock for repositories and security ports to ensure fast, isolated testing.
"""
from __future__ import annotations

from datetime import datetime, timezone
from unittest.mock import AsyncMock, MagicMock
from uuid import uuid4

import pytest

from src.application.dtos.auth_dtos import (
    LoginRequestDTO,
    RefreshTokenRequestDTO,
    RegisterRequestDTO,
)
from src.application.use_cases.auth.login_use_case import LoginUserUseCase
from src.application.use_cases.auth.logout_use_case import LogoutUserUseCase
from src.application.use_cases.auth.refresh_token_use_case import RefreshTokenUseCase
from src.application.use_cases.auth.register_use_case import RegisterUserUseCase
from src.domain.entities.session import Session
from src.domain.entities.user import User
from src.domain.errors.unauthorized_error import UnauthorizedError
from src.domain.errors.validation_error import DomainValidationError


# ══════════════════════════════════════════════════════════════════════════════
# RegisterUserUseCase
# ══════════════════════════════════════════════════════════════════════════════

class TestRegisterUserUseCase:

    @pytest.mark.asyncio
    async def test_register_user_success(self) -> None:
        mock_user_repo = AsyncMock()
        mock_user_repo.exists_by_email.return_value = False
        mock_user_repo.create.side_effect = lambda u: u  # return the entity passed in

        mock_pwd_service = MagicMock()
        mock_pwd_service.hash_password.return_value = "$2b$12$hashed_pwd_string"

        use_case = RegisterUserUseCase(
            user_repository=mock_user_repo,
            password_service=mock_pwd_service,
        )

        dto = RegisterRequestDTO(
            email="test@example.com",
            password="SecurePassword123!",
            full_name="Test User",
        )

        response = await use_case.execute(dto)

        assert response.email == "test@example.com"
        assert response.full_name == "Test User"
        assert response.user_id is not None
        mock_user_repo.exists_by_email.assert_called_once_with("test@example.com")
        mock_pwd_service.hash_password.assert_called_once_with("SecurePassword123!")
        mock_user_repo.create.assert_called_once()

    @pytest.mark.asyncio
    async def test_register_duplicate_email_raises_validation_error(self) -> None:
        mock_user_repo = AsyncMock()
        mock_user_repo.exists_by_email.return_value = True

        mock_pwd_service = MagicMock()

        use_case = RegisterUserUseCase(
            user_repository=mock_user_repo,
            password_service=mock_pwd_service,
        )

        dto = RegisterRequestDTO("existing@example.com", "Password123!", "Alice")

        with pytest.raises(DomainValidationError, match="already registered"):
            await use_case.execute(dto)


# ══════════════════════════════════════════════════════════════════════════════
# LoginUserUseCase
# ══════════════════════════════════════════════════════════════════════════════

class TestLoginUserUseCase:

    @pytest.mark.asyncio
    async def test_login_user_success(self) -> None:
        user = User.create("alice@example.com", "$2b$12$hash", "Alice Smith")

        mock_user_repo = AsyncMock()
        mock_user_repo.get_by_email.return_value = user

        mock_session_repo = AsyncMock()
        mock_session_repo.create.side_effect = lambda s: s

        mock_pwd_service = MagicMock()
        mock_pwd_service.verify_password.return_value = True

        mock_token_service = MagicMock()
        mock_token_service.create_access_token.return_value = "access_token_jwt"
        mock_token_service.create_refresh_token.return_value = (
            "refresh_token_jwt",
            datetime.now(timezone.utc),
        )

        use_case = LoginUserUseCase(
            user_repository=mock_user_repo,
            session_repository=mock_session_repo,
            password_service=mock_pwd_service,
            token_service=mock_token_service,
        )

        dto = LoginRequestDTO(email="alice@example.com", password="SecurePassword123!")
        response = await use_case.execute(dto)

        assert response.access_token == "access_token_jwt"
        assert response.refresh_token == "refresh_token_jwt"
        assert response.token_type == "bearer"

        mock_session_repo.create.assert_called_once()

    @pytest.mark.asyncio
    async def test_login_user_not_found_raises_unauthorized(self) -> None:
        mock_user_repo = AsyncMock()
        mock_user_repo.get_by_email.return_value = None

        use_case = LoginUserUseCase(
            user_repository=mock_user_repo,
            session_repository=AsyncMock(),
            password_service=MagicMock(),
            token_service=MagicMock(),
        )

        dto = LoginRequestDTO("nobody@example.com", "Password123!")
        with pytest.raises(UnauthorizedError, match="Invalid email or password"):
            await use_case.execute(dto)

    @pytest.mark.asyncio
    async def test_login_wrong_password_raises_unauthorized(self) -> None:
        user = User.create("alice@example.com", "$2b$12$hash", "Alice")
        mock_user_repo = AsyncMock()
        mock_user_repo.get_by_email.return_value = user

        mock_pwd_service = MagicMock()
        mock_pwd_service.verify_password.return_value = False

        use_case = LoginUserUseCase(
            user_repository=mock_user_repo,
            session_repository=AsyncMock(),
            password_service=mock_pwd_service,
            token_service=MagicMock(),
        )

        dto = LoginRequestDTO("alice@example.com", "WrongPassword")
        with pytest.raises(UnauthorizedError, match="Invalid email or password"):
            await use_case.execute(dto)

    @pytest.mark.asyncio
    async def test_login_inactive_user_raises_unauthorized(self) -> None:
        user = User.create("deactive@example.com", "$2b$12$hash", "Deactive User")
        user.is_active = False

        mock_user_repo = AsyncMock()
        mock_user_repo.get_by_email.return_value = user

        mock_pwd_service = MagicMock()
        mock_pwd_service.verify_password.return_value = True

        use_case = LoginUserUseCase(
            user_repository=mock_user_repo,
            session_repository=AsyncMock(),
            password_service=mock_pwd_service,
            token_service=MagicMock(),
        )

        dto = LoginRequestDTO("deactive@example.com", "Password123!")
        with pytest.raises(UnauthorizedError, match="deactivated"):
            await use_case.execute(dto)


# ══════════════════════════════════════════════════════════════════════════════
# RefreshTokenUseCase
# ══════════════════════════════════════════════════════════════════════════════

class TestRefreshTokenUseCase:

    @pytest.mark.asyncio
    async def test_refresh_token_success(self) -> None:
        user_id = uuid4()
        user = User.create("alice@example.com", "hash", "Alice")
        session = Session.create(user_id=user.id, refresh_token="valid_refresh_token")

        mock_token_service = MagicMock()
        mock_token_service.decode_token.return_value = {"type": "refresh", "sub": str(user.id)}
        mock_token_service.create_access_token.return_value = "new_access_token"

        mock_session_repo = AsyncMock()
        mock_session_repo.get_by_refresh_token.return_value = session

        mock_user_repo = AsyncMock()
        mock_user_repo.get_by_id.return_value = user

        use_case = RefreshTokenUseCase(
            session_repository=mock_session_repo,
            user_repository=mock_user_repo,
            token_service=mock_token_service,
        )

        dto = RefreshTokenRequestDTO(refresh_token="valid_refresh_token")
        response = await use_case.execute(dto)

        assert response.access_token == "new_access_token"
        assert response.refresh_token == "valid_refresh_token"

    @pytest.mark.asyncio
    async def test_refresh_revoked_session_raises_unauthorized(self) -> None:
        session = Session.create(uuid4(), "revoked_token")
        session.revoke()

        mock_token_service = MagicMock()
        mock_token_service.decode_token.return_value = {"type": "refresh"}

        mock_session_repo = AsyncMock()
        mock_session_repo.get_by_refresh_token.return_value = session

        use_case = RefreshTokenUseCase(
            session_repository=mock_session_repo,
            user_repository=AsyncMock(),
            token_service=mock_token_service,
        )

        dto = RefreshTokenRequestDTO(refresh_token="revoked_token")
        with pytest.raises(UnauthorizedError, match="revoked or expired"):
            await use_case.execute(dto)


# ══════════════════════════════════════════════════════════════════════════════
# LogoutUserUseCase
# ══════════════════════════════════════════════════════════════════════════════

class TestLogoutUserUseCase:

    @pytest.mark.asyncio
    async def test_logout_single_session(self) -> None:
        session = Session.create(uuid4(), "token_123")
        mock_session_repo = AsyncMock()
        mock_session_repo.get_by_refresh_token.return_value = session

        use_case = LogoutUserUseCase(session_repository=mock_session_repo)

        await use_case.logout_single_session("token_123")

        assert session.is_revoked is True
        mock_session_repo.update.assert_called_once_with(session)

    @pytest.mark.asyncio
    async def test_logout_all_sessions(self) -> None:
        user_id = uuid4()
        mock_session_repo = AsyncMock()
        mock_session_repo.revoke_all_for_user.return_value = 3

        use_case = LogoutUserUseCase(session_repository=mock_session_repo)

        revoked_count = await use_case.logout_all_sessions(user_id)

        assert revoked_count == 3
        mock_session_repo.revoke_all_for_user.assert_called_once_with(user_id)
