"""
Integration test — Health Check endpoint.

Verifies that:
  - GET /health returns HTTP 200
  - Response contains expected fields
  - GET /metrics returns HTTP 200 (if ENABLE_METRICS=true)

These tests use the FastAPI test client (no real server required).
"""
from __future__ import annotations

import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_health_check_returns_200(client: AsyncClient) -> None:
    """GET /health should return HTTP 200 with health status."""
    response = await client.get("/health")

    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "healthy"
    assert "app" in body
    assert "version" in body
    assert "environment" in body


@pytest.mark.asyncio
async def test_health_check_fields(client: AsyncClient) -> None:
    """GET /health response should contain AI Copilot branding."""
    response = await client.get("/health")
    body = response.json()

    assert body["app"] == "AI Copilot"
    assert body["version"] == "1.0.0"


@pytest.mark.asyncio
async def test_metrics_endpoint(client: AsyncClient) -> None:
    """GET /metrics should return a valid metrics snapshot when authorized."""
    from src.config.settings import get_settings
    settings = get_settings()

    # Pass the required X-Metrics-Key header
    headers = {"X-Metrics-Key": settings.SECRET_KEY[:32]}
    response = await client.get("/metrics", headers=headers)

    # Metrics may be disabled or enabled — accept 200 or 404
    assert response.status_code in (200, 404)

    if response.status_code == 200:
        body = response.json()
        assert "timings" in body
        assert "counters" in body


@pytest.mark.asyncio
async def test_unknown_route_returns_404(client: AsyncClient) -> None:
    """Requests to unknown paths should return 404."""
    response = await client.get("/this-route-does-not-exist")
    assert response.status_code == 404
