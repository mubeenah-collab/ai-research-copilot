"""API v1 Routers — public API."""
from src.presentation.api.v1.routers.auth_router import router as auth_router
from src.presentation.api.v1.routers.chat_router import router as chat_router
from src.presentation.api.v1.routers.document_router import (
    router as document_router,
)
from src.presentation.api.v1.routers.report_router import router as report_router

__all__ = [
    "auth_router",
    "document_router",
    "chat_router",
    "report_router",
]
