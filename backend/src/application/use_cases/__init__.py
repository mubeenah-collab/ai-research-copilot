"""Application Use-Cases — public API."""
from src.application.use_cases.ai import ChatUseCase, GenerateReportUseCase
from src.application.use_cases.auth import (
    LoginUserUseCase,
    LogoutUserUseCase,
    RefreshTokenUseCase,
    RegisterUserUseCase,
)
from src.application.use_cases.document import (
    DeleteDocumentUseCase,
    ListDocumentsUseCase,
    UploadDocumentUseCase,
)

__all__ = [
    # Auth
    "RegisterUserUseCase", "LoginUserUseCase", "RefreshTokenUseCase", "LogoutUserUseCase",
    # Document
    "UploadDocumentUseCase", "ListDocumentsUseCase", "DeleteDocumentUseCase",
    # AI
    "ChatUseCase", "GenerateReportUseCase",
]
