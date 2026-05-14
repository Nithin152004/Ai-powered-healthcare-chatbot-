from functools import lru_cache
from typing import Optional

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    app_name: str = "MediAI Nexus API"
    secret_key: str = "change-me-in-production-use-openssl-rand-hex-32"
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 60 * 24

    database_url: str = "sqlite:///./mediai.db"

    openai_api_key: Optional[str] = None
    openai_model: str = "gpt-4o-mini"

    admin_bootstrap_email: Optional[str] = None

    fernet_key: Optional[str] = None

    ml_models_dir: str = "../ml/models"
    symptom_dataset_path: str = "../datasets/symptom_training.csv"


@lru_cache
def get_settings() -> Settings:
    return Settings()
