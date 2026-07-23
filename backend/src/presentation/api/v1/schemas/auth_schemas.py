"""
Auth Schemas — Pydantic v2 models for API request/response validation.
"""
from __future__ import annotations

from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, EmailStr, Field


class RegisterRequest(BaseModel):
    """Registration request payload."""
    email: EmailStr = Field(..., json_schema_extra={"example": "alice@example.com"})
    password: str = Field(..., min_length=8, json_schema_extra={"example": "SecurePass123!"})
    full_name: str = Field(..., min_length=1, max_length=100, json_schema_extra={"example": "Alice Smith"})


class UserResponse(BaseModel):
    """User response schema."""
    id: UUID
    email: str
    full_name: str
    is_active: bool
    created_at: datetime


class LoginRequest(BaseModel):
    """Login request payload."""
    email: EmailStr = Field(..., json_schema_extra={"example": "alice@example.com"})
    password: str = Field(..., json_schema_extra={"example": "SecurePass123!"})


class TokenResponse(BaseModel):
    """JWT Token response schema."""
    access_token: str
    refresh_token: str
    token_type: str = "bearer"


class RefreshTokenRequest(BaseModel):
    """Refresh token request payload."""
    refresh_token: str
