# 16/12/2025: APN reviewed by: ANK
from fastapi import APIRouter, Depends, UploadFile, File, status
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List

from app.db.session import get_db
from app.core.dependencies import get_current_user_id
from app.services.fileupload_service import FileUploadService
from app.schemas.fileupload import (
    FileUploadResponse,
    PastedTextRequest,
    FileListResponse,
    FileDeleteResponse
)

router = APIRouter(prefix="/files", tags=["File Upload"])

# upload a single file 
@router.post(
    "/upload",
    response_model=FileUploadResponse,
    status_code=status.HTTP_201_CREATED
)
async def upload_file(
    file: UploadFile = File(...),
    user_id: str = Depends(get_current_user_id),
    session: AsyncSession = Depends(get_db)
):
    """Upload a single file (max 5 MB)."""
    service = FileUploadService(session)
    uploaded_file = await service.upload_single_file(user_id, file)
    
    return FileUploadResponse(
        fileId=uploaded_file.fileId,
        userId=uploaded_file.userId,
        original_filename=uploaded_file.original_filename,
        file_size_bytes=uploaded_file.file_size_bytes,
        mime_type=uploaded_file.mime_type,
        is_virtual_file=uploaded_file.is_virtual_file,
        upload_status=uploaded_file.upload_status,
        created_at=uploaded_file.created_at
    )

# text converted to a .txt file and upload
@router.post(
    "/upload/text",
    response_model=FileUploadResponse,
    status_code=status.HTTP_201_CREATED
)
async def upload_pasted_text(
    data: PastedTextRequest,
    user_id: str = Depends(get_current_user_id),
    session: AsyncSession = Depends(get_db)
):
    """Upload pasted text as virtual file."""
    service = FileUploadService(session)
    uploaded_file = await service.upload_pasted_text(user_id, data.text_content)
    
    return FileUploadResponse(
        fileId=uploaded_file.fileId,
        userId=uploaded_file.userId,
        original_filename=uploaded_file.original_filename,
        file_size_bytes=uploaded_file.file_size_bytes,
        mime_type=uploaded_file.mime_type,
        is_virtual_file=uploaded_file.is_virtual_file,
        upload_status=uploaded_file.upload_status,
        created_at=uploaded_file.created_at
    )

# list all the uploaded documents by the authenticated user 
@router.get("/list", response_model=FileListResponse)
async def list_user_files(
    user_id: str = Depends(get_current_user_id),
    session: AsyncSession = Depends(get_db)
):
    """Get all files uploaded by the current user."""
    service = FileUploadService(session)
    files = await service.get_user_files(user_id)
    
    file_responses = [
        FileUploadResponse(
            fileId=f.fileId,
            userId=f.userId,
            original_filename=f.original_filename,
            file_size_bytes=f.file_size_bytes,
            mime_type=f.mime_type,
            is_virtual_file=f.is_virtual_file,
            upload_status=f.upload_status,
            created_at=f.created_at
        )
        for f in files
    ]
    
    return FileListResponse(files=file_responses, total_count=len(file_responses))

# delete file from s3 and mark file as removed in DB
@router.delete("/{file_id}", response_model=FileDeleteResponse)
async def delete_file(
    file_id: str,
    user_id: str = Depends(get_current_user_id),
    session: AsyncSession = Depends(get_db)
):
    """Delete a file."""
    service = FileUploadService(session)
    await service.delete_file(file_id, user_id)
    
    return FileDeleteResponse(
        message="File deleted successfully",
        fileId=file_id
    )