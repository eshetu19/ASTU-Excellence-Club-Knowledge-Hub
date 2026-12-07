
from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker

from server.core.config import settings


# SQLite-specific connection configuration
connect_args = {}

if settings.DATABASE_URL.startswith("sqlite"):
    connect_args = {"check_same_thread": False}


# Database engine
engine = create_engine(
    settings.DATABASE_URL,
    connect_args=connect_args,
    echo=settings.DEBUG,
)


# Session factory
SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine,
)


# Shared base class for database models
Base = declarative_base()


def get_db():
    """
    Provide a database session for a request.

    The session is automatically closed
    after the request finishes.
    """

    db = SessionLocal()

    try:
        yield db
    finally:
        db.close()
