
from pathlib import Path
from typing import Literal

from pydantic import Field, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


PROJECT_ROOT = Path(__file__).resolve().parents[2]


class Settings(BaseSettings):

    model_config = SettingsConfigDict(
        env_file=PROJECT_ROOT / ".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
        validate_default=True,
    )

    APP_NAME: str = "ASTU Excellence Club Knowledge Hub"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = False
    DEMO_MODE: bool = False
    ADMIN_BOOTSTRAP_EMAIL: str | None = None
    ADMIN_BOOTSTRAP_PASSWORD: SecretStr | None = None
    API_PREFIX: str = "/api"
    BACKEND_API_URL: str = "http://127.0.0.1:8000"

    DATABASE_URL: str = "sqlite:///./storage/knowledge_hub.db"

    SECRET_KEY: str = Field(
        default="",
        min_length=32,
    )
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60

    AI_PROVIDER: Literal["google_genai"] = "google_genai"
    GOOGLE_API_KEY: SecretStr | None = None
    AI_MODEL: str = "gemini-3.5-flash-lite"
    EMBEDDING_MODEL: str = "gemini-embedding-001"

    UPLOAD_DIR: Path = PROJECT_ROOT / "storage" / "uploads"
    VECTOR_STORE_DIR: Path = PROJECT_ROOT / "storage" / "vector_index"

    MAX_UPLOAD_SIZE_MB: int = 10
    ALLOWED_FILE_EXTENSIONS: list[str] = [".pdf", ".txt"]


settings = Settings()
