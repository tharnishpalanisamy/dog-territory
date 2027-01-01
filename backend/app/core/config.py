from pathlib import Path

from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict

# Points to the backend/ directory
BASE_DIR = Path(__file__).resolve().parents[2]
ENV_FILE = BASE_DIR / ".env"


class Settings(BaseSettings):
    # Database configuration
    DB_NAME: str
    DB_PASSWORD: str
    DB_HOST: str
    DB_PORT: int = 5432
    DB_USER: str

    # JWT configuration
    JWT_SECRET_KEY: str
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30

    REFRESH_TOKEN_EXPIRE_DAYS: int

    # refresh token cookie settings
    REFRESH_COOKIE_NAME: str = "refresh_token"

    # The refresh cookie must be sent to auth routes throughout the API.
    REFRESH_COOKIE_PATH: str = "/api/v1"

    COOKIE_SECURE: bool = True

    COOKIE_SAMESITE: str = "lax"

    CORS_ORIGINS: list[str] = ["http://localhost:5173", "http://127.0.0.1:5173"]
    SMTP_HOST: str | None = None
    SMTP_PORT: int = 587
    SMTP_USERNAME: str | None = None
    SMTP_PASSWORD: str | None = None
    SMTP_FROM_EMAIL: str | None = None
    SMTP_STARTTLS: bool = True
    PASSWORD_RESET_DEBUG_TOKEN: bool = False
    LOG_SQL: bool = False
    ENABLE_STARTUP_MIGRATIONS: bool = True

    # ai service
    AI_SERVICE_BASE_URL: str
    AI_SERVICE_TIMEOUT: float = 90.0
    AI_SERVICE_SECRET: SecretStr
    CHAT_HISTORY_LIMIT: int = 20

    model_config = SettingsConfigDict(
        env_file=ENV_FILE,
        env_file_encoding="utf-8",
        extra="ignore",
    )


setting = Settings()  # type: ignore[call-arg]
