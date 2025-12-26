# 16/12/2025 AAT review by APN

from typing import Optional
from sqlalchemy.ext.asyncio import AsyncSession
from sqlmodel import select

from app.models.user import User


class UserRepository:
    """Async data access layer for User operations"""

    def __init__(self, session: AsyncSession):
        self.session = session

    async def get(self, user_id: str) -> Optional[User]:
        """ Fetch user by ID. """
        result = await self.session.get(User, user_id)
        return result

    async def get_by_email(self, email: str) -> Optional[User]:
        """ Fetch user by email. """
        statement = select(User).where(User.email == email)
        result = await self.session.execute(statement)
        return result.scalar_one_or_none()
    
    async def get_by_google_id(self, google_id: str) -> Optional[User]:
        """ Fetch user by Google ID. """
        statement = select(User).where(User.google_id == google_id)
        result = await self.session.execute(statement)
        return result.scalar_one_or_none()

    async def list(self, skip: int = 0, limit: int = 100) -> list[User]:
        """ List users with pagination. """
        statement = select(User).offset(skip).limit(limit)
        result = await self.session.execute(statement)
        return result.scalars().all()

    async def create(self, user: User) -> User:
        """ Create a new user. """
        self.session.add(user)
        await self.session.commit()
        await self.session.refresh(user)
        return user

    async def update(self, user: User, data: dict) -> User:
        """ Update user with new data. """
        for key, value in data.items():
            setattr(user, key, value)
        
        self.session.add(user)
        await self.session.commit()
        await self.session.refresh(user)
        return user

    async def exists(self, email: str) -> bool:
        """ Check if user exists by email. """
        statement = select(User).where(User.email == email)
        result = await self.session.execute(statement)
        return result.scalar_one_or_none() is not None