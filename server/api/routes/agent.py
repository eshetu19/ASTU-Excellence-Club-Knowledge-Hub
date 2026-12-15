
import logging

from fastapi import APIRouter, Depends, HTTPException, Request, status
from google.genai.errors import APIError
from sqlalchemy.orm import Session

from server.core.exceptions import AppException
from server.database.connection import get_db
from server.schemas.agent import AgentChatRequest, AgentChatResponse
from server.services.agent_service import AgentService


logger = logging.getLogger(__name__)


router = APIRouter(
    prefix="/api/agent",
    tags=["AI Agent"],
)


def get_agent_service(
    request: Request,
    db: Session = Depends(get_db),
) -> AgentService:
    embed_model = getattr(request.app.state, "embed_model", None)
    llm = getattr(request.app.state, "llm", None)

    if embed_model is None or llm is None:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="AI services are currently unavailable.",
        )

    return AgentService(
        db=db,
        embed_model=embed_model,
        llm=llm,
    )


@router.post(
    "/chat/",
    response_model=AgentChatResponse,
)
async def chat_with_agent(
    payload: AgentChatRequest,
    agent: AgentService = Depends(get_agent_service),
):
    try:
        result = await agent.ask(
            question=payload.question,
            conversation_id=payload.conversation_id,
        )

        return AgentChatResponse(**result)

    except LookupError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Conversation not found.",
        )

    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(exc),
        )

    except AppException as exc:
        if exc.status_code >= 500:
            logger.error(
                "Agent application error (%s): %s",
                exc.error_code,
                exc.message,
            )
        else:
            logger.warning(
                "Agent request rejected (%s): %s",
                exc.error_code,
                exc.message,
            )

        raise HTTPException(
            status_code=exc.status_code,
            detail=exc.message,
        )

    except APIError as exc:
        if exc.code in (429, 503):
            logger.warning(
                "Agent AI provider temporarily unavailable (HTTP %s).",
                exc.code,
            )

            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail=(
                    "The AI assistant is temporarily unavailable. "
                    "Please try again later."
                ),
            )

        logger.exception(
            "Agent AI provider request failed (HTTP %s).",
            exc.code,
        )

        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail=(
                "The AI provider could not complete your request. "
                "Please try again later."
            ),
        )

    except Exception:
        logger.exception(
            "Unexpected error while processing agent chat request."
        )

        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="The AI assistant could not process your request.",
        )
