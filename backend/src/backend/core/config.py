from pydantic_settings import BaseSettings, SettingsConfigDict
from functools import lru_cache

class Settings(BaseSettings):
    app_name: str = "My FastAPI App"
    app_env: str = "development"
    app_version: str = "0.1.0"

    @property
    def is_production(self) -> bool:
        return self.app_env == "production"

@lru_cache()
def get_settings() -> Settings:
    return Settings()