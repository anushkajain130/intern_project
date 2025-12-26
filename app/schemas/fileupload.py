# 16/12/2025: APN reviewed by: ANK
from pydantic import BaseModel, Field, field_validator


class FileUploadResponse(BaseModel):
    """Response for single file upload"""
    fileId: str
    userId: str
    original_filename: str
    file_size_bytes: int
    mime_type: str
    is_virtual_file: bool
    upload_status: str
    created_at: int
    
    class Config:
        from_attributes = True


class PastedTextRequest(BaseModel):
    """Request for pasted text"""
    text_content: str = Field(..., min_length=1, max_length=50_000)
    
    @field_validator('text_content')
    @classmethod
    def validate_text_length(cls, v: str) -> str:
        if len(v) == 0:
            raise ValueError("Text content cannot be empty")
        if len(v) > 50_000:
            raise ValueError("Text exceeds maximum allowed length of 50,000 characters")
        return v


class FileListResponse(BaseModel):
    """Response for listing user files"""
    files: list[FileUploadResponse]
    total_count: int


class FileDeleteResponse(BaseModel):
    """Response for file deletion"""
    message: str
    fileId: str

