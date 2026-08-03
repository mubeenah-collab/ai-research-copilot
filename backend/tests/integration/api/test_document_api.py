"""
Integration API tests — Document Endpoints (/api/v1/documents).

Tests /upload, list documents, and delete document endpoints.
"""
from __future__ import annotations

from datetime import datetime, timezone
from unittest.mock import AsyncMock, MagicMock, patch
from uuid import uuid4

import pytest
from httpx import ASGITransport, AsyncClient

from src.app import create_app
from src.domain.entities.user import User
from src.infrastructure.database.models.document_model import DocumentModel
from src.presentation.dependencies.container import (
    get_current_user,
    get_db,
    get_document_repository,
    get_rag_chain,
    get_vector_repository,
)


@pytest.fixture
def mock_db_session():
    return AsyncMock()


@pytest.fixture
def app(mock_db_session):
    fastapi_app = create_app()
    fastapi_app.dependency_overrides[get_db] = lambda: mock_db_session
    fastapi_app.dependency_overrides[get_vector_repository] = lambda: AsyncMock()
    fastapi_app.dependency_overrides[get_rag_chain] = lambda: AsyncMock()
    return fastapi_app


@pytest.fixture
def test_user():
    return User.create("api_user@example.com", "hash", "API User")


class TestDocumentAPI:

    @patch("builtins.open", create=True)
    @patch("os.makedirs")
    @patch("src.presentation.api.v1.routers.document_router.process_document_background")
    @pytest.mark.asyncio
    async def test_upload_document_endpoint(self, mock_bg_task, mock_makedirs, mock_open, app, test_user, mock_db_session) -> None:
        mock_doc_repo = AsyncMock()
        mock_doc_repo.create.side_effect = lambda d: d

        app.dependency_overrides[get_current_user] = lambda: test_user
        app.dependency_overrides[get_document_repository] = lambda: mock_doc_repo

        files = {"file": ("report.pdf", b"%PDF-1.4 sample content", "application/pdf")}

        async with AsyncClient(transport=ASGITransport(app=app), base_url="http://testserver") as client:
            res = await client.post("/api/v1/documents/upload", files=files)

        assert res.status_code == 202
        data = res.json()
        assert data["original_name"] == "report.pdf"
        assert data["document_type"] == "pdf"
        assert data["status"] == "pending"

    @pytest.mark.asyncio
    async def test_list_documents_endpoint(self, app, test_user, mock_db_session) -> None:
        now = datetime.now(timezone.utc)
        doc1 = DocumentModel(
            id=uuid4(),
            user_id=test_user.id,
            filename="f1.pdf",
            original_name="f1.pdf",
            file_path="/tmp/f1.pdf",
            document_type="pdf",
            status="pending",
            size_bytes=100,
            chunk_count=0,
            created_at=now,
            updated_at=now,
        )

        mock_scalars = MagicMock()
        mock_scalars.all.return_value = [doc1]

        mock_exec_res = MagicMock()
        mock_exec_res.scalars.return_value = mock_scalars
        mock_exec_res.scalar_one.return_value = 1  # count = 1

        mock_db_session.execute.return_value = mock_exec_res

        app.dependency_overrides[get_current_user] = lambda: test_user

        async with AsyncClient(transport=ASGITransport(app=app), base_url="http://testserver") as client:
            res = await client.get("/api/v1/documents")

        assert res.status_code == 200
        data = res.json()
        assert data["total"] == 1
        assert len(data["documents"]) == 1
        assert data["documents"][0]["original_name"] == "f1.pdf"
