"""API v1 Schemas — public API."""
from src.presentation.api.v1.schemas.auth_schemas import (
    LoginRequest,
    RefreshTokenRequest,
    RegisterRequest,
    TokenResponse,
    UserResponse,
)
from src.presentation.api.v1.schemas.chat_schemas import (
    ChatMessageSchema,
    ChatRequest,
    ChatResponse,
    SourceSchema,
)
from src.presentation.api.v1.schemas.document_schemas import (
    DocumentListResponse,
    DocumentResponse,
)
from src.presentation.api.v1.schemas.report_schemas import (
    GenerateReportRequest,
    ReportResponse,
)

__all__ = [
    # Auth
    "RegisterRequest", "UserResponse", "LoginRequest", "TokenResponse", "RefreshTokenRequest",
    # Document
    "DocumentResponse", "DocumentListResponse",
    # Chat
    "ChatRequest", "ChatMessageSchema", "ChatResponse", "SourceSchema",
    # Report
    "GenerateReportRequest", "ReportResponse",
]
