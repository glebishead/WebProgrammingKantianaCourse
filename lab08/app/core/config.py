from pydantic_settings import BaseSettings
from typing import Optional

class Settings(BaseSettings):
    app_name: str = "Lab 8 Security"
    app_version: str = "1.0.0"
    debug: bool = True
    
    database_url: str = "sqlite:///./app.db"
    
    secret_key: str = "super-secret-key-change-in-production"
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 30
    
    cors_origins: str = "http://localhost,http://localhost:8080,https://localhost"
    
    class Config:
        env_file = ".env"

settings = Settings()