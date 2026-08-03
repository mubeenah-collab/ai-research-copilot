"""
Unit test — Image upload endpoint validation.

Verifies that:
  - Valid image upload returns 201 Created and saves path.
  - Invalid dummy text / corrupt byte file with .png extension fails Pillow validation and returns HTTP 400 Bad Request.
"""
import io
import pytest
from PIL import Image
from httpx import ASGITransport, AsyncClient

from src.app import create_app
from src.domain.entities.user import User
from src.presentation.dependencies.container import get_current_user


@pytest.fixture
def test_user():
    return User.create("test_chat_user@example.com", "hash", "Chat User")


@pytest.fixture
def app(test_user):
    fastapi_app = create_app()
    fastapi_app.dependency_overrides[get_current_user] = lambda: test_user
    return fastapi_app


@pytest.mark.asyncio
async def test_upload_chat_image_valid(app) -> None:
    """Uploading a valid PNG image should succeed and return 201 Created."""
    img = Image.new("RGB", (10, 10), color="blue")
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    valid_bytes = buf.getvalue()

    files = {"file": ("test_valid.png", valid_bytes, "image/png")}
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://testserver") as client:
        response = await client.post("/api/v1/chat/upload-image", files=files)

    assert response.status_code == 201
    data = response.json()
    assert "image_path" in data
    assert data["filename"] == "test_valid.png"


@pytest.mark.asyncio
async def test_upload_chat_image_corrupt_fails_validation(app) -> None:
    """Uploading dummy 70-byte non-image content named test.png should return HTTP 400."""
    dummy_bytes = b"This is dummy text pretending to be a png file for testing purposes."

    files = {"file": ("fake_image.png", dummy_bytes, "image/png")}
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://testserver") as client:
        response = await client.post("/api/v1/chat/upload-image", files=files)

    assert response.status_code == 400
    detail = response.json()["detail"]
    assert "Invalid or corrupted image file" in detail
