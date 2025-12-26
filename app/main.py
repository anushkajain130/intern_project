# 11/12/2025 AAT, reviewd by APN
# 16/12/2025 AAT review by APN

from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import text

from app.api.v1.endpoints import auth, users, onboarding, fileupload
from app.core.config import settings
from app.db.init_db import init_db
from app.db.session import engine
from app.services.logging import get_logger

logger = get_logger("quikesg")


@asynccontextmanager
async def lifespan(app: FastAPI):
    
    try:
        await init_db()
        async with AsyncSession(engine) as session:
            await session.execute(text("SELECT 1"))
        
    except Exception as e:
        logger.error(f"Database initialization failed: {e}")
        raise
    
    yield
    
    try:
        await engine.dispose()
    except Exception as e:
        logger.error(f"Database shutdown error: {e}")


def create_application() -> FastAPI:
    """Instantiate and configure the FastAPI application."""
    application = FastAPI(
        title=settings.app_name,
        version="1.0.0",
        lifespan=lifespan
    )
    
    # Register routers
    application.include_router(users.router, prefix="/api/v1")
    application.include_router(auth.router, prefix="/api/v1")
    application.include_router(onboarding.router, prefix="/api/v1")
    application.include_router(fileupload.router, prefix="/api/v1")
    
    return application


app = create_application()

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
