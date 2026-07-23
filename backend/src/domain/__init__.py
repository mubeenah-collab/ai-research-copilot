"""Domain Layer — top-level public API.

The Domain Layer is the innermost layer of the Clean Architecture.
It has zero dependencies on any other layer or external library.

Sub-packages:
  entities/      — Rich domain objects with business behaviour
  value_objects/ — Immutable, self-validating types
  repositories/  — Abstract persistence contracts (ABCs)
  services/      — Abstract AI service contracts (ABCs)
  errors/        — Domain-specific exception hierarchy

Import pattern (preferred):
    from src.domain.entities import User, Document
    from src.domain.value_objects import Email, DocumentType
    from src.domain.repositories import IUserRepository
    from src.domain.services import ILLMService
    from src.domain.errors import NotFoundError
"""
from src.domain.entities import (
    Chunk,
    Conversation,
    Document,
    Message,
    Report,
    Session,
    Source,
    User,
)
from src.domain.errors.domain_error import DomainError
from src.domain.errors.not_found_error import NotFoundError
from src.domain.errors.unauthorized_error import UnauthorizedError
from src.domain.errors.validation_error import DomainValidationError
from src.domain.repositories import (
    IChunkRepository,
    IConversationRepository,
    IDocumentRepository,
    IMessageRepository,
    IReportRepository,
    ISessionRepository,
    IUserRepository,
    IVectorRepository,
    RetrievedChunk,
)
from src.domain.services import IEmbeddingService, ILLMService, IVisionService
from src.domain.value_objects import DocumentStatus, DocumentType, Email, MessageRole

__all__ = [
    # Entities
    "User", "Document", "Chunk", "Conversation", "Message", "Source", "Report", "Session",
    # Value Objects
    "Email", "DocumentType", "DocumentStatus", "MessageRole",
    # Repository interfaces
    "IUserRepository", "IDocumentRepository", "IChunkRepository",
    "IConversationRepository", "IMessageRepository", "IReportRepository",
    "ISessionRepository", "IVectorRepository", "RetrievedChunk",
    # Service interfaces
    "ILLMService", "IVisionService", "IEmbeddingService",
    # Errors
    "DomainError", "NotFoundError", "DomainValidationError", "UnauthorizedError",
]
