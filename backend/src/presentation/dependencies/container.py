"""
Presentation Dependencies — FastAPI Dependency Injection Container.

Provides injectable AsyncSession, Repositories, Security Services,
AI Services, Orchestrators, and Use-Cases for API routers.
"""
from __future__ import annotations

from typing import AsyncGenerator

from fastapi import Depends, Header, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.ext.asyncio import AsyncSession

from src.application.ports.i_security_services import IJwtTokenService, IPasswordService
from src.application.use_cases.ai.chat_use_case import ChatUseCase
from src.application.use_cases.ai.generate_report_use_case import GenerateReportUseCase
from src.application.use_cases.auth.login_use_case import LoginUserUseCase
from src.application.use_cases.auth.logout_use_case import LogoutUserUseCase
from src.application.use_cases.auth.refresh_token_use_case import RefreshTokenUseCase
from src.application.use_cases.auth.register_use_case import RegisterUserUseCase
from src.application.use_cases.document.list_documents_use_case import (
    DeleteDocumentUseCase,
    ListDocumentsUseCase,
)
from src.application.use_cases.document.upload_document_use_case import (
    UploadDocumentUseCase,
)
from src.domain.entities.user import User
from src.domain.errors.unauthorized_error import UnauthorizedError
from src.domain.repositories.i_chunk_repository import IChunkRepository
from src.domain.repositories.i_conversation_repository import IConversationRepository
from src.domain.repositories.i_document_repository import IDocumentRepository
from src.domain.repositories.i_message_repository import IMessageRepository
from src.domain.repositories.i_report_repository import IReportRepository
from src.domain.repositories.i_session_repository import ISessionRepository
from src.domain.repositories.i_user_repository import IUserRepository
from src.domain.repositories.i_vector_repository import IVectorRepository
from src.domain.services.i_embedding_service import IEmbeddingService
from src.domain.services.i_llm_service import ILLMService
from src.domain.services.i_vision_service import IVisionService
from src.infrastructure.ai.agents.crew_orchestrator import ReportCrewOrchestrator
from src.infrastructure.ai.embeddings.gemini_embedding_service import GeminiEmbeddingService
from src.infrastructure.ai.llm.gemini_llm_service import GeminiLLMService
from src.infrastructure.ai.orchestration.multimodal_orchestrator import (
    MultimodalOrchestrator,
)
from src.infrastructure.ai.rag.rag_chain import RAGChain
from src.infrastructure.ai.vlm.gemini_vision_service import GeminiVisionService
from src.infrastructure.auth.bcrypt_password_service import BcryptPasswordService
from src.infrastructure.auth.jwt_token_service import JwtTokenService
from src.config.database_config import get_db_session
from src.infrastructure.database.repositories import (
    SQLAlchemyChunkRepository,
    SQLAlchemyConversationRepository,
    SQLAlchemyDocumentRepository,
    SQLAlchemyMessageRepository,
    SQLAlchemyReportRepository,
    SQLAlchemySessionRepository,
    SQLAlchemyUserRepository,
)
from src.infrastructure.vector_store.chroma_vector_repository import (
    ChromaVectorRepository,
)

security_bearer = HTTPBearer(auto_error=False)


# ── Database Session ──────────────────────────────────────────────────────────

async def get_db() -> AsyncGenerator[AsyncSession, None]:
    """Provide AsyncSession dependency for API routes."""
    async for session in get_db_session():
        yield session


# ── Security Services ─────────────────────────────────────────────────────────

def get_password_service() -> IPasswordService:
    return BcryptPasswordService()


def get_token_service() -> IJwtTokenService:
    return JwtTokenService()


# ── Repositories ──────────────────────────────────────────────────────────────

def get_user_repository(db: AsyncSession = Depends(get_db)) -> IUserRepository:
    return SQLAlchemyUserRepository(db)


def get_document_repository(db: AsyncSession = Depends(get_db)) -> IDocumentRepository:
    return SQLAlchemyDocumentRepository(db)


def get_chunk_repository(db: AsyncSession = Depends(get_db)) -> IChunkRepository:
    return SQLAlchemyChunkRepository(db)


def get_conversation_repository(db: AsyncSession = Depends(get_db)) -> IConversationRepository:
    return SQLAlchemyConversationRepository(db)


def get_message_repository(db: AsyncSession = Depends(get_db)) -> IMessageRepository:
    return SQLAlchemyMessageRepository(db)


def get_report_repository(db: AsyncSession = Depends(get_db)) -> IReportRepository:
    return SQLAlchemyReportRepository(db)


def get_session_repository(db: AsyncSession = Depends(get_db)) -> ISessionRepository:
    return SQLAlchemySessionRepository(db)


def get_vector_repository() -> IVectorRepository:
    return ChromaVectorRepository()


# ── AI Services ───────────────────────────────────────────────────────────────

def get_llm_service() -> ILLMService:
    return GeminiLLMService()


def get_vision_service() -> IVisionService:
    return GeminiVisionService()


def get_embedding_service() -> IEmbeddingService:
    return GeminiEmbeddingService()


def get_rag_chain(
    llm: ILLMService = Depends(get_llm_service),
    embedding: IEmbeddingService = Depends(get_embedding_service),
    vector_repo: IVectorRepository = Depends(get_vector_repository),
    chunk_repo: IChunkRepository = Depends(get_chunk_repository),
    vision: IVisionService = Depends(get_vision_service),
) -> RAGChain:
    return RAGChain(
        llm_service=llm,
        embedding_service=embedding,
        vector_repository=vector_repo,
        chunk_repository=chunk_repo,
        vision_service=vision,
    )


def create_rag_chain(
    db: AsyncSession | None = None,
) -> RAGChain:
    """Create a RAGChain instance programmatically for background workers."""
    from src.infrastructure.database.repositories.sqlalchemy_chunk_repository import (
        SQLAlchemyChunkRepository,
    )
    chunk_repo = SQLAlchemyChunkRepository(db) if db is not None else get_chunk_repository()
    return RAGChain(
        llm_service=get_llm_service(),
        embedding_service=get_embedding_service(),
        vector_repository=get_vector_repository(),
        chunk_repository=chunk_repo,
        vision_service=get_vision_service(),
    )


def get_multimodal_orchestrator(
    rag_chain: RAGChain = Depends(get_rag_chain),
    vision: IVisionService = Depends(get_vision_service),
    llm: ILLMService = Depends(get_llm_service),
) -> MultimodalOrchestrator:
    return MultimodalOrchestrator(
        rag_chain=rag_chain,
        vision_service=vision,
        llm_service=llm,
    )


def get_crew_orchestrator(
    llm: ILLMService = Depends(get_llm_service),
) -> ReportCrewOrchestrator:
    return ReportCrewOrchestrator(llm_service=llm)


# ── Current User Authentication ───────────────────────────────────────────────

async def get_current_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(security_bearer),
    token_service: IJwtTokenService = Depends(get_token_service),
    user_repo: IUserRepository = Depends(get_user_repository),
) -> User:
    """Validate Bearer token and return current User entity."""
    if not credentials or not credentials.credentials:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication credentials were not provided.",
            headers={"WWW-Authenticate": "Bearer"},
        )

    try:
        user_id = token_service.get_user_id_from_token(credentials.credentials)
    except UnauthorizedError as exc:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=str(exc),
            headers={"WWW-Authenticate": "Bearer"},
        ) from exc

    user = await user_repo.get_by_id(user_id)
    if not user or not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User account is inactive or no longer exists.",
            headers={"WWW-Authenticate": "Bearer"},
        )

    return user
