# 16/12/2025 AAT review by APN
# 19/12/2025 AAT review by APN - added email,password,firstname and lastname validators in user schema, and signup now overrides google firstname and lastname

import secrets
from time import time
from sqlalchemy.ext.asyncio import AsyncSession
from typing import Optional, Tuple
from fastapi import HTTPException, status
from app.core.security import (
    verify_password,
    get_password,
    create_access_token,
)
from app.core.config import get_settings
from app.repositories.user import UserRepository
from app.models.user import User
from app.services.special_services import allocate_id, waste_id
from app.services.logging import get_logger
import httpx



settings = get_settings()
logger = get_logger("auth_service")


class AuthService:
    """Handles authentication business logic with async operations"""

    def __init__(self, session: AsyncSession) -> None:
        self.session = session
        self.repo = UserRepository(session)

    async def signup_user(
        self, 
        email: str, 
        password: str, 
        first_name: str, 
        last_name: str
    ) -> Tuple[User, str, bool]:
        """Register a new user or merge with existing Google account."""
        existing_user = await self.repo.get_by_email(email)
        
        if existing_user:
            if existing_user.is_google_auth and existing_user.password:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="You already have an account with us. Please sign in instead."
                )
            
            if existing_user.is_google_auth and not existing_user.password:
                existing_user.password = get_password(password)
                if first_name:
                    existing_user.first_name = first_name

                if last_name:
                    existing_user.last_name = last_name
                existing_user.updated_at = int(time())
                
                self.session.add(existing_user)
                await self.session.commit()
                await self.session.refresh(existing_user)
                
                logger.info(f"Merged Google account with password for user {existing_user.userId}")
                
                token_data = {"sub": existing_user.userId, "email": existing_user.email}
                access_token = create_access_token(token_data)
                
                return existing_user, access_token, True
            
            # Account exists with password already
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="You already have an account with us. Please sign in instead."
            )
        
        user_id = await allocate_id("USER", self.session)
        if not user_id:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to generate user ID. Please try again."
            )
        
        try:
            hashed_password = get_password(password)
            
            db_user = User(
                userId=user_id,
                email=email,
                password=hashed_password,
                first_name=first_name,
                last_name=last_name,
                is_google_auth=False,
                email_verified=False,
                is_active=True,
                created_at=int(time()),
                updated_at=int(time())
            )
            
            self.session.add(db_user)
            await self.session.commit()
            await self.session.refresh(db_user)
            
            logger.info(f"Created new user with ID: {user_id}")
            
            token_data = {"sub": db_user.userId, "email": db_user.email}
            access_token = create_access_token(token_data)
            
            return db_user, access_token, False
            
        except Exception as e:
            await self.session.rollback()
            await waste_id(user_id, self.session)
            logger.error(f"User creation failed, recycled ID {user_id}: {str(e)}")
            raise

    async def login_user(self, email: str, password: str) -> Tuple[User, str]:
        """Authenticate user with email and password."""
        user = await self.repo.get_by_email(email)
        
        if not user:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid email or password"
            )
        
        # Check if user has a password set
        if not user.password:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="No password is set for this account. Please sign in using Google instead."
            )
        
        # Verify password
        if not verify_password(password, user.password):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid email or password"
            )
        
        # Check if user is active
        if not user.is_active:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Your account has been deactivated"
            )
        
        # Check if email is verified
        if not user.email_verified:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Please verify your email before logging in. Check your inbox for the verification link."
        )
        
        logger.info(f"User {user.userId} logged in successfully")
        
        token_data = {"sub": user.userId, "email": user.email}
        access_token = create_access_token(token_data)
        
        return user, access_token
    
    async def initiate_password_reset(self, email: str) -> Tuple[Optional[User], Optional[str]]:
        """Generate and store token for password reset link."""
        user = await self.repo.get_by_email(email)
        
        if not user:
            return None, None
        
        # Check if this is a Google-only account
        if user.is_google_auth and not user.password:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="No password is set for this account. Please sign in using Google instead."
            )
        
        # Generate secure token
        reset_token = secrets.token_urlsafe(32)
        expiry = int(time()) + (24 * 60 * 60)  # 24 hours
        
        # Store token
        user.password_reset_token = reset_token
        user.password_reset_token_expires_at = expiry
        user.updated_at = int(time())
        
        self.session.add(user)
        await self.session.commit()
        
        logger.info(f"Generated password reset token for user {user.userId}")
        
        return user, reset_token

    async def reset_password_with_token(self, token: str, new_password: str) -> User:
        """Verify token and reset user password."""
        # Find user by token
        from sqlmodel import select
        statement = select(User).where(User.password_reset_token == token)
        result = await self.session.execute(statement)
        user = result.scalar_one_or_none()
        
        if not user:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid or expired reset link"
            )
        
        # Check token expiration
        if not user.password_reset_token_expires_at:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid reset link"
            )
        
        if int(time()) > user.password_reset_token_expires_at:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Reset link has expired. Please request a new one"
            )
        
        # Update password and clear token
        user.password = get_password(new_password)
        user.password_reset_token = None
        user.password_reset_token_expires_at = None
        user.updated_at = int(time())
        
        self.session.add(user)
        await self.session.commit()
        await self.session.refresh(user)
        
        logger.info(f"Password reset successful for user {user.userId}")
        
        return user
    

class GoogleOAuthService:
    """Handles async Google OAuth authentication"""
    
    GOOGLE_TOKEN_URL = "https://oauth2.googleapis.com/token"
    GOOGLE_USERINFO_URL = "https://www.googleapis.com/oauth2/v2/userinfo"
    
    def __init__(self, session: AsyncSession) -> None:
        self.session = session
        self.repo = UserRepository(session)
    
    async def exchange_code_for_token(self, code: str) -> dict:
        """Exchange authorization code for access token"""
        async with httpx.AsyncClient() as client:
            response = await client.post(
                self.GOOGLE_TOKEN_URL,
                data={
                    "code": code,
                    "client_id": settings.google_client_id,
                    "client_secret": settings.google_client_secret,
                    "redirect_uri": settings.google_redirect_uri,
                    "grant_type": "authorization_code",
                },
                timeout=10.0
            )
            
            if response.status_code != 200:
                logger.error(f"Failed to exchange code: {response.text}")
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Failed to exchange authorization code"
                )
            
            return response.json()
    
    async def get_user_info(self, access_token: str) -> dict:
        """Fetch user info from Google"""
        async with httpx.AsyncClient() as client:
            response = await client.get(
                self.GOOGLE_USERINFO_URL,
                headers={"Authorization": f"Bearer {access_token}"},
                timeout=10.0
            )
            
            if response.status_code != 200:
                logger.error(f"Failed to fetch user info: {response.text}")
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Failed to fetch user info from Google"
                )
            
            return response.json()
    
    async def google_signin_or_signup(
        self, 
        google_id: str, 
        email: str, 
        given_name: Optional[str],
        family_name: Optional[str],
        picture: Optional[str]
    ) -> Tuple[User, str, bool]:
        """ Sign in or sign up user with Google OAuth. """
        
        # Normalize email to lowercase
        email = email.lower().strip()
        
        # Handle empty strings from Google
        given_name = given_name.strip() if given_name and given_name.strip() else None
        family_name = family_name.strip() if family_name and family_name.strip() else None
        
        user_by_google_id = await self.repo.get_by_google_id(google_id)
        
        if user_by_google_id:
            if user_by_google_id.email != email:
                logger.warning(
                    f"Google email changed for user {user_by_google_id.userId}: "
                    f"{user_by_google_id.email} -> {email}"
                )
                # Check if new email is already taken
                email_conflict = await self.repo.get_by_email(email)
                if email_conflict and email_conflict.userId != user_by_google_id.userId:
                    raise HTTPException(
                        status_code=status.HTTP_400_BAD_REQUEST,
                        detail="This email is already associated with another account. "
                            "Please contact support for help."
                    )
                user_by_google_id.email = email
            
            if picture:
                user_by_google_id.profile_picture = picture
            
            user_by_google_id.updated_at = int(time())
            
            if not user_by_google_id.is_active:
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail="Your account has been deactivated"
                )
            
            self.session.add(user_by_google_id)
            await self.session.commit()
            await self.session.refresh(user_by_google_id)
            
            logger.info(f"Google login successful for user {user_by_google_id.userId}")
            
            token_data = {"sub": user_by_google_id.userId, "email": user_by_google_id.email}
            access_token = create_access_token(token_data)
            
            return user_by_google_id, access_token, False
        
        # Google ID not found - check if email exists (account linking)
        existing_user = await self.repo.get_by_email(email)
        
        if existing_user:
            # Email exists - link Google account
            if existing_user.google_id and existing_user.google_id != google_id:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="This email is already linked to a different Google account. "
                        "Please contact support for help."
                )
            
            # Link Google account
            existing_user.is_google_auth = True
            existing_user.google_id = google_id
            
            # DON'T override first_name and last_name if they already exist
            if not existing_user.first_name and given_name:
                existing_user.first_name = given_name
            if not existing_user.last_name and family_name:
                existing_user.last_name = family_name
            
            # Update profile picture if not set
            if picture and not existing_user.profile_picture:
                existing_user.profile_picture = picture
            
            # Auto-verify email
            if not existing_user.email_verified:
                existing_user.email_verified = True
                logger.info(f"Auto-verified email for user {existing_user.userId} via Google OAuth")
            
            existing_user.updated_at = int(time())
            
            # Check if active
            if not existing_user.is_active:
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail="Your account has been deactivated"
                )
            
            self.session.add(existing_user)
            await self.session.commit()
            await self.session.refresh(existing_user)
            
            logger.info(f"Linked Google account to existing user {existing_user.userId}")
            
            token_data = {"sub": existing_user.userId, "email": existing_user.email}
            access_token = create_access_token(token_data)
            
            return existing_user, access_token, False
        
        # Completely new user - allocate ID and create
        user_id = await allocate_id("USER", self.session)
        if not user_id:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to generate user ID. Please try again."
            )
        
        try:
            
            db_user = User(
                userId=user_id,
                email=email,
                password=None,
                first_name=given_name,
                last_name=family_name,
                is_google_auth=True,
                google_id=google_id,
                profile_picture=picture,
                email_verified=True,
                is_active=True,
                created_at=int(time()),
                updated_at=int(time())
            )
            
            self.session.add(db_user)
            await self.session.commit()
            await self.session.refresh(db_user)
            
            logger.info(f"Created new Google user with ID: {user_id}")
            
            token_data = {"sub": db_user.userId, "email": db_user.email}
            access_token = create_access_token(token_data)
            
            return db_user, access_token, True
            
        except Exception as e:
            # Rollback and recycle ID
            await self.session.rollback()
            await waste_id(user_id, self.session)
            logger.error(f"Google user creation failed, recycled ID {user_id}: {str(e)}")
            raise
    
    async def authenticate_with_google(self, code: str) -> Tuple[User, str, bool]:
        """Complete Google OAuth flow."""
        # Exchange code for access token
        token_response = await self.exchange_code_for_token(code)
        access_token = token_response.get("access_token")
        
        if not access_token:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid token response from Google"
            )
        
        # Get user info
        user_info = await self.get_user_info(access_token)
        
        # Extract user data
        google_id = user_info.get("id")
        email = user_info.get("email")
        given_name = user_info.get("given_name")
        family_name = user_info.get("family_name")
        picture = user_info.get("picture")
        
        if not email or not google_id:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Email or Google ID not provided by Google"
            )
        
        logger.info(f"Google OAuth: Processing user with email {email}")
        
        # Create or login user
        return await self.google_signin_or_signup(
            google_id=google_id,
            email=email,
            given_name=given_name,
            family_name=family_name,
            picture=picture
        )