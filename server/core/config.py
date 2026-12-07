
from pathlib import Path

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict



PROJECT_ROOT = Path(__file__).resolve().parents[2]


class Settings(BaseSettings):
    """Central application configuration."""

    model_config = SettingsConfigDict(
        env_file=PROJECT_ROOT / ".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    
    APP_NAME: str = "ASTU Excellence Club Knowledge Hub"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = False

   
    API_PREFIX: str = "/api"

    
    DATABASE_URL: str = "sqlite:///./storage/knowledge_hub.db"

    
    SECRET_KEY: str = Field(
        default="",
        min_length=32,
    )
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60

   
    UPLOAD_DIR: Path = PROJECT_ROOT / "storage" / "uploads"
    VECTOR_STORE_DIR: Path = PROJECT_ROOT / "storage" / "vector_index"

    
    MAX_UPLOAD_SIZE_MB: int = 10
    ALLOWED_FILE_EXTENSIONS: list[str] = [".pdf", ".txt"]


settings = Settings()
