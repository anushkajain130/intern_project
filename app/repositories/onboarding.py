# 16/12/2025: APN reviewed by: ANK
from time import time
from typing import Optional
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from sqlmodel import select as sqlmodel_select

from app.models.onboarding import CompanyBasics, ESGIntent, ESGMaturity

# ==================== Company Basics ====================

class CompanyBasicsRepository:
    """Async data access layer for CompanyBasics operations"""

    def __init__(self, session: AsyncSession):
        self.session = session

    async def get_by_id(self, company_basics_id: str) -> Optional[CompanyBasics]:
        """
        Fetch company basics by ID (Primary Key lookup - fastest).
        
        Args:
            company_basics_id: Company Basics ID
        
        Returns:
            CompanyBasics object if found, None otherwise
        """
        statement = select(CompanyBasics).where(CompanyBasics.companyBasicsId == company_basics_id)
        result = await self.session.execute(statement)
        return result.scalar_one_or_none()

    async def get_by_user_id(self, user_id: str) -> Optional[CompanyBasics]:
        """
        Fetch company basics by user ID (Indexed lookup - very fast).
        
        Args:
            user_id: User ID
        
        Returns:
            CompanyBasics object if found, None otherwise
        """
        statement = select(CompanyBasics).where(CompanyBasics.userId == user_id)
        result = await self.session.execute(statement)
        return result.scalar_one_or_none()

    async def create(self, company_basics: CompanyBasics) -> CompanyBasics:
        """
        Create new company basics entry.
        
        Args:
            company_basics: CompanyBasics object to create
        
        Returns:
            Created CompanyBasics object
        """
        self.session.add(company_basics)
        await self.session.commit()
        await self.session.refresh(company_basics)
        return company_basics
    
    async def update(self, company_basics: CompanyBasics) -> CompanyBasics:
        """
        Update an existing company basics entry.
        
        Args:
            company_basics: The CompanyBasics object with updated fields
        
        Returns:
            Updated CompanyBasics object
        """
        company_basics.updated_at = int(time())
        self.session.add(company_basics) # This will update the existing entry
        await self.session.commit()
        await self.session.refresh(company_basics)
        return company_basics

# ==================== ESG Intent ====================

class ESGIntentRepository:
    """Async data access layer for ESGIntent operations"""

    def __init__(self, session: AsyncSession):
        self.session = session

    async def get_by_id(self, esg_intent_id: str) -> Optional[ESGIntent]:
        """
        Fetch ESG intent by ID (Primary Key lookup - fastest).
        
        Args:
            esg_intent_id: ESG Intent ID
        
        Returns:
            ESGIntent object if found, None otherwise
        """
        statement = select(ESGIntent).where(ESGIntent.esgIntentId == esg_intent_id)
        result = await self.session.execute(statement)
        return result.scalar_one_or_none()

    async def get_by_user_id(self, user_id: str) -> Optional[ESGIntent]:
        """
        Fetch ESG intent by user ID (Indexed lookup - very fast).
        
        Args:
            user_id: User ID
        
        Returns:
            ESGIntent object if found, None otherwise
        """
        statement = select(ESGIntent).where(ESGIntent.userId == user_id)
        result = await self.session.execute(statement)
        return result.scalar_one_or_none()

    async def create(self, esg_intent: ESGIntent) -> ESGIntent:
        """
        Create new ESG intent entry.
        
        Args:
            esg_intent: ESGIntent object to create
        
        Returns:
            Created ESGIntent object
        """
        self.session.add(esg_intent)
        await self.session.commit()
        await self.session.refresh(esg_intent)
        return esg_intent
    
    async def update(self, esg_intent: ESGIntent) -> ESGIntent:
        """
        Update an existing ESG intent entry.
        
        Args:
            esg_intent: The ESGIntent object with updated fields
        
        Returns:
            Updated ESGIntent object
        """
        esg_intent.updated_at = int(time())
        self.session.add(esg_intent)
        await self.session.commit()
        await self.session.refresh(esg_intent)
        return esg_intent

# ==================== ESG Maturity ====================

class ESGMaturityRepository:
    """Async data access layer for ESGMaturity operations"""

    def __init__(self, session: AsyncSession):
        self.session = session

    async def get_by_id(self, esg_maturity_id: str) -> Optional[ESGMaturity]:
        """
        Fetch ESG maturity by ID (Primary Key lookup - fastest).
        
        Args:
            esg_maturity_id: ESG Maturity ID
        
        Returns:
            ESGMaturity object if found, None otherwise
        """
        statement = select(ESGMaturity).where(ESGMaturity.esgMaturityId == esg_maturity_id)
        result = await self.session.execute(statement)
        return result.scalar_one_or_none()

    async def get_by_user_id(self, user_id: str) -> Optional[ESGMaturity]:
        """
        Fetch ESG maturity by user ID (Indexed lookup - very fast).
        
        Args:
            user_id: User ID
        
        Returns:
            ESGMaturity object if found, None otherwise
        """
        statement = select(ESGMaturity).where(ESGMaturity.userId == user_id)
        result = await self.session.execute(statement)
        return result.scalar_one_or_none()

    async def create(self, esg_maturity: ESGMaturity) -> ESGMaturity:
        """
        Create new ESG maturity entry.
        
        Args:
            esg_maturity: ESGMaturity object to create
        
        Returns:
            Created ESGMaturity object
        """
        self.session.add(esg_maturity)
        await self.session.commit()
        await self.session.refresh(esg_maturity)
        return esg_maturity
    
    async def update(self, esg_maturity: ESGMaturity) -> ESGMaturity:
        """
        Update an existing ESG maturity entry.
        
        Args:
            esg_maturity: The ESGMaturity object with updated fields
        
        Returns:
            Updated ESGMaturity object
        """
        esg_maturity.updated_at = int(time())
        self.session.add(esg_maturity)
        await self.session.commit()
        await self.session.refresh(esg_maturity)
        return esg_maturity