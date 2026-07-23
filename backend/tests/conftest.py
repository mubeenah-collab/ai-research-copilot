"""
Pytest Configuration and Shared Fixtures.

This conftest.py is the test foundation for ALL modules.
It provides:
  - app:    FastAPI application instance (session-scoped)
  - client: Async HTTP test client using httpx (function-scoped)
  - settings: Application settings (session-scoped)

Each subsequent module's conftest.py will add domain-specific
fixtures (mock repositories, test DB sessions, mock AI services).

Running tests:
    # All unit tests (no external deps)
    pytest tests/unit/ -v

    # All integration tests (requires running PostgreSQL + ChromaDB)
    pytest tests/integration/ -v -m integration

    # Full suite with coverage
    pytest --cov=src --cov-report=html

    # Single test
    pytest tests/unit/test_config.py::test_settings_loaded -v
"""
from __future__ import annotations

import os
import pytest
import pytest_asyncio
from fastapi import FastAPI
from httpx import ASGITransport, AsyncClient

# Set default test environment variables if not present in environment
os.environ.setdefault("SECRET_KEY", "test-secret-key-for-unit-testing-32bytes")
os.environ.setdefault("DATABASE_URL", "postgresql+asyncpg://test:test@localhost:5432/test_db")
os.environ.setdefault("GOOGLE_API_KEY", "test-google-api-key")

from src.config.settings import Settings, get_settings


# ── Settings ──────────────────────────────────────────────────────────────────

@pytest.fixture(scope="session")
def settings() -> Settings:
    """Application settings fixture.

    Uses the real settings (reads .env or environment variables).
    Tests requiring different settings should override individual values.
    """
    return get_settings()


# ── Application ───────────────────────────────────────────────────────────────

@pytest.fixture(scope="session")
def app() -> FastAPI:
    """FastAPI application fixture (created once per test session).

    The app is created without starting the uvicorn server,
    so no ports are bound and no actual network traffic occurs.
    """
    from src.app import create_app
    return create_app()


# ── HTTP Test Client ──────────────────────────────────────────────────────────

@pytest_asyncio.fixture
async def client(app: FastAPI) -> AsyncClient:
    """Async HTTP test client fixture.

    Uses httpx.AsyncClient with ASGITransport to send requests
    directly to the FastAPI app without a running server.

    Usage:
        async def test_health(client):
            response = await client.get("/health")
            assert response.status_code == 200
            assert response.json()["status"] == "healthy"
    """
    async with AsyncClient(
        transport=ASGITransport(app=app),
        base_url="http://testserver",
        headers={"Content-Type": "application/json"},
    ) as ac:
        yield ac


# ── Authenticated Client ──────────────────────────────────────────────────────
# This fixture will be fully implemented in Module 6 (Auth Use-Cases)
# when JWT token generation is available. Stub provided here.

@pytest_asyncio.fixture
async def auth_client(client: AsyncClient) -> AsyncClient:
    """Authenticated HTTP test client.

    Adds a mock JWT Authorization header to all requests.
    Replace with real token generation in Module 6.
    """
    client.headers.update({"Authorization": "Bearer test-token-placeholder"})
    return client
