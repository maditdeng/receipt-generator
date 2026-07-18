from pydantic_settings import BaseSettings
from typing import Optional

class Settings(BaseSettings):
    APP_NAME: str = "ReceiptAI Engine Backend"
    API_V1_STR: str = "/api/v1"
    
    # AI API Configuration
    AI_API_URL: str = "https://api.openai.com/v1/chat/completions"
    AI_API_KEY: Optional[str] = "mock-key-for-local-development"
    
    # Cloud Storage Configuration ("gcp" or "aws")
    CLOUD_PROVIDER: str = "gcp"
    STORAGE_BUCKET_NAME: str = "receipt-ai-artifacts-bucket"
    
    # Rate Limiting: 60 requests per minute
    RATE_LIMIT_LIMIT: int = 60
    RATE_LIMIT_WINDOW_SECONDS: int = 60
    
    # Target execution time (ms)
    TARGET_DEADLINE_MS: int = 1500

    class Config:
        env_file = ".env"

settings = Settings()
