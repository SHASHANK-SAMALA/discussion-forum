
"""Application settings for auth-service."""

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    project_name: str = "Auth Service"
    environment: str = "development"

    database_url: str = "postgresql+asyncpg://auth_user:auth_pass@auth-db:5432/auth_db"

    secret_key: str = "change-me"
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 30
    refresh_token_expire_days: int = 7

    admin_email: str = "admin@example.com"
    admin_username: str = "admin"
    admin_password: str = "admin123"

    internal_service_key: str = "internal-service-key-change-me"


settings = Settings()
