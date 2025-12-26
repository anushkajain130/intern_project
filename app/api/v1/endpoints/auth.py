# 16/12/2025 AAT review by APN

from fastapi import APIRouter, Depends, HTTPException, status, BackgroundTasks
from sqlalchemy.ext.asyncio import AsyncSession
from pydantic import BaseModel
from app.api import deps
from app.schemas.user import (
    UserCreate,
    LoginRequest,
    TokenResponse,
    ForgotPasswordRequest,
    ResetPasswordWithTokenRequest,
    MessageResponse,
    VerifyEmailRequest,
    ResendVerificationRequest,
    UserRead
)
from app.services.auth_service import AuthService
from app.services.email_service import EmailService
from app.services.email_service import EmailVerificationService
from app.core.config import get_settings
from app.core.dependencies import get_current_user
from app.services.auth_service import GoogleOAuthService
from app.services.logging import get_logger



settings = get_settings()
router = APIRouter(prefix="/auth", tags=["Authentication"])

logger = get_logger("auth_route")


@router.post("/signup", response_model=TokenResponse, status_code=status.HTTP_201_CREATED)
async def signup(
    user_info: UserCreate,
    background_tasks: BackgroundTasks,
    session: AsyncSession = Depends(deps.get_db)
):
    """ Register a new user with email verification """
    service = AuthService(session)
    verification_service = EmailVerificationService(session)
    
    user, access_token, is_merged = await service.signup_user(
        email=user_info.email,
        password=user_info.password,
        first_name=user_info.first_name,
        last_name=user_info.last_name,
    )
    
    # Send verification email (only if not merged with Google account)
    if not is_merged and not user.email_verified:
        try:
            token = await verification_service.initiate_email_verification(user.userId)
            background_tasks.add_task(
                EmailService.send_verification_email,
                user.email,
                token,
                settings.frontend_url
            )
        except Exception as e:
            logger.warning("Failed to send verification email", exc_info=e)
    
    # For new manual signups (email_verified=False), return None to force verification
    return TokenResponse(
        access_token=access_token if (is_merged or user.email_verified) else None,
        user=UserRead.model_validate(user),
        is_merged=is_merged,
        is_new_signup=not is_merged,
        requires_verification=not user.email_verified
    )


@router.post("/login", response_model=TokenResponse)
async def login(
    credentials: LoginRequest,
    session: AsyncSession = Depends(deps.get_db)
):
    """ Login and Returns JWT access token on success. """
    service = AuthService(session)
    
    user, access_token = await service.login_user(
        email=credentials.email,
        password=credentials.password
    )
    
    return TokenResponse(
        access_token=access_token,
        user=UserRead.model_validate(user)
    )


@router.post("/forgot-password", response_model=MessageResponse)
async def forgot_password(
    request: ForgotPasswordRequest,
    background_tasks: BackgroundTasks,
    session: AsyncSession = Depends(deps.get_db)
):
    """ Request password reset link. Sends reset link email in background if user exists. """
    service = AuthService(session)
    
    user, reset_token = await service.initiate_password_reset(request.email)
    
    # Send reset link email in background (if user exists)
    if user and reset_token:
        background_tasks.add_task(
            EmailService.send_password_reset_email,
            request.email,
            reset_token,
            settings.frontend_url
        )

    return MessageResponse(
        message="If an account exists with this email, you will receive a password reset link shortly."
    )


@router.post("/reset-password", response_model=MessageResponse)
async def reset_password(
    request: ResetPasswordWithTokenRequest,
    session: AsyncSession = Depends(deps.get_db)
):
    """ Reset password using token from email link. Validates token and updates password. """

    service = AuthService(session)
    
    await service.reset_password_with_token(
        token=request.token,
        new_password=request.new_password
    )
    
    return MessageResponse(
        message="Password has been reset successfully. You can now log in with your new password."
    )


@router.post("/send-verification-email", response_model=MessageResponse)
async def send_verification_email(
    background_tasks: BackgroundTasks,
    current_user: dict = Depends(get_current_user),
    session: AsyncSession = Depends(deps.get_db)
):
    """ Send email verification link to current user. Requires authentication. """
    verification_service = EmailVerificationService(session)
    
    # Check if already verified
    if current_user.get("email_verified"):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email is already verified"
        )
    
    try:
        token = await verification_service.initiate_email_verification(current_user["userId"])
        
        # Send email in background
        background_tasks.add_task(
            EmailService.send_verification_email,
            current_user["email"],
            token,
            settings.frontend_url
        )
        
        return MessageResponse(
            message="Verification email sent. Please check your inbox."
        )
    
    except HTTPException:
        raise
    except Exception as e:
        # print(f"Failed to send verification email: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to send verification email"
        )


@router.post("/verify-email", response_model=TokenResponse)
async def verify_email(
    request: VerifyEmailRequest,
    session: AsyncSession = Depends(deps.get_db)
):
    """ Verify user's email using token from email link. Token is sent via email and valid for 24 hours. """
    verification_service = EmailVerificationService(session)
    
    user = await verification_service.verify_email(request.token)
    
    # Generate access token for verified user
    from app.core.security import create_access_token
    token_data = {"sub": user.userId, "email": user.email}
    access_token = create_access_token(token_data)
    
    return TokenResponse(
        access_token=access_token,
        user=UserRead.model_validate(user),
        is_merged=False,
        is_new_signup=False,
        requires_verification=False
    )


@router.post("/resend-verification", response_model=MessageResponse)
async def resend_verification(
    request: ResendVerificationRequest,
    background_tasks: BackgroundTasks,
    session: AsyncSession = Depends(deps.get_db)
):
    """ Resend verification email to user. """
    verification_service = EmailVerificationService(session)
    
    token = await verification_service.resend_verification_email(request.email)
    
    # Send email in background (if user exists)
    if token:
        background_tasks.add_task(
            EmailService.send_verification_email,
            request.email,
            token,
            settings.frontend_url
        )
    
    # Always return success (don't reveal if user exists)
    return MessageResponse(
        message="If an account exists with this email, you will receive a verification link shortly."
    )

class GoogleAuthRequest(BaseModel):
    """Request model for Google OAuth"""
    code: str  # Authorization code from Google redirect

@router.post("/google", response_model=TokenResponse, status_code=status.HTTP_200_OK)
async def google_auth(
    request: GoogleAuthRequest,
    session: AsyncSession = Depends(deps.get_db)
):
    """ Authenticate user with Google OAuth. """
    service = GoogleOAuthService(session)
    
    try:
        user, access_token, is_new_signup = await service.authenticate_with_google(
            request.code
        )
        
        return TokenResponse(
            access_token=access_token,
            token_type="bearer",
            user=UserRead.model_validate(user),
            is_merged=False,
            is_new_signup=is_new_signup
        )
    
    except HTTPException:
        raise
    except Exception as e:
        # print(f"Google auth error: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to authenticate with Google"
        )


@router.get("/google/url")
async def get_google_auth_url():
    """ Get Google OAuth consent screen URL. """
    from app.core.config import get_settings
    from urllib.parse import urlencode
    
    settings = get_settings()
    
    params = {
        "client_id": settings.google_client_id,
        "redirect_uri": settings.google_redirect_uri,
        "response_type": "code",
        "scope": "openid email profile",
        "access_type": "offline",
        "prompt": "consent"
    }
    
    auth_url = f"https://accounts.google.com/o/oauth2/v2/auth?{urlencode(params)}"
    
    return {"url": auth_url}