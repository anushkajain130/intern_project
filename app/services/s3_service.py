# 16/12/2025: APN reviewed by: ANK
import boto3
from botocore.exceptions import ClientError, BotoCoreError
from typing import Optional
from pathlib import Path
from datetime import datetime

from app.core.config import get_settings
from app.services.logging import get_logger

settings = get_settings()
logger = get_logger("s3_service")


class S3Service:
    """Service for AWS S3 operations"""
    
    def __init__(self):
        """Initialize S3 client"""
        try:
            self.s3_client = boto3.client(
                's3',
                aws_access_key_id=settings.aws_access_key_id,
                aws_secret_access_key=settings.aws_secret_access_key,
                region_name=settings.aws_region
            )
            self.bucket_name = settings.s3_bucket_name
        except Exception as e:
            logger.error(f"Failed to initialize S3 client: {str(e)}")
            raise
    
    def generate_storage_path(self, user_id: str, file_id: str, original_filename: str) -> str:
        """
        Generate unique S3 storage path with timestamp.
        
        Format for normal files: user-files/{userId}/{filename}-{YYYY-MM-DD HH.mm.ss}.{ext}
        Format for pasted text: user-files/{userId}/Pasted Text-{YYYY-MM-DD HH.mm.ss}.txt
        
        Args:
            user_id: User ID (e.g., "USER_ABCD12")
            file_id: File ID from ID allocation (e.g., "FILE_XYZW12")
            original_filename: Original file name with extension
        
        Returns:
            Unique S3 key path with timestamp
        """
        # Generate timestamp
        timestamp = datetime.now().strftime("%Y-%m-%d %H.%M.%S")
        
        # Extract filename and extension
        if '.' in original_filename:
            name_without_ext = original_filename.rsplit('.', 1)[0]
            extension = '.' + original_filename.rsplit('.', 1)[1].lower()
        else:
            name_without_ext = original_filename
            extension = '.txt'  # Default extension
        
        # Build timestamped filename
        # Format: filename–YYYY-MM-DD HH.mm.ss.ext
        timestamped_filename = f"{name_without_ext}-{timestamp}{extension}"
        
        # Build full S3 path: user-files/USER_ABCD12/filename–2024-12-14 16.30.45.pdf
        storage_path = f"{settings.s3_base_path}/{user_id}/{timestamped_filename}"
        
        return storage_path
    
    async def upload_file(
        self,
        file_content: bytes,
        storage_path: str,
        mime_type: str
    ) -> bool:
        """
        Upload file to S3.
        
        Args:
            file_content: File content as bytes
            storage_path: S3 key path
            mime_type: MIME type of the file
        
        Returns:
            True if successful, False otherwise
        """
        try:
            self.s3_client.put_object(
                Bucket=self.bucket_name,
                Key=storage_path,
                Body=file_content,
                ContentType=mime_type,
                ServerSideEncryption='AES256'  # Encrypt at rest
            )
            
            logger.info(f"File uploaded successfully: {storage_path}")
            return True
            
        except ClientError as e:
            logger.error(f"S3 ClientError during upload: {e.response['Error']['Message']}")
            return False
        except BotoCoreError as e:
            logger.error(f"S3 BotoCoreError during upload: {str(e)}")
            return False
        except Exception as e:
            logger.error(f"Unexpected error during S3 upload: {str(e)}")
            return False
    
    async def delete_file(self, storage_path: str) -> bool:
        """
        Delete file from S3.
        
        Args:
            storage_path: S3 key path
        
        Returns:
            True if successful, False otherwise
        """
        try:
            self.s3_client.delete_object(
                Bucket=self.bucket_name,
                Key=storage_path
            )
            
            logger.info(f"File deleted successfully: {storage_path}")
            return True
            
        except ClientError as e:
            logger.error(f"S3 ClientError during delete: {e.response['Error']['Message']}")
            return False
        except Exception as e:
            logger.error(f"Unexpected error during S3 delete: {str(e)}")
            return False
    
    def file_exists(self, storage_path: str) -> bool:
        """
        Check if file exists in S3.
        
        Args:
            storage_path: S3 key path
        
        Returns:
            True if file exists, False otherwise
        """
        try:
            self.s3_client.head_object(
                Bucket=self.bucket_name,
                Key=storage_path
            )
            return True
        except ClientError:
            return False