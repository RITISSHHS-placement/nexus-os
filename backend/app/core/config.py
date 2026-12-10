"""Application configuration via environment variables."""
import json
from pydantic_settings import BaseSettings
from functools import lru_cache


class Settings(BaseSettings):
    APP_NAME: str = "NEXUS OS"
    APP_ENV: str = "development"
    DEBUG: bool = True

    # Database
    DATABASE_URL: str = "postgresql+asyncpg://nexus:nexus_secret@localhost:5432/nexus_os"
    DATABASE_SYNC_URL: str = "postgresql://nexus:nexus_secret@localhost:5432/nexus_os"

    # Redis
    REDIS_URL: str = "redis://localhost:6379/0"

    # JWT
    JWT_SECRET: str = "nexus-os-dev-secret-change-in-production"
    JWT_ALGORITHM: str = "HS256"
    JWT_EXPIRATION_MINUTES: int = 60

    # LLM
    LLM_API_KEY: str = ""
    LLM_MODEL: str = "gpt-4o"
    EMBEDDING_MODEL: str = "text-embedding-3-small"

    # GitHub
    GITHUB_APP_ID: str = ""
    GITHUB_PRIVATE_KEY: str = ""
    GITHUB_WEBHOOK_SECRET: str = ""

    # MCP
    MCP_SERVER_URL: str = "http://localhost:8001"

    # Observability
    OTEL_EXPORTER_OTLP_ENDPOINT: str = "http://localhost:4317"

    # CORS
    CORS_ORIGINS: list[str] = ["*"]

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        extra = "ignore"

    def model_post_init(self, __context) -> None:
        """Parse CORS_ORIGINS from JSON string if needed."""
        if isinstance(self.CORS_ORIGINS, str):
            raw = self.CORS_ORIGINS
            try:
                object.__setattr__(self, 'CORS_ORIGINS', json.loads(raw))
            except (json.JSONDecodeError, TypeError):
                object.__setattr__(self, 'CORS_ORIGINS', [o.strip().strip('\"') for o in raw.strip('[]').split(',')])

    # Approval
    AUTO_APPROVE_LOW_RISK: bool = True
    APPROVAL_TIMEOUT_HOURS: int = 24


@lru_cache()
def get_settings() -> Settings:
    return Settings()
