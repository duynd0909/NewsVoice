"""
Configuration settings for NewsVoice backend
"""
from pydantic_settings import BaseSettings
from typing import List


class Settings(BaseSettings):
    """Application settings"""
    
    # API Settings
    API_V1_STR: str = "/api/v1"
    SECRET_KEY: str = "your-secret-key-change-in-production"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24  # 24 hours
    
    # Database
    DATABASE_URL: str = "postgresql://newsvoice:newsvoice@localhost/newsvoice"
    
    # Redis
    REDIS_URL: str = "redis://localhost:6379/0"
    
    # CORS
    CORS_ORIGINS: List[str] = ["http://localhost:3000", "http://localhost:5173"]
    
    # OpenAI Settings
    OPENAI_API_KEY: str = ""
    OPENAI_MODEL: str = "gpt-4-turbo-preview"
    
    # TTS Settings
    TTS_PROVIDER: str = "openai"  # openai, elevenlabs, aws_polly
    ELEVENLABS_API_KEY: str = ""
    AWS_ACCESS_KEY_ID: str = ""
    AWS_SECRET_ACCESS_KEY: str = ""
    AWS_REGION: str = "us-east-1"
    
    # Storage
    STORAGE_TYPE: str = "local"  # local, s3, gcs
    STORAGE_PATH: str = "./storage"
    AWS_S3_BUCKET: str = ""
    
    # Scraper Settings
    SCRAPER_INTERVAL_HOURS: int = 1
    DEFAULT_NEWS_SOURCES: List[str] = [
        "https://www.reuters.com",
        "https://www.bbc.com/news",
        "https://www.theguardian.com/international"
    ]
    
    class Config:
        env_file = ".env"
        case_sensitive = True


settings = Settings()

