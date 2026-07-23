"""Application DTOs — public API."""
from src.application.dtos.ai_dtos import (
    ChatMessageDTO,
    ChatRequestDTO,
    ChatResponseDTO,
    GenerateReportRequestDTO,
    ReportResponseDTO,
)
from src.application.dtos.auth_dtos import (
    LoginRequestDTO,
    RefreshTokenRequestDTO,
    RegisterRequestDTO,
    RegisterResponseDTO,
    TokenResponseDTO,
)
from src.application.dtos.document_dtos import (
    DocumentListResponseDTO,
    DocumentResponseDTO,
    UploadDocumentRequestDTO,
)

__all__ = [
    # Auth
    "RegisterRequestDTO", "RegisterResponseDTO", "LoginRequestDTO",
    "TokenResponseDTO", "RefreshTokenRequestDTO",
    # Document
    "UploadDocumentRequestDTO", "DocumentResponseDTO", "DocumentListResponseDTO",
    # AI
    "ChatMessageDTO", "ChatRequestDTO", "ChatResponseDTO",
    "GenerateReportRequestDTO", "ReportResponseDTO",
]
