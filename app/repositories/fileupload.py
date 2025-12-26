# 16/12/2025: APN reviewed by: ANK
from time import time
from typing import Optional, List
from sqlalchemy.ext.asyncio import AsyncSession
from sqlmodel import select, func

from app.models.fileupload import UserFile


class FileRepository:
    """Async data access layer for UserFile operations"""

    def __init__(self, session: AsyncSession):
        self.session = session

    async def get_by_id(self, file_id: str) -> Optional[UserFile]:
        """Fetch file by ID"""
        statement = select(UserFile).where(UserFile.fileId == file_id)
        result = await self.session.execute(statement)
        return result.scalar_one_or_none()

    async def get_by_user_id(self, user_id: str) -> List[UserFile]:
        """Fetch all files for a user"""
        statement = select(UserFile).where(UserFile.userId == user_id).where(UserFile.upload_status == 'SUCCESS')
        result = await self.session.execute(statement)
        return result.scalars().all()

    async def get_by_storage_path(self, storage_path: str) -> Optional[UserFile]:
        """Fetch file by storage path"""
        statement = select(UserFile).where(UserFile.storage_path == storage_path)
        result = await self.session.execute(statement)
        return result.scalar_one_or_none()
    
    async def count_user_files(self, user_id: str) -> int:
        """Count total files for a user"""
        statement = select(func.count(UserFile.fileId)).where(
            UserFile.userId == user_id,
            UserFile.upload_status == 'SUCCESS'
        )
        result = await self.session.execute(statement)
        return result.scalar_one()

    async def create(self, file: UserFile) -> UserFile:
        """Create new file record"""
        self.session.add(file)
        await self.session.commit()
        await self.session.refresh(file)
        return file

    async def update_status(self, file: UserFile, status: str) -> UserFile:
        """Update file upload status"""
        file.upload_status = status
        # If we are marking it as removed, clear the storage path
        if status == 'REMOVED':
            file.storage_path = None
        self.session.add(file)
        await self.session.commit()
        await self.session.refresh(file)
        return file
    
