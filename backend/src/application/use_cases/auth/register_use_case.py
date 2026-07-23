"""
RegisterUserUseCase — Application Layer.

Orchestrates user registration business logic:
  1. Check if email already exists in IUserRepository.
  2. Hash password using IPasswordService.
  3. Create User domain entity (enforces name & email domain rules).
  4. Persist User via IUserRepository.
  5. Return RegisterResponseDTO.
"""
from __future__ import annotations

from src.application.dtos.auth_dtos import RegisterRequestDTO, RegisterResponseDTO
from src.application.ports.i_security_services import IPasswordService
from src.domain.entities.user import User
from src.domain.errors.validation_error import DomainValidationError
from src.domain.repositories.i_user_repository import IUserRepository


class RegisterUserUseCase:
    """Use-case for registering a new user."""

    def __init__(
        self,
        user_repository: IUserRepository,
        password_service: IPasswordService,
    ) -> None:
        self._user_repo = user_repository
        self._password_service = password_service

    async def execute(self, dto: RegisterRequestDTO) -> RegisterResponseDTO:
        """Execute user registration flow.

        Args:
            dto: RegisterRequestDTO payload.

        Returns:
            RegisterResponseDTO with created user info.

        Raises:
            DomainValidationError: If email is already registered or inputs fail validation.
        """
        # 1. Check duplicate email
        email_exists = await self._user_repo.exists_by_email(dto.email)
        if email_exists:
            raise DomainValidationError(
                f"A user with email '{dto.email}' is already registered."
            )

        # 2. Hash password
        hashed_password = self._password_service.hash_password(dto.password)

        # 3. Create User entity (performs Email VO validation & name cleaning)
        user = User.create(
            email=dto.email,
            hashed_password=hashed_password,
            full_name=dto.full_name,
        )

        # 4. Persist user entity
        saved_user = await self._user_repo.create(user)

        # 5. Return DTO
        return RegisterResponseDTO(
            user_id=saved_user.id,
            email=saved_user.email_str,
            full_name=saved_user.full_name,
            created_at=saved_user.created_at,
        )
