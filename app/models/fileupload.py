# 16/12/2025: APN reviewed by: ANK
from time import time
from typing import Optional, TYPE_CHECKING
from sqlmodel import SQLModel, Field, Relationship, Column, Index, String

if TYPE_CHECKING:
    from app.models.user import User


class UserFile(SQLModel, table=True):
    __tablename__ = "userfiles"
    __table_args__ = (
        Index('idx_userfiles_userid', 'userId'),
        Index('idx_userfiles_storagepath', 'storage_path'),
    )

    # --- Primary Key ---
    fileId: str = Field(primary_key=True, index=True)
    
    # Foreign Key linking to the User
    userId: str = Field(foreign_key="users.userId", index=True)
    
    # CRITICAL: The unique key used to locate the file in S3/GCS.
    # We use a unique, non-colliding key (e.g., user_id/file_id.ext)
    storage_path: str = Field(sa_column=Column(String(255), unique=True)) 

    # Stores the FULL, original filename
    original_filename: str = Field(sa_column=Column(String)) 
    
    # Size in bytes for validation checks (5MB limit, zero-byte check)
    file_size_bytes: int 
    
    # MIME type of the file for unsupported type checks
    mime_type: str = Field(sa_column=Column(String(100)))
    
    # Flag to distinguish uploaded files from pasted text
    is_virtual_file: bool = Field(default=False)
    
    # Status of the upload/processing (e.g., 'SUCCESS', 'FAILED', 'REMOVED')
    upload_status: str = Field(default='SUCCESS', sa_column=Column(String(20))) 

    # Metadata 
    created_at: int = Field(default_factory=lambda: int(time()))
    updated_at: int = Field(default_factory=lambda: int(time()))
    
    # Relationship to User 
    user: Optional["User"] = Relationship(back_populates="files")