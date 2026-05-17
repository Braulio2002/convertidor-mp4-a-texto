import os
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    # Database
    DATABASE_URL: str = "sqlite:///./transcriber.db"

    # Broker
    REDIS_URL: str = "redis://localhost:6379/0"

    # API
    API_PORT: int = 8000
    ENVIRONMENT: str = "development"
    CORS_ORIGINS: str = "http://localhost:5173"

    # Storage
    MAX_UPLOAD_SIZE_MB: int = 5120
    STORAGE_BASE_PATH: str = "../storage"

    # Whisper AI
    WHISPER_DEVICE: str = "cpu"
    WHISPER_COMPUTE_TYPE: str = "int8"

    model_config = SettingsConfigDict(
        env_file=".env", env_file_encoding="cp1252", extra="ignore"
    )

    @property
    def is_sqlite(self) -> bool:
        return self.DATABASE_URL.startswith("sqlite")

    def get_uploads_path(self) -> str:
        path = os.path.join(self.STORAGE_BASE_PATH, "uploads")
        os.makedirs(path, exist_ok=True)
        return path

    def get_audio_path(self) -> str:
        path = os.path.join(self.STORAGE_BASE_PATH, "audio")
        os.makedirs(path, exist_ok=True)
        return path

    def get_exports_path(self) -> str:
        path = os.path.join(self.STORAGE_BASE_PATH, "exports")
        os.makedirs(path, exist_ok=True)
        return path


settings = Settings()
