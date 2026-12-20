from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    app_name: str = "ATSChecker"
    app_env: str = "development"
    api_v1_prefix: str = "/api/v1"
    max_upload_size_mb: int = Field(default=8, ge=1, le=50)
    cors_origins: list[str] = ["http://localhost:3000"]


settings = Settings()
