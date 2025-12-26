# 16/12/2025 AAT review by APN

from sqlmodel import SQLModel
from app.db.session import engine
from app.services.logging import get_logger

logger = get_logger("init_db")


async def init_db() -> None:
    """
    Initialize database by creating all tables.

    """
    try:
        
        # Import all models to ensure they're registered
        from app.models.user import User
        from app.models.id_allocation import IDAllocation
        from app.models.onboarding import CompanyBasics,ESGIntent,ESGMaturity
        from app.models.fileupload import UserFile
        
        async with engine.begin() as conn:
            await conn.run_sync(SQLModel.metadata.create_all)
        
    except Exception as e:
        logger.error(f"Database initialization failed: {e}")
        raise