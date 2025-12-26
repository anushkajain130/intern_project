# 16/12/2025 AAT review by APN
# 19/12/2025 AAT review by APN - added email,password,firstname and lastname validators in user schema

from typing import Optional
from pydantic import BaseModel, EmailStr, Field, field_validator


def email_normalizer(cls, v):
    """
    Email validator
    """
    if v is None:
        return v

    if not isinstance(v, str):
        raise ValueError("Invalid email or password")

    # Reject ANY whitespace characters - throws error, doesn't trim
    if any(char.isspace() for char in v):
        raise ValueError("Invalid email or password")

    return v.lower()



def password_validator(cls, v):
    """
    Password validator
    """
    if v is None:
        return v

    if not isinstance(v, str):
        raise ValueError("Invalid email or password")

    if any(char.isspace() for char in v):
        raise ValueError("Invalid email or password")

    return v


# ==================== Request Schemas ====================

class UserCreate(BaseModel):
    """Schema for user registration"""
    email: EmailStr
    password: str = Field(min_length=8, max_length=100)
    first_name: str = Field(min_length=1, max_length=50)
    last_name: str = Field(min_length=1, max_length=50)
    
    @field_validator('email', mode='before')
    @classmethod
    def normalize_email(cls, v):
        return email_normalizer(cls, v)
    
    @field_validator('password', mode='before')
    @classmethod
    def validate_password(cls, v):
        return password_validator(cls, v)
    
    @field_validator('first_name', 'last_name', mode='before')
    @classmethod
    def normalize_names(cls, v):
        if v is None:
            return v
        if not isinstance(v, str):
            raise ValueError("Name must be a string")
        return v.strip()


class UserUpdate(BaseModel):
    """Schema for updating user profile"""
    first_name: Optional[str] = Field(default=None, max_length=50)
    last_name: Optional[str] = Field(default=None, max_length=50)
    profile_picture: Optional[str] = None
    
    class Config:
        # Allow partial updates
        extra = "ignore"


class LoginRequest(BaseModel):
    """Schema for login credentials"""
    email: EmailStr
    password: str
    
    @field_validator('email', mode='before')
    @classmethod
    def normalize_email(cls, v):
        return email_normalizer(cls, v)
    
    @field_validator('password', mode='before')
    @classmethod
    def validate_password(cls, v):
        return password_validator(cls, v)


class ForgotPasswordRequest(BaseModel):
    """Schema for password reset request"""
    email: EmailStr
    
    @field_validator('email', mode='before')
    @classmethod
    def normalize_email(cls, v):
        return email_normalizer(cls, v)


class ResetPasswordWithTokenRequest(BaseModel):
    """Schema for resetting password with token from email link"""
    token: str
    new_password: str = Field(min_length=8, max_length=100)
    
    @field_validator('new_password', mode='before')
    @classmethod
    def validate_password(cls, v):
        return password_validator(cls, v)


class VerifyEmailRequest(BaseModel):
    """Schema for email verification"""
    token: str


class ResendVerificationRequest(BaseModel):
    """Schema for resending verification email"""
    email: EmailStr
    
    @field_validator('email', mode='before')
    @classmethod
    def normalize_email(cls, v):
        return email_normalizer(cls, v)


# ==================== Response Schemas ====================

class UserRead(BaseModel):
    """Schema for user data in responses"""
    userId: str
    email: str
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    is_google_auth: bool
    google_id: Optional[str] = None
    profile_picture: Optional[str] = None
    email_verified: bool
    is_active: bool
    created_at: int
    updated_at: int
    
    class Config:
        from_attributes = True


class TokenResponse(BaseModel):
    """Schema for authentication token response"""
    access_token: Optional[str] = None
    token_type: str = "bearer"
    user: UserRead
    is_merged: bool = False
    is_new_signup: bool = False
    requires_verification: bool = False


class MessageResponse(BaseModel):
    """Generic message response"""
    message: str


class VerificationResponse(BaseModel):
    """Response after email verification"""
    message: str
    email_verified: bool
    user: UserRead