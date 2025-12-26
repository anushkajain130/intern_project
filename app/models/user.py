# 16/12/2025 AAT review by APN
# 16/12/2024 APN review by ANK : Added Relationship to other tables
from time import time
from typing import Optional, TYPE_CHECKING
from sqlmodel import SQLModel, Field, Relationship

if TYPE_CHECKING:
    from app.models.onboarding import CompanyBasics,ESGIntent,ESGMaturity
    from app.models.fileupload import UserFile 

class User(SQLModel, table=True):
    __tablename__ = "users"
    
    userId: str = Field(primary_key=True, index=True)
    email: str = Field(unique=True, index=True)
    password: Optional[str] = Field(default=None)
    is_google_auth: bool = Field(default=False)
    google_id: Optional[str] = Field(default=None, unique=True, index=True)
    profile_picture: Optional[str] = Field(default=None)
    email_verified: bool = Field(default=False)
    verification_token: Optional[str] = Field(default=None)
    verification_token_expires_at: Optional[int] = Field(default=None)
    first_name: Optional[str] = Field(default=None)
    last_name: Optional[str] = Field(default=None)
    is_active: bool = Field(default=True)
    password_reset_token: Optional[str] = Field(default=None)
    password_reset_token_expires_at: Optional[int] = Field(default=None)
    created_at: int = Field(default_factory=lambda: int(time()))
    updated_at: int = Field(default_factory=lambda: int(time()))

    # Relationship to other tables
    company_basics: Optional["CompanyBasics"] = Relationship(back_populates="user")
    esg_intent: Optional["ESGIntent"] = Relationship(back_populates="user")
    esg_maturity: Optional["ESGMaturity"] = Relationship(back_populates="user")
    files: Optional[list["UserFile"]] = Relationship(back_populates="user")