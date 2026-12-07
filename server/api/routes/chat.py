
from fastapi import APIRouter, Depends, HTTPException, Request, status
from sqlalchemy.orm import Session

from server.database.connection import get_db
from server.schemas.chat import ChatRequest, ChatResponse
from server.services.chat_service import ChatService


router = APIRouter(
    prefix="/chat",
    tags=["Chat"],
)


def get_chat_service(
    request: Request,
    db: Session = Depends(get_db),
) -> ChatService:
    """
    Create ChatService using the shared AI models
    initialized during application startup.
    """

    embed_model = getattr(
        request.app.state,
        "embed_model",
        None,
    )

    llm = getattr(
        request.app.state,
        "llm",
        None,
    )

    if embed_model is None or llm is None:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="The AI assistant is currently unavailable.",
        )

    return ChatService(
        db=db,
        embed_model=embed_model,
        llm=llm,
    )


ChatServiceDependency = Depends(get_chat_service)


@router.post(
    "/",
    response_model=ChatResponse,
)
def ask_question(
    request_data: ChatRequest,
    service: ChatService = ChatServiceDependency,
):
    """
    Answer a student's question using approved
    ASTU Excellence Club knowledge.
    """

    return service.ask_question(request_data)
