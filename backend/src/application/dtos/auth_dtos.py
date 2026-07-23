"""
Auth Data Transfer Objects — Application Layer.

Input/Output DTOs for authentication use-cases.

Design rules:
  - Pure dataclasses or Pydantic models.
  - Decouples domain entities from presentation/API serialization.
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from uuid import UUID


@dataclass(frozen=True)
class RegisterRequestDTO:
    """Input payload for user registration."""
    email: str
    password: str
    full_name: str


@dataclass(frozen=True)
class RegisterResponseDTO:
    """Output payload after user registration."""
    user_id: UUID
    email: str
    full_name: str
    created_at: datetime


@dataclass(frozen=True)
class LoginRequestDTO:
    """Input payload for user login."""
    email: str
    password: str


@dataclass(frozen=True)
class TokenResponseDTO:
    """Output payload containing JWT access and refresh tokens."""
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    expires_in: int = 1800  # 30 minutes in seconds


@dataclass(frozen=True)
class RefreshTokenRequestDTO:
    """Input payload for token refresh."""
    refresh_token: str
