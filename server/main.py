
from contextlib import asynccontextmanager
import logging

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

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
from server.database.connection import Base, engine

# Import models so SQLAlchemy registers their tables
# before create_all() executes.
from server.models.admin import Admin
from server.models.category import Category
from server.models.document import Document


logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Initialize shared application resources at startup
    and release references during shutdown.
    """

    logger.info("Starting %s...", settings.APP_NAME)

    # Ensure the storage directory exists before SQLite
    # creates its database file.
    settings.UPLOAD_DIR.mkdir(
        parents=True,
        exist_ok=True,
    )

    # Initialize shared Gemini models.
    embed_model, llm = create_ai_models()

    app.state.embed_model = embed_model
    app.state.llm = llm

    # Create database tables that do not already exist.
    Base.metadata.create_all(bind=engine)

    logger.info("Application startup completed.")

    yield

    # Release application references during shutdown.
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


# ---------------------------------------------------------
# Global application exception handling
# ---------------------------------------------------------

@app.exception_handler(AppException)
async def handle_application_exception(
    request: Request,
    error: AppException,
):
    """
    Convert application exceptions into consistent
    JSON error responses.
    """

    return JSONResponse(
        status_code=error.status_code,
        content={
            "error": {
                "code": error.error_code,
                "message": error.message,
            }
        },
    )


# ---------------------------------------------------------
# API router registration
# ---------------------------------------------------------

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


# ---------------------------------------------------------
# Root endpoint
# ---------------------------------------------------------

@app.get("/", tags=["Root"])
def root():
    return {
        "name": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "message": "Welcome to the ASTU Excellence Club Knowledge Hub API.",
        "docs": "/docs",
    }
