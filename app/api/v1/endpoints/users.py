# 16/12/2025 AAT review by APN

from typing import Dict
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.api import deps
from app.core.dependencies import get_current_user
from app.services.user_service import UserService
from app.schemas.user import UserRead, UserUpdate

router = APIRouter(prefix="/users", tags=["Users"])


async def _get_user_service(session: AsyncSession = Depends(deps.get_db)) -> UserService:
    """Dependency to get UserService instance"""
    return UserService(session)


@router.get("/me", response_model=UserRead)
async def get_current_user_profile(
    *,
    current_user: Dict = Depends(get_current_user),
    user_service: UserService = Depends(_get_user_service)
) -> UserRead:
    """Get the authenticated user's own profile"""
    user_id = current_user["userId"]
    user = await user_service.get_by_id(user_id)
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User profile not found"
        )
    return user


@router.get("/", response_model=list[UserRead])
async def list_users(
    *, 
    current_user: Dict = Depends(get_current_user),
    user_service: UserService = Depends(_get_user_service),
    skip: int = 0, 
    limit: int = 100
) -> list[UserRead]:
    """ List all users """
    return await user_service.list_users(skip=skip, limit=limit)


@router.get("/{user_id}", response_model=UserRead)
async def get_user(
    *, 
    user_id: str,
    current_user: Dict = Depends(get_current_user),
    user_service: UserService = Depends(_get_user_service)
) -> UserRead:
    """Get a specific user by ID"""
    user = await user_service.get_by_id(user_id)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, 
            detail="User not found"
        )
    return user


@router.patch("/{user_id}", response_model=UserRead)
async def update_user(
    *, 
    user_id: str, 
    user_info: UserUpdate,
    current_user: Dict = Depends(get_current_user),
    user_service: UserService = Depends(_get_user_service)
) -> UserRead:
    """Update user profile."""
    current_user_id = current_user["userId"]
    
    # Only allow users to update their own profile
    
    if user_id != current_user_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You can only update your own profile"
        )
    
    return await user_service.update_user(user_id, user_info)