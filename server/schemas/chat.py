
from pydantic import BaseModel, ConfigDict, Field


class ChatRequest(BaseModel):
    """Validate student questions."""

    model_config = ConfigDict(extra="forbid")

    question: str = Field(
        min_length=1,
        max_length=2000,
    )

    conversation_id: str | None = Field(
        default=None,
        min_length=1,
        max_length=100,
    )


class SourceCitation(BaseModel):
    """Represent a source supporting an AI answer."""

    document_id: int
    document_title: str
    filename: str
    page_number: int | None = None
    relevance_score: float | None = None


class ChatResponse(BaseModel):
    """Return an AI-generated answer with its sources."""

    answer: str

    sources: list[SourceCitation] = Field(
        default_factory=list,
    )

    has_evidence: bool

    conversation_id: str | None = None
