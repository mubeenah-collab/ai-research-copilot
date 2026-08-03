"""
Auth Router — Presentation Layer.

FastAPI APIRouter for Authentication & User Registration:
  - POST /auth/register
  - POST /auth/login
  - POST /auth/refresh
  - POST /auth/logout

Strictly delegates business logic to Application Use-Cases.
No business logic inside routes.
"""
from fastapi import APIRouter, Depends, HTTPException, Request, Response, status
from sqlalchemy.ext.asyncio import AsyncSession

from src.app import limiter

from src.application.dtos.auth_dtos import (
    LoginRequestDTO,
    RefreshTokenRequestDTO,
    RegisterRequestDTO,
)
from src.application.use_cases.auth.login_use_case import LoginUserUseCase
from src.application.use_cases.auth.logout_use_case import LogoutUserUseCase
from src.application.use_cases.auth.refresh_token_use_case import RefreshTokenUseCase
from src.application.use_cases.auth.register_use_case import RegisterUserUseCase
from src.domain.entities.user import User
from src.domain.errors.domain_error import DomainError
from src.presentation.api.v1.schemas.auth_schemas import (
    LoginRequest,
    RefreshTokenRequest,
    RegisterRequest,
    TokenResponse,
    UserResponse,
)
from src.presentation.dependencies.container import (
    get_current_user,
    get_db,
    get_password_service,
    get_session_repository,
    get_token_service,
    get_user_repository,
)

router = APIRouter(prefix="/auth", tags=["Authentication"])


@router.post(
    "/register",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Register a new user account",
)
async def register(
    req: RegisterRequest,
    db: AsyncSession = Depends(get_db),
) -> UserResponse:
    """Register a new user."""
    user_repo = get_user_repository(db)
    password_service = get_password_service()
    use_case = RegisterUserUseCase(user_repo, password_service)

    try:
        res = await use_case.execute(
            RegisterRequestDTO(
                email=req.email,
                password=req.password,
                full_name=req.full_name,
            )
        )
        return UserResponse(
            id=res.user_id,
            email=res.email,
            full_name=res.full_name,
            is_active=True,
            created_at=res.created_at,
        )
    except DomainError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(exc),
        ) from exc


@router.post(
    "/login",
    response_model=TokenResponse,
    summary="Authenticate and receive JWT access & refresh tokens",
)
@limiter.limit("10/minute")
async def login(
    request: Request,
    req: LoginRequest,
    db: AsyncSession = Depends(get_db),
) -> TokenResponse:
    """Login and receive JWT tokens."""
    use_case = LoginUserUseCase(
        user_repository=get_user_repository(db),
        session_repository=get_session_repository(db),
        password_service=get_password_service(),
        token_service=get_token_service(),
    )

    try:
        res = await use_case.execute(
            LoginRequestDTO(email=req.email, password=req.password)
        )
        return TokenResponse(
            access_token=res.access_token,
            refresh_token=res.refresh_token,
            token_type=res.token_type,
        )
    except DomainError as exc:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=str(exc),
        ) from exc


@router.post(
    "/refresh",
    response_model=TokenResponse,
    summary="Exchange a refresh token for a new access token",
)
async def refresh(
    req: RefreshTokenRequest,
    db: AsyncSession = Depends(get_db),
) -> TokenResponse:
    """Refresh JWT access token."""
    use_case = RefreshTokenUseCase(
        session_repository=get_session_repository(db),
        user_repository=get_user_repository(db),
        token_service=get_token_service(),
    )

    try:
        res = await use_case.execute(
            RefreshTokenRequestDTO(refresh_token=req.refresh_token)
        )
        return TokenResponse(
            access_token=res.access_token,
            refresh_token=res.refresh_token,
            token_type=res.token_type,
        )
    except DomainError as exc:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=str(exc),
        ) from exc


@router.post(
    "/logout",
    status_code=status.HTTP_204_NO_CONTENT,
    response_class=Response,
    response_model=None,
    summary="Logout user and revoke refresh session",
)
async def logout(
    req: RefreshTokenRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> None:
    """Revoke user session."""
    use_case = LogoutUserUseCase(session_repository=get_session_repository(db))
    await use_case.logout_single_session(req.refresh_token)
