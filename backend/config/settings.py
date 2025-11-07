"""
Application configuration settings
"""

from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    # Application settings
    APP_NAME: str = "InsightEdge Finance"
    VERSION: str = "1.0.0"
    ENVIRONMENT: str = "development"
    DEBUG: bool = True
    
    # API settings
    API_V1_STR: str = "/api/v1"
    SECRET_KEY: str = "your-secret-key-change-in-production"
    
    # Database settings
    DATABASE_URL: str = "postgresql://username:password@localhost:5432/insightedge_finance"
    
    # Elasticsearch settings
    ELASTICSEARCH_URL: str = "http://localhost:9200"
    ELASTICSEARCH_INDEX: str = "financial_news"
    
    # Redis settings for caching and queues
    REDIS_URL: str = "redis://localhost:6379/0"
    
    # External API keys
    NEWSAPI_KEY: Optional[str] = None
    PLAID_CLIENT_ID: Optional[str] = None
    PLAID_SECRET_KEY: Optional[str] = None
    PLAID_ENV: str = "sandbox"  # sandbox, development, production
    YFINANCE_API_KEY: Optional[str] = None
    
    # Hugging Face settings
    HUGGING_FACE_TOKEN: Optional[str] = None
    
    # Email settings for notifications
    SMTP_HOST: Optional[str] = None
    SMTP_PORT: int = 587
    SMTP_USERNAME: Optional[str] = None
    SMTP_PASSWORD: Optional[str] = None
    SMTP_TLS: bool = True
    
    # Slack integration
    SLACK_WEBHOOK_URL: Optional[str] = None
    SLACK_BOT_TOKEN: Optional[str] = None
    
    # Alert thresholds
    FRAUD_AMOUNT_THRESHOLD: float = 500.0
    ANOMALY_SENSITIVITY: float = 2.0  # Standard deviations
    
    class Config:
        env_file = ".env"
        case_sensitive = True


settings = Settings()