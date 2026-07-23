"""
RefreshTokenUseCase — Application Layer.

Orchestrates JWT access token renewal via refresh token:
  1. Validate refresh token structure and signature via IJwtTokenService.
  2. Find active Session in ISessionRepository by refresh token string.
  3. Validate Session state (is_valid(), not revoked, not expired).
  4. Retrieve user entity from IUserRepository.
  5. Issue new access token.
  6. Return TokenResponseDTO.
"""
from __future__ import annotations

from src.application.dtos.auth_dtos import RefreshTokenRequestDTO, TokenResponseDTO
from src.application.ports.i_security_services import IJwtTokenService
from src.domain.errors.unauthorized_error import UnauthorizedError
from src.domain.repositories.i_session_repository import ISessionRepository
from src.domain.repositories.i_user_repository import IUserRepository


class RefreshTokenUseCase:
    """Use-case for exchanging a valid refresh token for a new access token."""

    def __init__(
        self,
        session_repository: ISessionRepository,
        user_repository: IUserRepository,
        token_service: IJwtTokenService,
    ) -> None:
        self._session_repo = session_repository
        self._user_repo = user_repository
        self._token_service = token_service

    async def execute(self, dto: RefreshTokenRequestDTO) -> TokenResponseDTO:
        """Execute token refresh.

        Args:
            dto: RefreshTokenRequestDTO payload.

        Returns:
            TokenResponseDTO with fresh access_token.

        Raises:
            UnauthorizedError: If refresh token is invalid, revoked, or expired.
        """
        # 1. Decode token to verify signature & expiration
        payload = self._token_service.decode_token(dto.refresh_token)

        if payload.get("type") != "refresh":
            raise UnauthorizedError("Token is not a valid refresh token.")

        # 2. Retrieve session from repository
        session = await self._session_repo.get_by_refresh_token(dto.refresh_token)
        if not session or not session.is_valid():
            raise UnauthorizedError("Refresh token has been revoked or expired.")

        # 3. Retrieve user entity
        user = await self._user_repo.get_by_id(session.user_id)
        if not user or not user.is_active:
            raise UnauthorizedError("User account is inactive or no longer exists.")

        # 4. Create new access token
        new_access_token = self._token_service.create_access_token(
            user_id=user.id,
            email=user.email_str,
        )

        return TokenResponseDTO(
            access_token=new_access_token,
            refresh_token=dto.refresh_token,
            token_type="bearer",
        )
