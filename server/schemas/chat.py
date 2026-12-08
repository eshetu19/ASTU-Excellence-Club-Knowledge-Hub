
from pydantic import BaseModel, ConfigDict, Field


class ChatRequest(BaseModel):
    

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
    

    document_id: int
    document_title: str
    filename: str
    page_number: int | None = None
    relevance_score: float | None = None


class ChatResponse(BaseModel):
    

    answer: str

    sources: list[SourceCitation] = Field(
        default_factory=list,
    )

    has_evidence: bool

    conversation_id: str | None = None
