"""Application Layer — top-level public API.

Contains:
  - dtos/       — Input/Output Data Transfer Objects
  - ports/      — Interface ports for external adapters
  - use_cases/  — Pure application business logic orchestrators
"""
from src.application.dtos import (
    ChatMessageDTO,
    ChatRequestDTO,
    ChatResponseDTO,
    DocumentListResponseDTO,
    DocumentResponseDTO,
    GenerateReportRequestDTO,
    LoginRequestDTO,
    RefreshTokenRequestDTO,
    RegisterRequestDTO,
    RegisterResponseDTO,
    ReportResponseDTO,
    TokenResponseDTO,
    UploadDocumentRequestDTO,
)
from src.application.ports import IJwtTokenService, IPasswordService
from src.application.use_cases import (
    ChatUseCase,
    DeleteDocumentUseCase,
    GenerateReportUseCase,
    ListDocumentsUseCase,
    LoginUserUseCase,
    LogoutUserUseCase,
    RefreshTokenUseCase,
    RegisterUserUseCase,
    UploadDocumentUseCase,
)

__all__ = [
    # DTOs
    "RegisterRequestDTO", "RegisterResponseDTO", "LoginRequestDTO",
    "TokenResponseDTO", "RefreshTokenRequestDTO",
    "UploadDocumentRequestDTO", "DocumentResponseDTO", "DocumentListResponseDTO",
    "ChatMessageDTO", "ChatRequestDTO", "ChatResponseDTO",
    "GenerateReportRequestDTO", "ReportResponseDTO",
    # Ports
    "IPasswordService", "IJwtTokenService",
    # Use cases
    "RegisterUserUseCase", "LoginUserUseCase", "RefreshTokenUseCase", "LogoutUserUseCase",
    "UploadDocumentUseCase", "ListDocumentsUseCase", "DeleteDocumentUseCase",
    "ChatUseCase", "GenerateReportUseCase",
]
