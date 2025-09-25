from pydantic_settings import BaseSettings
from typing import Optional, List
import secrets


class Settings(BaseSettings):
    # API
    API_V1_STR: str = "/api/v1"
    SECRET_KEY: str = secrets.token_urlsafe(32)
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    REFRESH_TOKEN_EXPIRE_MINUTES: int = 60 * 24 * 7  # 7 days
    ALGORITHM: str = "HS256"
    
    # Database
    DATABASE_URL: str = "postgresql://isp_user:isp_password@localhost/isp_db"
    
    # Redis
    REDIS_URL: str = "redis://localhost:6379"
    
    # Email
    SMTP_TLS: bool = True
    SMTP_PORT: Optional[int] = 587
    SMTP_HOST: Optional[str] = None
    SMTP_USER: Optional[str] = None
    SMTP_PASSWORD: Optional[str] = None
    EMAILS_FROM_EMAIL: Optional[str] = None
    EMAILS_FROM_NAME: Optional[str] = "Ibni Wali ISP"
    
    # Application
    PROJECT_NAME: str = "Ibni Wali ISP Management System"
    DEBUG: bool = False
    
    # MikroTik
    MIKROTIK_DEFAULT_TIMEOUT: int = 10
    
    # Billing
    BILLING_CURRENCY: str = "USD"
    BILLING_TIMEZONE: str = "UTC"
    LATE_FEE_PERCENTAGE: float = 5.0
    GRACE_PERIOD_DAYS: int = 7
    
    # Security
    BACKEND_CORS_ORIGINS: List[str] = ["http://localhost:3000", "http://localhost:5173"]
    
    class Config:
        env_file = ".env"


settings = Settings()