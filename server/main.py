from sqlalchemy import select

from server.schemas.auth import AdminCreate
from server.services.auth_service import AuthService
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
         existing_admin = db.scalar(select(Admin).limit(1))

    if existing_admin is None:
        bootstrap_email = settings.ADMIN_BOOTSTRAP_EMAIL
        bootstrap_password = settings.ADMIN_BOOTSTRAP_PASSWORD

        if bool(bootstrap_email) != bool(bootstrap_password):
            raise RuntimeError(
                "Set both ADMIN_BOOTSTRAP_EMAIL and "
                "ADMIN_BOOTSTRAP_PASSWORD to create the first admin."
            )

        if bootstrap_email and bootstrap_password:
            AuthService(db).create_admin(
                AdminCreate(
                    email=bootstrap_email,
                    password=bootstrap_password.get_secret_value(),
                )
            )
            logger.info("Initial administrator account created.")
        else:
            logger.warning(
                "No administrator exists. Configure bootstrap credentials "
                "to create the initial administrator."
            )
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
