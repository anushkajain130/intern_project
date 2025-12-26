# 16/12/2025 AAT review by APN

from time import time
from passlib.context import CryptContext
from jose import jwt, JWTError
from typing import Dict, Optional
from fastapi import HTTPException, status
from datetime import timedelta
import random
import string

from app.core.config import get_settings

settings = get_settings()

# Use Argon2id for password hashing (memory-hard, secure)
pwd_context = CryptContext(
    schemes=["argon2"],
    deprecated="auto"
)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verify a plain password against a stored Argon2 hash."""
    return pwd_context.verify(plain_password, hashed_password)


def get_password(password: str) -> str:
    """Generate an Argon2 hash for a plain-text password."""
    return pwd_context.hash(password)


def create_access_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
    """ Create a JWT access token. """
    to_encode = data.copy()
    
    # Convert 'sub' to string as per JWT spec
    if "sub" in to_encode:
        to_encode["sub"] = str(to_encode["sub"])
    
    if expires_delta:
        expire = int(time()) + int(expires_delta.total_seconds())
    else:
        expire = int(time()) + (settings.access_token_expire_minutes * 60)
    
    # Add standard JWT claims
    to_encode.update({
        "exp": expire,
        "iat": int(time())  
    })
    
    encoded_jwt = jwt.encode(
        to_encode,
        settings.secret_key,
        algorithm=settings.jwt_algorithm
    )
    
    return encoded_jwt


def decode_access_token(token: str) -> Dict:
    """ Decode and verify a JWT access token. """
    try:
        payload = jwt.decode(
            token,
            settings.secret_key,
            algorithms=[settings.jwt_algorithm]
        )
        return payload
    
    except jwt.ExpiredSignatureError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token has expired",
            headers={"WWW-Authenticate": "Bearer"},
        )
    except JWTError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Could not validate credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )


def generate_otp(length: int = 6) -> str:
    """ Generate a random OTP code. """
    return ''.join(random.choices(string.ascii_uppercase + string.digits, k=length))