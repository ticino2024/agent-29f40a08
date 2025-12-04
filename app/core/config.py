"""Environment-aware configuration for the Kanban AI agent backend."""

from functools import lru_cache
from pathlib import Path
from typing import Literal, Optional

from pydantic import Field, computed_field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Central application settings loaded from environment variables."""

    model_config = SettingsConfigDict(
        env_file=".env", env_file_encoding="utf-8", extra="ignore"
    )

    app_name: str = "Kanban Intelligence Platform"
    environment: Literal["local", "development", "staging", "production"] = "local"
    api_v1_prefix: str = "/api/v1"
    log_level: str = "INFO"

    secret_key: str = Field(default="0" * 32, min_length=32)
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 60

    database_url: str = Field(
        default="postgresql+asyncpg://postgres:postgres@db:5432/kanban",
        description="Async SQLAlchemy connection string",
    )
    sync_database_url_override: Optional[str] = None

    llm_provider: Literal["openai", "anthropic"] = "openai"
    openai_api_key: Optional[str] = None
    anthropic_api_key: Optional[str] = None
    llm_model: str = Field(default="gpt-4o-mini")
    anthropic_model: str = Field(default="claude-3-5-sonnet-20240620")
    streaming_enabled: bool = True

    embedding_model: str = "text-embedding-3-large"
    vector_store_path: Path = Path("./storage/vectorstore")
    chroma_collection: str = "kanban-knowledge"
    rag_source_dir: Path = Path("./knowledge_base")

    notification_channel_capacity: int = 100
    analytics_window_days: int = 30

    cors_allow_origins: list[str] = ["*"]

    @computed_field  # type: ignore[misc]
    @property
    def sync_database_url(self) -> str:
        """Provide a sync-safe database URL for tooling and tests."""
        if self.sync_database_url_override:
            return self.sync_database_url_override
        return self.database_url.replace("+asyncpg", "")


@lru_cache
def get_settings() -> Settings:
    """Cache settings instance for reuse across the application."""
    return Settings()
