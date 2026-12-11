from pathlib import Path
from functools import cache

from pydantic_settings import BaseSettings,SettingsConfigDict

BASE_DIR = Path(__file__).resolve().parent.parent

class Settings(BaseSettings):
    gemini_api_key:str
    chat_model:str="gemini-3.1-flash-lite"
    embedding_model:str="gemini-embedding-001"
    embedding_dimension:int=768
    database_url:str

    model_config = SettingsConfigDict(
      env_file=BASE_DIR / ".env",
      case_sensitive=False,
      extra="ignore"
      )


settings = Settings()