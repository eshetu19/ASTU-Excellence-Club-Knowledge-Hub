
from pydantic import BaseModel, Field, ConfigDict


class AgentChatRequest(BaseModel):
    question: str = Field(
        ...,
        min_length=1,
        max_length=2000,
        description="The student's question.",
    )

    conversation_id: str | None = Field(
        default=None,
        description="Existing conversation UUID. Omit to start a new conversation.",
    )

    model_config = ConfigDict(
        str_strip_whitespace=True,
        extra="forbid",
    )


class AgentSource(BaseModel):
    document_id: int
    document_title: str
    category: str | None = None


class AgentChatResponse(BaseModel):
    answer: str
    sources: list[AgentSource] = Field(default_factory=list)
    has_evidence: bool
    conversation_id: str
