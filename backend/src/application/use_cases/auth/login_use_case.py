"""
LoginUserUseCase — Application Layer.

Orchestrates user authentication flow:
  1. Find user by email in IUserRepository.
  2. Verify password using IPasswordService.
  3. Ensure user account is active.
  4. Issue JWT access token via IJwtTokenService.
  5. Issue JWT refresh token via IJwtTokenService.
  6. Persist Session entity in ISessionRepository.
  7. Return TokenResponseDTO.
"""
from __future__ import annotations

from src.application.dtos.auth_dtos import LoginRequestDTO, TokenResponseDTO
from src.application.ports.i_security_services import (
    IJwtTokenService,
    IPasswordService,
)
from src.domain.entities.session import Session
from src.domain.errors.unauthorized_error import UnauthorizedError
from src.domain.repositories.i_session_repository import ISessionRepository
from src.domain.repositories.i_user_repository import IUserRepository


class LoginUserUseCase:
    """Use-case for authenticating a user and issuing JWT tokens."""

    def __init__(
        self,
        user_repository: IUserRepository,
        session_repository: ISessionRepository,
        password_service: IPasswordService,
        token_service: IJwtTokenService,
    ) -> None:
        self._user_repo = user_repository
        self._session_repo = session_repository
        self._password_service = password_service
        self._token_service = token_service

    async def execute(self, dto: LoginRequestDTO) -> TokenResponseDTO:
        """Execute user login flow.

        Args:
            dto: LoginRequestDTO payload.

        Returns:
            TokenResponseDTO containing access and refresh tokens.

        Raises:
            UnauthorizedError: If credentials are invalid or user is inactive.
        """
        # 1. Retrieve user by email
        user = await self._user_repo.get_by_email(dto.email)
        if not user:
            raise UnauthorizedError("Invalid email or password.")

        # 2. Verify password
        password_valid = self._password_service.verify_password(
            dto.password, user.hashed_password
        )
        if not password_valid:
            raise UnauthorizedError("Invalid email or password.")

        # 3. Verify user active status
        if not user.is_active:
            raise UnauthorizedError("User account is deactivated.")

        # 4. Generate JWT Access Token
        access_token = self._token_service.create_access_token(
            user_id=user.id,
            email=user.email_str,
        )

        # 5. Generate JWT Refresh Token
        refresh_token, expires_at = self._token_service.create_refresh_token(
            user_id=user.id
        )

        # 6. Create and persist Session entity
        session = Session(
            id=user.id,  # session ID is generated automatically or passed
            user_id=user.id,
            refresh_token=refresh_token,
            expires_at=expires_at,
        )
        # Create Session using factory or direct construction
        session_entity = Session.create(
            user_id=user.id,
            refresh_token=refresh_token,
        )
        await self._session_repo.create(session_entity)

        # 7. Return TokenResponseDTO
        return TokenResponseDTO(
            access_token=access_token,
            refresh_token=refresh_token,
            token_type="bearer",
        )
