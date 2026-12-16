
from datetime import datetime

from pydantic import BaseModel, ConfigDict, EmailStr, Field


class AdminLogin(BaseModel):
    

    model_config = ConfigDict(extra="forbid")

    email: EmailStr
    password: str = Field(
        min_length=8,
        max_length=128,
    )


class AdminCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    email: EmailStr
    password: str = Field(
        min_length=12,
        max_length=128,
    )
    
class AdminRegistration(BaseModel):
    model_config = ConfigDict(extra="forbid")

    email: EmailStr
    password: str = Field(
        min_length=12,
        max_length=128,
    )
    invitation_code: str = Field(
        min_length=1,
        max_length=256,
    )


class AdminResponse(BaseModel):
    

    model_config = ConfigDict(from_attributes=True)

    id: int
    email: EmailStr
    is_active: bool
    created_at: datetime


class Token(BaseModel):
    

    access_token: str
    token_type: str = "bearer"


class TokenData(BaseModel):
    

    sub: str | None = None
