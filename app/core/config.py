# 16/12/2025 AAT review by APN
# 16/12/2025 APN review by AAT : ADDED S3 CONFIGS, FILE UPLOAD LIMITS , MIME TYPES
from typing import Optional
from pydantic_settings import BaseSettings
from pydantic import ConfigDict, field_validator
from functools import lru_cache


class Settings(BaseSettings):
    """Application settings loaded from environment variables"""
    
    app_name: str = "QuikESG API"
    database_url: str
    
    # JWT Configuration
    secret_key: str
    jwt_algorithm: str = "HS256"
    access_token_expire_minutes: int = 360  # 6 hours
    
    # SMTP Configuration for emails
    smtp_host: str
    smtp_port: int = 587
    smtp_user: str
    smtp_pass: str
    from_email: str
    
    # OTP Configuration
    otp_expiry_minutes: int = 30
    
    # Frontend URL
    frontend_url: str

    # AWS S3 Configuration
    aws_access_key_id: str
    aws_secret_access_key: str
    aws_region: str
    s3_bucket_name: str
    s3_base_path: str
    
    # File Upload Limits
    max_file_size_bytes: int = 5 * 1024 * 1024  # 5 MB
    max_pasted_text_chars: int = 6000
    max_display_filename_length: int = 40
    max_files_per_user: int = 20 
    
    # Allowed MIME types (whitelist)
    allowed_mime_types: list = [
    # Documents
    "application/pdf",  # .pdf
    "application/vnd.openxmlformats-officedocument.wordprocessingml.document",  # .docx
    # Text
    "text/plain",       # .txt
    "text/html",        # .html, .htm
    "text/markdown",    # .md, .markdown
    ]
    
    # Pydantic v2 configuration
    model_config = ConfigDict(
        env_file=".env",
        case_sensitive=False,
        extra='allow'
    )
    
    @field_validator('database_url')
    @classmethod
    def validate_async_database_url(cls, v: str) -> str:
        """
        Ensure database URL uses async driver.
        
        Converts postgresql:// to postgresql+asyncpg:// if needed.
        """
        if v.startswith("postgresql://"):
            v = v.replace("postgresql://", "postgresql+asyncpg://", 1)
        
        if not v.startswith("postgresql+asyncpg://"):
            raise ValueError(
                "Database URL must use async driver: postgresql+asyncpg://\n"
                f"Got: {v[:30]}..."
            )
        
        return v


@lru_cache()
def get_settings() -> Settings:
    return Settings()


settings = get_settings()