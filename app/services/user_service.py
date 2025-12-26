# 16/12/2025 AAT review by APN
# 18/12/2025 AAT review by APN - unix time-stamp issue and null field in patch user api

from time import time
from typing import Optional
from sqlalchemy.ext.asyncio import AsyncSession
from fastapi import HTTPException, status

from app.repositories.user import UserRepository
from app.schemas.user import UserUpdate
from app.models.user import User


class UserService:

    def __init__(self, session: AsyncSession) -> None:
        self.repo = UserRepository(session)
    
    async def get_by_id(self, user_id: str) -> Optional[User]:
        """Get user by ID"""
        return await self.repo.get(user_id)
    
    async def get_by_email(self, email: str) -> Optional[User]:
        """Get user by email"""
        return await self.repo.get_by_email(email)
    
    async def update_user(self, user_id: str, user_data: UserUpdate) -> User:
        """
        Update user profile data
        """
        user = await self.repo.get(user_id)
        if not user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User not found"
            )

        update_dict = user_data.model_dump(exclude_unset=True)

        if not update_dict:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="No fields provided for update"
            )

        # Disallow password updates through this endpoint
        if "password" in update_dict:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Password cannot be updated through this endpoint"
            )

        # Disallow auth-related fields explicitly
        protected_fields = {
            "is_active",
            "is_google_auth",
            "verification_token",
            "verification_token_expires_at",
            "password_reset_token",
            "password_reset_token_expires_at",
        }

        for field in protected_fields:
            if field in update_dict:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"Modification of field '{field}' is not allowed"
                )

        for field, value in update_dict.items():
            if value is None:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"Invalid value for field: {field}"
                )

            if isinstance(value, str) and not value.strip():
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"Invalid value for field: {field}"
                )
            
        user.updated_at = int(time())

        return await self.repo.update(user, update_dict)

    
    async def list_users(self, skip: int = 0, limit: int = 100) -> list[User]:
        """List all users with pagination"""
        return await self.repo.list(skip=skip, limit=limit)