# 16/12/2025 AAT review by APN

from typing import Dict
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.security import decode_access_token
from app.api.deps import get_db
from app.repositories.user import UserRepository

# Security scheme for Swagger UI
security = HTTPBearer()


async def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    session: AsyncSession = Depends(get_db)
) -> Dict:
    """ Async dependency to get current authenticated user from JWT token. """
    token = credentials.credentials
    
    # Decode and verify JWT token
    payload = decode_access_token(token)
    if not payload:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Could not validate credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    # Extract user ID from token payload
    userId: str = payload.get("sub")
    if not userId:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid token payload",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    # Fetch user from database (async)
    repo = UserRepository(session)
    user = await repo.get(userId)
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User not found",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    # Check if user is active
    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="User account is inactive"
        )
    
    # Return user data as dictionary
    return {
        "sub": user.userId,
        "userId": user.userId,
        "email": user.email,
        "is_active": user.is_active,
        "email_verified": user.email_verified,
        "is_google_auth": user.is_google_auth,
    }


async def get_current_user_id(current_user: Dict = Depends(get_current_user)) -> str:
    """ Dependency to extract just the user ID. """
    return current_user["userId"]


async def get_current_verified_user(current_user: Dict = Depends(get_current_user)) -> Dict:
    """ Dependency that requires email to be verified. """
    if not current_user.get("email_verified"):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Email verification required. Please verify your email to access this resource."
        )
    
    return current_user