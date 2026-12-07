
from datetime import datetime

from pydantic import BaseModel, ConfigDict, EmailStr, Field


class AdminLogin(BaseModel):
    """Validate administrator login credentials."""

    model_config = ConfigDict(extra="forbid")

    email: EmailStr
    password: str = Field(
        min_length=8,
        max_length=128,
    )


class AdminCreate(BaseModel):
    """Validate data for controlled administrator creation."""

    model_config = ConfigDict(extra="forbid")

    email: EmailStr
    password: str = Field(
        min_length=12,
        max_length=128,
    )


class AdminResponse(BaseModel):
    """Public administrator information."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    email: EmailStr
    is_active: bool
    created_at: datetime


class Token(BaseModel):
    """JWT access-token response."""

    access_token: str
    token_type: str = "bearer"


class TokenData(BaseModel):
    """Decoded JWT payload."""

    sub: str | None = None
