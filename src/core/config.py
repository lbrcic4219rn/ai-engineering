from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

# Project root (two levels up from src/core/config.py), so .env is found
# no matter which folder the app is started from. In Docker the keys come
# from docker-compose's env_file instead.
ROOT_DIR = Path(__file__).resolve().parents[2]


class Config(BaseSettings):
    OPENAI_API_KEY: str
    GROQ_API_KEY: str
    GOOGLE_API_KEY: str

    model_config = SettingsConfigDict(env_file=ROOT_DIR / ".env", extra="ignore")


config = Config()
