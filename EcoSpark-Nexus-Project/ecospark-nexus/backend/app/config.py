from pydantic_settings import BaseSettings, SettingsConfigDict
from pathlib import Path

class Settings(BaseSettings):
    app_name: str = "EcoSpark Nexus API"
    secret_key: str = "CHANGE-ME-before-deployment-use-a-long-random-secret"
    database_url: str = "sqlite:///./ecospark.db"
    upload_dir: str = "./uploads"
    max_upload_mb: int = 15
    cors_origins: str = "http://localhost:5173"
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    @property
    def upload_path(self) -> Path:
        path = Path(self.upload_dir)
        path.mkdir(parents=True, exist_ok=True)
        return path

settings = Settings()
