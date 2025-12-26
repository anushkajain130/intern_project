# 16/12/2025 AAT review by APN
# 16/12/2025 APN review by AAT : ADDED 4 NEW IDS TO MAP
import random
import string
import time
from typing import Optional
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, update
from app.models.id_allocation import IDAllocation
from app.models.user import User
from app.services.logging import get_logger

logger = get_logger("id_service")

ID_PREFIX_MAP = {
    "USER": "USER_",
    "COMPANY_BASICS": "CYBS_",
    "ESG_INTENT": "ESGI_",
    "ESG_MATURITY": "ESGM_",
    "FILE_UPLOAD": "FILE_"
}


def generate_id_string(prefix: str) -> str:
    """Generate random ID: prefix + 4 letters + 2 digits"""
    letters = ''.join(random.choices(string.ascii_uppercase, k=4))
    digits = ''.join(random.choices(string.digits, k=2))
    return f"{prefix}{letters}{digits}"


async def allocate_id(id_type: str, session: AsyncSession) -> Optional[str]:
    """
    ATOMIC allocation from pool (matches MongoDB logic).
    Auto-generates 5 IDs if pool empty.
    """
    try:
        prefix = ID_PREFIX_MAP.get(id_type, f"{id_type}_")
        
        # ATOMIC find-and-update (prevents race conditions)
        query = (
            select(IDAllocation)
            .where(
                IDAllocation.type == id_type,
                IDAllocation.allocated == False
            )
            .limit(1)
            .with_for_update(skip_locked=True)  # Skip locked row
        )
        
        result = await session.execute(query)
        id_record = result.scalar_one_or_none()
        
        if id_record:
            # Mark as allocated
            id_record.allocated = True
            session.add(id_record)
            await session.commit()
            
            logger.info(f"Allocated ID from pool: {id_record.id}")
            return id_record.id
        
        # Pool empty - generate 5 new IDs
        logger.warning(f"ID pool empty for type {id_type}, generating 5 IDs...")
        await generate_unique_ids(5, id_type, session)
        
        # Try again atomically
        result = await session.execute(query)
        id_record = result.scalar_one_or_none()
        
        if id_record:
            id_record.allocated = True
            session.add(id_record)
            await session.commit()
            
            logger.info(f"Allocated ID from pool: {id_record.id}")
            return id_record.id
        
        logger.error(f"Failed to allocate ID for type {id_type}")
        return None
        
    except Exception as e:
        logger.error(f"ID allocation failed: {str(e)}")
        await session.rollback()
        return None


async def waste_id(wasted_id: str, session: AsyncSession) -> None:
    """
    Mark ID as WASTED (matches MongoDB logic).
    Keeps allocated=True, changes type to "WASTED".
    """
    try:
        query = select(IDAllocation).where(IDAllocation.id == wasted_id)
        result = await session.execute(query)
        id_record = result.scalar_one_or_none()
        
        if id_record:
            id_record.type = "WASTED"
            # Keep allocated=True (don't recycle wasted IDs)
            session.add(id_record)
            await session.commit()
            logger.info(f"Marked ID as WASTED: {wasted_id}")
        else:
            logger.warning(f"Cannot waste ID {wasted_id}: not found")
            
    except Exception as e:
        logger.error(f"Failed to waste ID {wasted_id}: {str(e)}")
        await session.rollback()


async def generate_unique_ids(
    total: int, 
    id_type: str, 
    session: AsyncSession
) -> int:
    """
    Generate N unique IDs with 5-second timeout.
    """
    prefix = ID_PREFIX_MAP.get(id_type, f"{id_type}_")
    counter = 0
    start_time = time.time()
    
    while counter < total:
        # 5-second timeout
        if time.time() - start_time > 5:
            logger.warning(f"Generation timeout after {counter} IDs")
            break
        
        candidate_id = generate_id_string(prefix)
        
        # Check if already exists
        existing = await session.execute(
            select(IDAllocation).where(IDAllocation.id == candidate_id)
        )
        if existing.scalar_one_or_none():
            continue
        
        # Check in users table if USER type
        if id_type == "USER":
            existing_user = await session.execute(
                select(User).where(User.userId == candidate_id)
            )
            if existing_user.scalar_one_or_none():
                continue
        
        # Add to pool
        new_id = IDAllocation(
            id=candidate_id,
            type=id_type,
            allocated=False
        )
        session.add(new_id)
        counter += 1
    
    await session.commit()
    logger.info(f"Generated {counter} IDs of type {id_type}")
    
    return counter


async def get_allocated_ids(id_type: Optional[str], session: AsyncSession) -> list:
    """Get all allocated IDs (optionally filtered by type)"""
    query = select(IDAllocation).where(IDAllocation.allocated == True)
    
    if id_type:
        query = query.where(IDAllocation.type == id_type)
    
    result = await session.execute(query)
    return result.scalars().all()


async def get_ids(id_type: Optional[str], session: AsyncSession) -> list:
    """Get all IDs (optionally filtered by type)"""
    query = select(IDAllocation)
    
    if id_type:
        query = query.where(IDAllocation.type == id_type)
    
    result = await session.execute(query)
    return result.scalars().all()

