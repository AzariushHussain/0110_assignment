from functools import lru_cache
from pathlib import Path
from secrets import token_urlsafe

from pydantic import Field, SecretStr, field_validator, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=Path(__file__).resolve().parents[3] / ".env",
        extra="ignore",
        env_ignore_empty=True,
    )

    app_name: str = "My FastAPI App"
    app_env: str = "development"
    app_version: str = "0.1.0"
    database_url: str = ""
    access_token_minutes: int = Field(default=15, gt=0)
    refresh_token_days: int = Field(default=7, gt=0)
    jwt_secret: SecretStr = Field(default_factory=lambda: SecretStr(token_urlsafe(32)), min_length=32)

    @field_validator("database_url")
    @classmethod
    def validate_database_url(cls, url: str) -> str:
        url = url.strip()
        if not url:
            raise ValueError("DATABASE_URL is required. Add it to backend/.env or export it in your shell.")
        if url.startswith(("postgres://", "postgresql://")):
            return "postgresql+psycopg://" + url.split("://", 1)[1]
        return url

    @property
    def is_production(self) -> bool:
        return self.app_env == "production"

    @model_validator(mode="after")
    def check_secret(self):
        if self.is_production and "jwt_secret" not in self.model_fields_set:
            raise ValueError("JWT_SECRET is required in production")
        return self


@lru_cache
def get_settings() -> Settings:
    return Settings()
