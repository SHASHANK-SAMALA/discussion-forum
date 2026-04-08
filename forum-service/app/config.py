
"""Application settings for forum-service."""

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file='.env', env_file_encoding='utf-8')

    ENVIRONMENT: str = 'development'
    DATABASE_URL: str
    AUTH_SERVICE_URL: str
    REDIS_URL: str
    SECRET_KEY: str

    UPLOAD_DIR: str = 'uploads'
    MAX_IMAGE_MB: int = 50
    MAX_VIDEO_MB: int = 50

    INTERNAL_SERVICE_KEY: str


settings = Settings()
