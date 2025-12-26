# 16/12/2025 AAT review by APN

from typing import AsyncGenerator
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db as get_async_db


async def get_db() -> AsyncGenerator[AsyncSession, None]:
    """ Dependency for injecting async database sessions into routes. """
    async for session in get_async_db():
        yield session