from pydantic_settings import BaseSettings
from pydantic import AnyHttpUrl
from typing import List

class Settings(BaseSettings):
    FRONTEND_ORIGINS: List[AnyHttpUrl] | List[str] = ["http://localhost:5173", "http://127.0.0.1:5173"]
    DATABASE_URL: str = "sqlite:///./licitaciones.db"
    class Config:
        env_file = ".env"

settings = Settings()
