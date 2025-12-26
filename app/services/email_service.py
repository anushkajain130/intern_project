# 16/12/2025 AAT review by APN

import aiosmtplib
from email.message import EmailMessage
from app.core.config import get_settings
from app.services.logging import get_logger
import secrets
from time import time
from typing import Optional
from sqlalchemy.ext.asyncio import AsyncSession
from fastapi import HTTPException, status
from sqlmodel import select
from app.repositories.user import UserRepository
from app.models.user import User



settings = get_settings()
logger = get_logger("email_service")


class EmailService:
    
    @staticmethod
    async def send_email(to: str, subject: str, body: str) -> None:
        """Send email via async SMTP (aiosmtplib)."""

        msg = EmailMessage()
        msg["Subject"] = subject
        msg["From"] = settings.from_email
        msg["To"] = to
        msg.set_content(body)

        try:
            async with aiosmtplib.SMTP(
                hostname=settings.smtp_host,
                port=settings.smtp_port,
                timeout=20
            ) as smtp:
                # await smtp.starttls()
                await smtp.login(settings.smtp_user, settings.smtp_pass)
                await smtp.send_message(msg)
            
            logger.info(f"Email sent successfully to {to}")
            
        except Exception as e:
            logger.error(f"Failed to send email to {to}: {str(e)}")
            logger.exception("SMTP ERROR")

            # Don't raise - email failures shouldn't break the app
    
    @staticmethod
    async def send_otp_email(to: str, otp: str, expiry_minutes: int) -> None:
        """Send OTP email for password reset."""

        subject = f"Your OTP (valid for {expiry_minutes} minutes)"
        body = f"""Hello,

        Your OTP code is: {otp}

        This code is valid for {expiry_minutes} minutes.

        If you did not request this, please ignore this email.

        Best regards,
        {settings.app_name} Team"""
        
        await EmailService.send_email(to, subject, body)
    
    @staticmethod
    async def send_verification_email(to: str, verification_token: str, base_url: str) -> None:
        """Send email verification link."""

        verification_link = f"{base_url}/email-verified?token={verification_token}"
        
        subject = "Verify Your Email Address"
        body = f"""Hello,

        Thank you for signing up with {settings.app_name}!

        Please verify your email address by clicking the link below:

        {verification_link}

        This link will expire in 24 hours.

        If you did not create an account, please ignore this email.

        Best regards,
        {settings.app_name} Team"""
        
        await EmailService.send_email(to, subject, body)
    

    @staticmethod
    async def send_password_reset_email(to: str, reset_token: str, base_url: str) -> None:
        """Send password reset link."""
        reset_link = f"{base_url}/set-new-password?token={reset_token}"
    
        subject = "Reset Your Password"
        body = f"""Hello,

        We received a request to reset your password for {settings.app_name}.

        Click the link below to reset your password:

        {reset_link}

        This link will expire in 24 hours.

        If you did not request a password reset, please ignore this email and your password will remain unchanged.

        Best regards,
        {settings.app_name} Team"""
    
        await EmailService.send_email(to, subject, body)

    

class EmailVerificationService:
    """Handles async email verification logic"""
    
    TOKEN_EXPIRY_HOURS = 24  # Verification link valid for 24 hours
    
    def __init__(self, session: AsyncSession):
        self.session = session
        self.repo = UserRepository(session)
    
    @staticmethod
    def generate_verification_token() -> str:
        """Generate a secure random token for email verification."""
        return secrets.token_urlsafe(32)
    
    async def initiate_email_verification(self, user_id: str) -> str:
        """ Generate and store verification token for user. """
        user = await self.repo.get(user_id)
        
        if not user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User not found"
            )
        
        # Check if already verified
        if user.email_verified:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Email is already verified"
            )
        
        # Generate token
        token = self.generate_verification_token()
        expiry = int(time()) + (self.TOKEN_EXPIRY_HOURS * 3600)
        
        # Store token
        user.verification_token = token
        user.verification_token_expires_at = expiry
        user.updated_at = int(time())
        
        self.session.add(user)
        await self.session.commit()
        
        logger.info(f"Generated verification token for user {user_id}")
        
        return token
    
    async def verify_email(self, token: str) -> User:
        """Verify user's email using verification token."""

        # Find user by token
        statement = select(User).where(User.verification_token == token)
        result = await self.session.execute(statement)
        user = result.scalar_one_or_none()
        
        if not user:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid or expired verification link"
            )
        
        # Check if already verified
        if user.email_verified:
            # Clear token and return success (idempotent operation)
            user.verification_token = None
            user.verification_token_expires_at = None
            self.session.add(user)
            await self.session.commit()
            
            logger.info(f"User {user.userId} already verified (idempotent)")
            return user
        
        # Check token expiration
        if not user.verification_token_expires_at:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid verification data"
            )
        
        if int(time()) > user.verification_token_expires_at:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Verification link has expired. Please request a new one"
            )
        
        # Mark as verified and clear token
        user.email_verified = True
        user.verification_token = None
        user.verification_token_expires_at = None
        user.updated_at = int(time())
        
        self.session.add(user)
        await self.session.commit()
        await self.session.refresh(user)
        
        logger.info(f"Email verified successfully for user {user.userId}")
        
        return user
    
    # Same function as initiate_email_verification but allows resending
    async def resend_verification_email(self, email: str) -> Optional[str]:
        """Resend verification email for user."""

        user = await self.repo.get_by_email(email)
        
        if not user:
            # Don't reveal that user doesn't exist (security)
            return None
        
        if user.email_verified:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Email is already verified"
            )
        
        # Generate new token
        token = self.generate_verification_token()
        expiry = int(time()) + (self.TOKEN_EXPIRY_HOURS * 3600)
        
        # Update token
        user.verification_token = token
        user.verification_token_expires_at = expiry
        user.updated_at = int(time())
        
        self.session.add(user)
        await self.session.commit()
        
        logger.info(f"Resent verification email for user {user.userId}")
        
        return token