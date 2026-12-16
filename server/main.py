from sqlalchemy import select
from seed_categories import INITIAL_CATEGORIES

from contextlib import asynccontextmanager
import logging

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from slowapi import _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded

from server.core.rate_limiter import limiter
from run import create_ai_models

from server.api.routes import (
    auth,
    categories,
    chat,
    documents,
    health,
)
from server.core.config import settings
from server.core.exceptions import AppException
from server.database.connection import Base, engine, SessionLocal


from server.models.admin import Admin
from server.models.category import Category
from server.models.document import Document
from server.models.agent_conversation import (
    AgentConversation,
    AgentMessage,
)
from server.api.routes.agent import router as agent_router
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    

    logger.info("Starting %s...", settings.APP_NAME)

    
    
    settings.UPLOAD_DIR.mkdir(
        parents=True,
        exist_ok=True,
    )

    
    embed_model, llm = create_ai_models()

    app.state.embed_model = embed_model
    app.state.llm = llm

    
    Base.metadata.create_all(bind=engine)
    with SessionLocal() as db:
        for category_data in INITIAL_CATEGORIES:
            existing = db.scalar(
                select(Category).where(
                    Category.slug == category_data["slug"]
                )
            )

            if existing is None:
                db.add(
                    Category(
                        **category_data,
                        is_active=True,
                    )
                )

        db.commit()
    if settings.DEMO_MODE:
        from server.services.demo_seed_service import (
            initialize_demo_knowledge_base,
        )

        with SessionLocal() as db:
            initialize_demo_knowledge_base(
               db=db,
               embed_model=embed_model,
        )
    logger.info("Application startup completed.")

    yield

    
    app.state.embed_model = None
    app.state.llm = None

    logger.info("Application shutdown completed.")


app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description=(
        "An AI-powered knowledge hub for the "
        "ASTU Excellence Club."
    ),
    debug=settings.DEBUG,
    lifespan=lifespan,
)

app.state.limiter = limiter
app.add_exception_handler(
    RateLimitExceeded,
    _rate_limit_exceeded_handler,
)

@app.exception_handler(AppException)
async def handle_application_exception(
    request: Request,
    error: AppException,
):
    

    return JSONResponse(
        status_code=error.status_code,
        content={
            "error": {
                "code": error.error_code,
                "message": error.message,
            }
        },
    )



app.include_router(
    health.router,
    prefix=settings.API_PREFIX,
)

app.include_router(
    auth.router,
    prefix=settings.API_PREFIX,
)

app.include_router(
    categories.router,
    prefix=settings.API_PREFIX,
)

app.include_router(
    documents.router,
    prefix=settings.API_PREFIX,
)

app.include_router(
    chat.router,
    prefix=settings.API_PREFIX,
)
app.include_router(agent_router)


@app.get("/", tags=["Root"])
def root():
    return {
        "name": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "message": "Welcome to the ASTU Excellence Club Knowledge Hub API.",
        "docs": "/docs",
    }
