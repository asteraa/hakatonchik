import os
from typing import Optional
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    # Database settings
    database_url: str = "postgresql://keykeeper:keykeeper123@localhost:5432/keykeeper"
    
    # OpenBao settings
    openbao_url: str = "http://localhost:8200"
    openbao_token: str = "dev-token-123"
    
    # JWT settings
    jwt_secret: str = "your-super-secret-jwt-key-change-in-production"
    jwt_algorithm: str = "HS256"
    jwt_expire_minutes: int = 30
    
    # Email settings
    smtp_host: str = "smtp.gmail.com"
    smtp_port: int = 587
    smtp_user: str = ""
    smtp_password: str = ""
    
    # Redis settings
    redis_url: str = "redis://localhost:6379"
    
    # Application settings
    app_name: str = "KeyKeeper API"
    debug: bool = True
    cors_origins: list = ["http://localhost:3000", "http://localhost:8080"]
    
    class Config:
        env_file = ".env"

settings = Settings()

