from functools import lru_cache

from pydantic import AnyUrl, Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "Practic API (FastAPI)"
    environment: str = "development"

    port: int = 3000

    database_url: AnyUrl = Field(validation_alias="DATABASE_URL")

    # Map to existing Node env vars via validation_alias so JWT_SECRET is read
    jwt_secret_key: str = Field(validation_alias="JWT_SECRET")
    jwt_algorithm: str = "HS256"
    jwt_expires_in: str = Field(default="7d", validation_alias="JWT_EXPIRES_IN")

    cors_origins: list[str] = ["*"]

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        env_prefix="",
    )


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    return Settings()

