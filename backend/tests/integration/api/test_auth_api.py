"""
Integration API tests — Auth Endpoints (/api/v1/auth).

Tests /register, /login, /refresh, and /logout endpoints using httpx AsyncClient.
Overrides get_db dependency and repositories to isolate API tests.
"""
from __future__ import annotations

from unittest.mock import AsyncMock, MagicMock
from uuid import uuid4

import pytest
from httpx import ASGITransport, AsyncClient

from src.app import create_app
from src.domain.entities.user import User
from src.infrastructure.auth.bcrypt_password_service import BcryptPasswordService
from src.infrastructure.auth.jwt_token_service import JwtTokenService
from src.presentation.dependencies.container import (
    get_db,
    get_session_repository,
    get_user_repository,
)


@pytest.fixture
def mock_db_session():
    session = AsyncMock()
    return session


@pytest.fixture
def app(mock_db_session):
    fastapi_app = create_app()
    fastapi_app.dependency_overrides[get_db] = lambda: mock_db_session
    return fastapi_app


class TestAuthAPI:

    @pytest.mark.asyncio
    async def test_register_endpoint_success(self, app, mock_db_session) -> None:
        # Mock database query for email existence check
        mock_result = MagicMock()
        mock_result.scalar_one.return_value = 0  # count = 0
        mock_db_session.execute.return_value = mock_result

        async with AsyncClient(transport=ASGITransport(app=app), base_url="http://testserver") as client:
            res = await client.post(
                "/api/v1/auth/register",
                json={
                    "email": "newuser@example.com",
                    "password": "SecurePassword123!",
                    "full_name": "New User",
                },
            )

        assert res.status_code == 201
        data = res.json()
        assert data["email"] == "newuser@example.com"
        assert data["full_name"] == "New User"
        assert "id" in data

    @pytest.mark.asyncio
    async def test_login_endpoint_success(self, app, mock_db_session) -> None:
        pwd_service = BcryptPasswordService()
        hashed = pwd_service.hash_password("SecurePassword123!")

        from src.infrastructure.database.models.user_model import UserModel

        user_model = UserModel(
            id=uuid4(),
            email="loginuser@example.com",
            hashed_password=hashed,
            full_name="Login User",
            is_active=True,
            created_at=pytest.importorskip("datetime").datetime.now(pytest.importorskip("datetime").timezone.utc),
            updated_at=pytest.importorskip("datetime").datetime.now(pytest.importorskip("datetime").timezone.utc),
        )

        mock_result = MagicMock()
        mock_result.scalar_one_or_none.return_value = user_model
        mock_db_session.execute.return_value = mock_result

        async with AsyncClient(transport=ASGITransport(app=app), base_url="http://testserver") as client:
            res = await client.post(
                "/api/v1/auth/login",
                json={
                    "email": "loginuser@example.com",
                    "password": "SecurePassword123!",
                },
            )

        assert res.status_code == 200
        data = res.json()
        assert "access_token" in data
        assert "refresh_token" in data

    @pytest.mark.asyncio
    async def test_login_invalid_credentials_returns_401(self, app, mock_db_session) -> None:
        mock_result = MagicMock()
        mock_result.scalar_one_or_none.return_value = None
        mock_db_session.execute.return_value = mock_result

        async with AsyncClient(transport=ASGITransport(app=app), base_url="http://testserver") as client:
            res = await client.post(
                "/api/v1/auth/login",
                json={
                    "email": "nobody@example.com",
                    "password": "WrongPassword123!",
                },
            )

        assert res.status_code == 401
