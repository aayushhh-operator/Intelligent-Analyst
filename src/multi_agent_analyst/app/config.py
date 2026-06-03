from __future__ import annotations

from functools import lru_cache

from dotenv import load_dotenv
from pydantic import BaseModel, Field


class Settings(BaseModel):
    app_env: str = Field(default="development")
    log_level: str = Field(default="INFO")
    groq_api_key: str = Field(default="")
    groq_model: str = Field(default="openai/gpt-oss-120b")


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    load_dotenv()
    return Settings(
        app_env=_getenv("APP_ENV", "development"),
        log_level=_getenv("LOG_LEVEL", "INFO"),
        groq_api_key=_getenv("GROQ_API_KEY", ""),
        groq_model=_getenv("GROQ_MODEL", "openai/gpt-oss-120b"),
    )


def _getenv(key: str, default: str) -> str:
    import os

    return os.getenv(key, default)
