from functools import lru_cache
from pathlib import Path
from typing import List
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    APP_NAME: str = "JanSeva AI"
    APP_ENV: str = "development"
    TRUSTED_HOSTS: str = ""
    RENDER_EXTERNAL_HOSTNAME: str = ""
    SECRET_KEY: str = "janseva-dev-secret-change-in-production-2026"
    SESSION_COOKIE_NAME: str = "janseva_session"
    SESSION_COOKIE_SECURE: bool = False
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 720
    APP_VERSION: str = "6.0.0-rc2"

    BACKEND_PORT: int = 8060
    FRONTEND_PORT: int = 3060

    DATABASE_URL: str = "sqlite:///./data/janseva.db"
    CORS_ORIGINS: str = "http://localhost:3060,http://127.0.0.1:3060"

    OLLAMA_BASE_URL: str = "http://127.0.0.1:11434"
    OLLAMA_CHAT_MODEL: str = "qwen2.5:3b"
    OLLAMA_COMPLEX_MODEL: str = "qwen3:4b"
    OLLAMA_EMBED_MODEL: str = "nomic-embed-text:latest"
    OLLAMA_TIMEOUT_SECONDS: int = 45
    OLLAMA_ENABLED: bool = True

    # Provider-agnostic AI routing. Local Ollama is the zero-cost default;
    # any OpenAI-compatible hosted endpoint can be configured without code changes.
    AI_PROVIDER: str = "ollama"  # ollama | openai_compatible | deterministic
    HOSTED_AI_BASE_URL: str = ""
    HOSTED_AI_API_KEY: str = ""
    HOSTED_AI_MODEL: str = ""
    HOSTED_AI_TIMEOUT_SECONDS: int = 45

    DEMO_USER_EMAIL: str = "demo.citizen@janseva.example.org"
    DEMO_USER_PASSWORD: str = "DemoCitizen#2026"
    ADMIN_USER_EMAIL: str = "admin@janseva.example.org"
    ADMIN_USER_PASSWORD: str = "JanSevaAdmin#2026"

    UPLOAD_DIR: str = "./uploads"
    REPORT_DIR: str = "./reports"
    BACKUP_DIR: str = "./backups"
    VAULT_KEY_FILE: str = "./.vault_key"
    MAX_UPLOAD_MB: int = 10

    # Configurable object storage: local (default), database (portable), or s3 (optional boto3).
    STORAGE_BACKEND: str = "local"  # local | database | s3
    STORAGE_MAX_OBJECT_MB: int = 10
    S3_ENDPOINT_URL: str = ""
    S3_BUCKET: str = ""
    S3_REGION: str = ""
    S3_ACCESS_KEY_ID: str = ""
    S3_SECRET_ACCESS_KEY: str = ""

    MAX_TOOL_CALLS_PER_TURN: int = 4
    TOOL_TIMEOUT_SECONDS: int = 15

    # Phase 2 Feature Flags (real runtime effect)
    ENABLE_LIVE_RESEARCH: bool = True
    ENABLE_OCR: bool = True
    ENABLE_VOICE: bool = True
    ENABLE_DOCUMENT_VAULT: bool = True
    ENABLE_SOURCE_REFRESH: bool = False
    ENABLE_LOCAL_LLM: bool = True
    ENABLE_PUBLIC_DEMO: bool = True
    ENABLE_ADMIN: bool = True
    ENABLE_BACKGROUND_JOBS: bool = True

    # Rate Limiting
    RATE_LIMIT_AUTH_PER_MIN: int = 30
    RATE_LIMIT_AI_PER_MIN: int = 20
    RATE_LIMIT_TOOLS_PER_MIN: int = 30

    @property
    def cors_origins_list(self) -> List[str]:
        return [o.strip() for o in self.CORS_ORIGINS.split(",") if o.strip()]

    @property
    def upload_path(self) -> Path:
        p = Path(self.UPLOAD_DIR)
        p.mkdir(parents=True, exist_ok=True)
        return p

    @property
    def report_path(self) -> Path:
        p = Path(self.REPORT_DIR)
        p.mkdir(parents=True, exist_ok=True)
        return p

    @property
    def backup_path(self) -> Path:
        p = Path(self.BACKUP_DIR)
        p.mkdir(parents=True, exist_ok=True)
        return p

    @property
    def storage_path(self) -> Path:
        p = self.upload_path / "objects"
        p.mkdir(parents=True, exist_ok=True)
        return p


@lru_cache
def get_settings() -> Settings:
    return Settings()
