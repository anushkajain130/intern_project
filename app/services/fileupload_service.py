# 16/12/2025: APN reviewed by: ANK
from datetime import datetime
from typing import List, Optional
from fastapi import HTTPException, UploadFile, status
from sqlalchemy.ext.asyncio import AsyncSession
import mimetypes

from app.models.fileupload import UserFile
from app.repositories.fileupload import FileRepository
from app.services.s3_service import S3Service
from app.services.special_services import allocate_id, waste_id
from app.core.config import get_settings
from app.services.logging import get_logger

settings = get_settings()
logger = get_logger("fileupload_service")


class FileUploadService:
    """High-level service for file upload operations with validation and orchestration"""

    def __init__(self, session: AsyncSession):
        self.session = session
        self.file_repo = FileRepository(session)
        self.s3_service = S3Service()

    @staticmethod
    async def validate_file_size(file_size: int) -> None:
        """
        Validate file size against maximum limit.
        
        Args:
            file_size: File size in bytes
        
        Raises:
            HTTPException: If file exceeds 5 MB limit
        """
        if file_size > settings.max_file_size_bytes:
            raise HTTPException(
                status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
                detail="This file is too large. Maximum allowed size is 5 MB."
            )

    @staticmethod
    async def validate_file_empty(file_size: int) -> None:
        """
        Validate file is not empty.
        
        Args:
            file_size: File size in bytes
        
        Raises:
            HTTPException: If file is empty
        """
        if file_size == 0:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="This file appears to be empty. Please upload a valid file."
            )

    @staticmethod
    async def validate_mime_type(mime_type: str) -> None:
        """
        Validate MIME type against whitelist.
        
        Args:
            mime_type: Detected MIME type
        
        Raises:
            HTTPException: If MIME type not allowed
        """
        if mime_type not in settings.allowed_mime_types:
            raise HTTPException(
                status_code=status.HTTP_415_UNSUPPORTED_MEDIA_TYPE,
                detail="This file type isn't supported. Please upload a valid document."
            )

    @staticmethod
    async def detect_mime_type(file_content: bytes, filename: str) -> str:
        """
        Detect MIME type from file content using content sniffing and extension.
        
        Args:
            file_content: File content as bytes
            filename: Original filename
        
        Returns:
            Detected MIME type
        """
        # Try to guess from filename first
        guessed_type, _ = mimetypes.guess_type(filename)
        print("guessedtype",guessed_type)
        
        # Check if the guessed type is one of the explicitly supported types
        supported_guesses = [
            'application/pdf', 
            'application/vnd.openxmlformats-officedocument.wordprocessingml.document', 
            'text/plain',
            'text/html', 
            'text/markdown',
        ]
        
        if guessed_type in supported_guesses:
            return guessed_type

        # Fallback: Content-based detection using file signatures
        if len(file_content) >= 4:
            # PDF signature
            if file_content.startswith(b'%PDF'):
                return 'application/pdf'
            
            # ZIP-based formats (DOCX only)
            if file_content.startswith(b'PK\x03\x04'):
                # Check for DOCX
                if b'word/' in file_content[:1000]:
                    return 'application/vnd.openxmlformats-officedocument.wordprocessingml.document'
                
            # Plain text, HTML, or Markdown check
            try:
                # Attempt to decode a small portion as UTF-8
                decoded_content = file_content[:1024].decode('utf-8')

                # Check for HTML signature
                if decoded_content.strip().lower().startswith('<!doctype html') or decoded_content.strip().lower().startswith('<html'):
                    return 'text/html'
                
                # Check extension for MD and TXT, otherwise assume text/plain
                filename_lower = filename.lower()
                if filename_lower.endswith('.md') or filename_lower.endswith('.markdown'):
                     return 'text/markdown'
                
                # Default for text content (includes TXT)
                return 'text/plain' 
            except UnicodeDecodeError:
                # Not plain text
                pass
        
        # Final fallback based on extension (Only for supported types)
        extension_map = {
            '.pdf': 'application/pdf',
            '.docx': 'application/vnd.openxmlformats-officedocument.wordprocessingml.document',
            '.txt': 'text/plain',
            '.html': 'text/html',
            '.htm': 'text/html',
            '.md': 'text/markdown',
            '.markdown': 'text/markdown',
        }
        
        ext = filename.lower().rsplit('.', 1)[-1] if '.' in filename else ''
        return extension_map.get(f'.{ext}', 'application/octet-stream')
    
    async def validate_user_file_limit(self, user_id: str, files_to_upload: int = 1) -> None:
        """
        Validate user hasn't exceeded file upload limit.
        
        Args:
            user_id: User ID
            files_to_upload: Number of files being uploaded in this batch
        
        Raises:
            HTTPException: If user would exceed 20 file limit
        """
        current_count = await self.file_repo.count_user_files(user_id)
        remaining = settings.max_files_per_user - current_count
        
        if current_count + files_to_upload > settings.max_files_per_user:
            if remaining == 0:
                detail = "Maximum upload limit reached. Please delete some files to upload more."
            else:
                detail = f"You can only upload {remaining} more file{'s' if remaining != 1 else ''}."
            
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=detail
            )

    async def upload_single_file(
        self,
        user_id: str,
        file: UploadFile
    ) -> UserFile:
        """
        Upload a single file with full validation.
        
        Args:
            user_id: User ID
            file: Uploaded file
        
        Returns:
            Created UserFile record
        
        Raises:
            HTTPException: Various validation errors (EC1, EC5)
        """
        file_id = None
        
        try:
            # Validation: Max files upload limit
            await self.validate_user_file_limit(user_id, 1)
            # Read file content
            file_content = await file.read()
            file_size = len(file_content)
            original_filename = file.filename or "unknown"
            
            # Validation: Empty file
            await self.validate_file_empty(file_size)
            
            # Validation: File size
            await self.validate_file_size(file_size)
            
            # Detect MIME type from content
            mime_type = await self.detect_mime_type(file_content, original_filename)
            
            # Validation: MIME type
            await self.validate_mime_type(mime_type)
            
            # Allocate file ID
            file_id = await allocate_id("FILE_UPLOAD", self.session)
            if not file_id:
                raise HTTPException(
                    status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                    detail="Failed to generate file ID"
                )
            
            # Generate S3 storage path
            storage_path = self.s3_service.generate_storage_path(
                user_id=user_id,
                file_id=file_id,
                original_filename=original_filename
            )
            
            # Upload to S3
            upload_success = await self.s3_service.upload_file(
                file_content=file_content,
                storage_path=storage_path,
                mime_type=mime_type
            )
            
            if not upload_success:
                # Waste the allocated ID
                await waste_id(file_id, self.session)
                raise HTTPException(
                    status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                    detail="Upload failed due to a network issue. Please try again."
                )
            
            # Create database record
            user_file = UserFile(
                fileId=file_id,
                userId=user_id,
                storage_path=storage_path,
                original_filename=original_filename,
                file_size_bytes=file_size,
                mime_type=mime_type,
                is_virtual_file=False,
                upload_status='SUCCESS'
            )
            
            created_file = await self.file_repo.create(user_file)
            logger.info(f"File uploaded successfully: {file_id} - {original_filename}")
            
            return created_file
            
        except HTTPException:
            # Waste ID if validation failed after allocation
            if file_id:
                await waste_id(file_id, self.session)
            raise
            
        except Exception as e:
            # Waste ID on unexpected errors
            if file_id:
                await waste_id(file_id, self.session)
            
            logger.error(f"Unexpected error during file upload: {str(e)}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="We couldn't process this file. Please upload a valid file."
            )

    async def upload_pasted_text(
        self,
        user_id: str,
        text_content: str
    ) -> UserFile:
        """
        Upload pasted text as virtual file (EC3).
        
        Args:
            user_id: User ID
            text_content: Pasted text content
        
        Returns:
            Created UserFile record
        
        Raises:
            HTTPException: If text exceeds character limit (EC5)
        """
        file_id = None
        
        try:
            # Validation: Max files upload limit
            await self.validate_user_file_limit(user_id, 1)
            # Validation: Text length
            if len(text_content) > settings.max_pasted_text_chars:
                raise HTTPException(
                    status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
                    detail="Your pasted text is too long. Maximum allowed length is 6000 characters."
                )
            
            if len(text_content) == 0:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Text content cannot be empty."
                )
            
            # Generate filename with timestamp
            original_filename = "Pasted Text.txt"
            
            # Convert text to bytes with UTF-8 encoding (handles all special characters)
            file_content = text_content.encode('utf-8', errors='replace')
            file_size = len(file_content)
            mime_type = 'text/plain; charset=utf-8'
            
            # Allocate file ID
            file_id = await allocate_id("FILE_UPLOAD", self.session)
            if not file_id:
                raise HTTPException(
                    status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                    detail="Failed to generate file ID"
                )
            
            # Generate S3 storage path
            storage_path = self.s3_service.generate_storage_path(
                user_id=user_id,
                file_id=file_id,
                original_filename=original_filename
            )
            
            # Upload to S3
            upload_success = await self.s3_service.upload_file(
                file_content=file_content,
                storage_path=storage_path,
                mime_type=mime_type
            )
            
            if not upload_success:
                await waste_id(file_id, self.session)
                raise HTTPException(
                    status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                    detail="Upload failed due to a network issue. Please try again."
                )
            
            # Create database record
            user_file = UserFile(
                fileId=file_id,
                userId=user_id,
                storage_path=storage_path,
                original_filename=original_filename,
                file_size_bytes=file_size,
                mime_type=mime_type,
                is_virtual_file=True,
                upload_status='SUCCESS'
            )
            
            created_file = await self.file_repo.create(user_file)
            logger.info(f"Pasted text uploaded as virtual file: {file_id}")
            
            return created_file
            
        except HTTPException:
            if file_id:
                await waste_id(file_id, self.session)
            raise
            
        except Exception as e:
            if file_id:
                await waste_id(file_id, self.session)
            
            logger.error(f"Unexpected error during pasted text upload: {str(e)}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="We couldn't process your pasted text. Please try again."
            )


    async def get_user_files(self, user_id: str) -> List[UserFile]:
        """
        Get all files for a user.
        
        Args:
            user_id: User ID
        
        Returns:
            List of user files
        """
        return await self.file_repo.get_by_user_id(user_id)

    async def delete_file(self, file_id: str, user_id: str) -> bool:
        """
        Delete a file (remove from S3 and mark upload_status='REMOVED' in DB).
        """
        # Fetch file
        file = await self.file_repo.get_by_id(file_id)
        
        if not file:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="File not found"
            )
        
        # Authorization check
        if file.userId != user_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You don't have permission to delete this file"
            )
        
        # Check if already removed from S3
        if file.upload_status == 'REMOVED':
            logger.warning(f"File {file_id} already marked as REMOVED. Skipping S3 delete.")
            return True

        # Store path before clearing it in DB
        storage_path_to_delete = file.storage_path
        
        # Delete from S3 (Only if storage_path exists)
        s3_deleted = False
        if storage_path_to_delete:
            s3_deleted = await self.s3_service.delete_file(storage_path_to_delete)
        else:
            s3_deleted = True 

        
        if not s3_deleted:
            raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to delete file from storage. Please try again."
            )
        
        # Update file record: Mark as REMOVED and clear storage_path
        await self.file_repo.update_status(file, 'REMOVED')
        
        logger.info(f"File archived (S3 deleted and DB status marked REMOVED): {file_id}")
        return True