# 16/12/2025: APN reviewed by: ANK
from time import time
from datetime import date
from typing import Optional, TYPE_CHECKING
from sqlmodel import SQLModel, Field, Relationship, Column, Index, String

if TYPE_CHECKING:
    from app.models.user import User


class CompanyBasics(SQLModel, table=True):
    __tablename__ = "companybasics"
    __table_args__ = (
        Index('idx_companybasics_userid', 'userId'),
        Index('idx_companybasics_id', 'companyBasicsId'),
    )
    
    # Primary Key
    companyBasicsId: str = Field(primary_key=True, index=True)
    # Unique FK to ensure a 1-to-1 relationship with the User
    userId: str = Field(foreign_key="users.userId", unique=True, index=True)
    
    # Fields - Form data
    company_name: str = Field(index=True)
    industry: str = Field(sa_column=Column(String))
    headquarters_location: str = Field(sa_column=Column(String))
    employee_count: str = Field(sa_column=Column(String))
    user_role_title: str = Field(sa_column=Column(String))
    reporting_period_starts_from: date

    # Metadata
    created_at: int = Field(default_factory=lambda: int(time()))
    updated_at: int = Field(default_factory=lambda: int(time()))
    
    # Relationship to other tables
    user: Optional["User"] = Relationship(back_populates="company_basics")


class ESGIntent(SQLModel, table=True):
    __tablename__ = "esgintent"
    __table_args__ = (
        Index('idx_esgintent_userid', 'userId'),
        Index('idx_esgintent_id', 'esgIntentId'),
    )
    
    # Primary Key
    esgIntentId: str = Field(primary_key=True, index=True)
    # Unique FK to ensure a 1-to-1 relationship with the User
    userId: str = Field(foreign_key="users.userId", unique=True, index=True)
    
    # Fields
    primary_driver: str = Field(sa_column=Column(String))
    primary_driver_detail: Optional[str] = Field(default=None, max_length=100)
    desired_outcome: str = Field(max_length=100)
    
    # Metadata
    created_at: int = Field(default_factory=lambda: int(time()))
    updated_at: int = Field(default_factory=lambda: int(time()))
    
    # Relationship to User
    user: Optional["User"] = Relationship(back_populates="esg_intent")


class ESGMaturity(SQLModel, table=True):
    __tablename__ = "esgmaturity"
    __table_args__ = (
        Index('idx_esgmaturity_userid', 'userId'),
        Index('idx_esgmaturity_id', 'esgMaturityId'),
    )
    
    # Primary Key
    esgMaturityId: str = Field(primary_key=True, index=True)
    # Unique FK to ensure a 1-to-1 relationship with the User
    userId: str = Field(foreign_key="users.userId", unique=True, index=True)
    
    # Fields
    has_published_reports: str = Field(sa_column=Column(String))
    tracks_esg_data: str = Field(sa_column=Column(String))
    responsible_person_type: str = Field(sa_column=Column(String))
    program_maturity_rating: str = Field(sa_column=Column(String))
    
    # Metadata
    created_at: int = Field(default_factory=lambda: int(time()))
    updated_at: int = Field(default_factory=lambda: int(time()))
    
    # Relationship to User
    user: Optional["User"] = Relationship(back_populates="esg_maturity")

