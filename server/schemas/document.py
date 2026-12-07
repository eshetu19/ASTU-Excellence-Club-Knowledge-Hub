
from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class DocumentCreate(BaseModel):
    """Validate administrator-supplied document metadata."""

    model_config = ConfigDict(extra="forbid")

    title: str = Field(
        min_length=2,
        max_length=255,
    )

    category_id: int = Field(gt=0)

    visibility: Literal["private", "public"] = "private"


class DocumentUpdate(BaseModel):
    """Validate permitted document metadata updates."""

    model_config = ConfigDict(extra="forbid")

    title: str | None = Field(
        default=None,
        min_length=2,
        max_length=255,
    )

    category_id: int | None = Field(
        default=None,
        gt=0,
    )

    visibility: Literal["private", "public"] | None = None


class DocumentResponse(BaseModel):
    """Document information returned by the API."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    original_filename: str
    file_type: str
    file_size: int
    category_id: int
    admin_id: int

    visibility: str
    verification_status: str
    approved_for_public: bool

    processing_status: str
    processing_error: str | None

    created_at: datetime
    updated_at: datetime


class DocumentListResponse(BaseModel):
    """Paginated document listing."""

    items: list[DocumentResponse]
    total: int = Field(ge=0)
    page: int = Field(ge=1)
    page_size: int = Field(ge=1)
    total_pages: int = Field(ge=0)
