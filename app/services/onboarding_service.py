# 16/12/2025: APN reviewed by: ANK
from sqlalchemy.ext.asyncio import AsyncSession
from fastapi import HTTPException, status

from app.models.onboarding import CompanyBasics, ESGIntent, ESGMaturity
from app.repositories.onboarding import CompanyBasicsRepository, ESGIntentRepository, ESGMaturityRepository
from app.repositories.user import UserRepository
from app.services.special_services import allocate_id
from app.schemas.onboarding import CompanyBasicsCreate, ESGIntentCreate, ESGMaturityCreate, CompanyBasicsUpdate, ESGIntentUpdate, ESGMaturityUpdate
from app.schemas.onboarding import (
    INDUSTRY_OPTIONS,
    HeadquartersLiteral,
    EmployeeCountLiteral,
    RoleLiteral,
    esgIandDQuestion1,
    CMQuestion1,
    CMQuestion2,
    CMQuestion3,
    CMQuestion4,
)


class OptionsService:
    """Service for fetching form options"""

    @staticmethod
    def get_form_options() -> dict:
        """Return all dropdown options for the onboarding form"""
        return {
            "industries": INDUSTRY_OPTIONS,
            "headquarters": list(HeadquartersLiteral.__args__),
            "employee_counts": list(EmployeeCountLiteral.__args__),
            "roles": list(RoleLiteral.__args__),
        }

    @staticmethod
    def get_esg_intent_options() -> dict:
        """Return ESG Intent & Drivers question options"""
        return {
            "question1": list(esgIandDQuestion1.__args__),
        }

    @staticmethod
    def get_current_maturity_options() -> dict:
        """Return Current Maturity question options"""
        return {
            "question1": list(CMQuestion1.__args__),
            "question2": list(CMQuestion2.__args__),
            "question3": list(CMQuestion3.__args__),
            "question4": list(CMQuestion4.__args__),
        }

class CompanyBasicsService:
    """Service for company basics operations"""

    @staticmethod
    async def create_company_basics(
        user_id: str,
        data: CompanyBasicsCreate,
        session: AsyncSession
    ) -> CompanyBasics:
        """
        Create company basics for a user.
        
        Args:
            user_id: User ID from JWT token
            data: Company basics data
            session: Database session
        
        Returns:
            Created CompanyBasics object
        
        Raises:
            HTTPException: If user not found or already has company basics
        """
        # Initialize repositories
        user_repo = UserRepository(session)
        company_repo = CompanyBasicsRepository(session)
        
        # 1. Check if user exists
        user = await user_repo.get(user_id)
        if not user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User not found"
            )
        
        # 2. Check if user already has company basics
        existing = await company_repo.get_by_user_id(user_id)
        if existing:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Company basics already exists for this user"
            )
        
        # 3. Allocate ID
        company_basics_id = await allocate_id("COMPANY_BASICS", session)
        if not company_basics_id:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to generate company basics ID"
            )
        
        # 4. Create company basics
        company_basics = CompanyBasics(
            companyBasicsId=company_basics_id,
            userId=user_id,
            **data.model_dump()
        )
        
        # 5. Save to database
        return await company_repo.create(company_basics)
    
    @staticmethod
    async def get_company_basics_by_id(
        company_basics_id: str,
        session: AsyncSession
    ) -> CompanyBasics:
        """
        Fetch company basics by ID.
        
        Args:
            company_basics_id: Company Basics ID
            session: Database session
        
        Returns:
            CompanyBasics object
        
        Raises:
            HTTPException: If company basics not found
        """
        company_repo = CompanyBasicsRepository(session)
        
        company_basics = await company_repo.get_by_id(company_basics_id.strip())
        if not company_basics:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Company basics not found"
            )
        
        return company_basics
    
    @staticmethod
    async def get_company_basics_by_user(
        user_id: str,
        session: AsyncSession
    ) -> CompanyBasics:
        """
        Fetch company basics by user ID.
        
        Args:
            user_id: User ID
            session: Database session
        
        Returns:
            CompanyBasics object
        
        Raises:
            HTTPException: If company basics not found
        """
        company_repo = CompanyBasicsRepository(session)
        
        company_basics = await company_repo.get_by_user_id(user_id.strip())
        if not company_basics:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Company basics not found for this user"
            )
        
        return company_basics
    
    @staticmethod
    async def patch_company_basics(
        user_id: str,
        data: CompanyBasicsUpdate,
        session: AsyncSession
    ) -> CompanyBasics:
        """
        Partially update company basics for a user.
        
        Args:
            user_id: User ID from JWT token
            data: Company basics data to update (partial)
            session: Database session
        
        Returns:
            Updated CompanyBasics object
        
        Raises:
            HTTPException: If company basics not found
        """
        user_id = user_id.strip()
        company_repo = CompanyBasicsRepository(session)
        
        # 1. Fetch existing record
        existing_company_basics = await company_repo.get_by_user_id(user_id)
        if not existing_company_basics:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Company basics not found for this user. Please create it first."
            )
        
        # 2. Apply updates: Get only the fields that were set in the pydantic model
        update_data = data.model_dump(exclude_unset=True)
        
        # 3. Apply updates to the existing model instance
        for key, value in update_data.items():
            setattr(existing_company_basics, key, value)
            
        # 4. Save to database (the repository update method handles updated_at)
        return await company_repo.update(existing_company_basics)
    
class ESGIntentService:
    """Service for ESG Intent operations"""

    @staticmethod
    async def create_esg_intent(
        user_id: str,
        data: ESGIntentCreate,
        session: AsyncSession
    ) -> ESGIntent:
        """
        Create ESG intent for a user.
        
        Args:
            user_id: User ID from JWT token
            data: ESG intent data
            session: Database session
        
        Returns:
            Created ESGIntent object
        
        Raises:
            HTTPException: If user not found or already has ESG intent
        """
        # Trim user_id (defensive programming)
        user_id = user_id.strip()
        
        # Initialize repositories
        user_repo = UserRepository(session)
        esg_intent_repo = ESGIntentRepository(session)
        
        # 1. Check if user exists
        user = await user_repo.get(user_id)
        if not user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User not found"
            )
        
        # 2. Check if user already has ESG intent
        existing = await esg_intent_repo.get_by_user_id(user_id)
        if existing:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="ESG intent already exists for this user"
            )
        
        # 3. Allocate ID
        esg_intent_id = await allocate_id("ESG_INTENT", session)
        if not esg_intent_id:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to generate ESG intent ID"
            )
        
        # 4. Create ESG intent
        esg_intent = ESGIntent(
            esgIntentId=esg_intent_id,
            userId=user_id,
            **data.model_dump()
        )
        
        # 5. Save to database
        return await esg_intent_repo.create(esg_intent)
    
    @staticmethod
    async def get_esg_intent_by_id(
        esg_intent_id: str,
        session: AsyncSession
    ) -> ESGIntent:
        """
        Fetch ESG intent by ID.
        
        Args:
            esg_intent_id: ESG Intent ID
            session: Database session
        
        Returns:
            ESGIntent object
        
        Raises:
            HTTPException: If ESG intent not found
        """
        esg_intent_repo = ESGIntentRepository(session)
        
        esg_intent = await esg_intent_repo.get_by_id(esg_intent_id.strip())
        if not esg_intent:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="ESG intent not found"
            )
        
        return esg_intent
    
    @staticmethod
    async def get_esg_intent_by_user(
        user_id: str,
        session: AsyncSession
    ) -> ESGIntent:
        """
        Fetch ESG intent by user ID.
        
        Args:
            user_id: User ID
            session: Database session
        
        Returns:
            ESGIntent object
        
        Raises:
            HTTPException: If ESG intent not found
        """
        esg_intent_repo = ESGIntentRepository(session)
        
        esg_intent = await esg_intent_repo.get_by_user_id(user_id.strip())
        if not esg_intent:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="ESG intent not found for this user"
            )
        
        return esg_intent
    
    @staticmethod
    async def patch_esg_intent(
        user_id: str,
        data: ESGIntentUpdate,
        session: AsyncSession
    ) -> ESGIntent:
        """
        Partially update ESG intent for a user.
        
        Args:
            user_id: User ID from JWT token
            data: ESG intent data to update (partial)
            session: Database session
        
        Returns:
            Updated ESGIntent object
        
        Raises:
            HTTPException: If ESG intent not found
        """
        user_id = user_id.strip()
        esg_intent_repo = ESGIntentRepository(session)
        
        # 1. Fetch existing record
        existing_esg_intent = await esg_intent_repo.get_by_user_id(user_id)
        if not existing_esg_intent:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="ESG intent not found for this user. Please create it first."
            )
        
        # 2. Apply updates: Get only the fields that were set in the pydantic model
        update_data = data.model_dump(exclude_unset=True)
        
        # 3. Apply updates to the existing model instance
        for key, value in update_data.items():
            setattr(existing_esg_intent, key, value)
            
        # 4. Save to database (the repository update method handles updated_at)
        return await esg_intent_repo.update(existing_esg_intent)


class ESGMaturityService:
    """Service for ESG Maturity operations"""

    @staticmethod
    async def create_esg_maturity(
        user_id: str,
        data: ESGMaturityCreate,
        session: AsyncSession
    ) -> ESGMaturity:
        """
        Create ESG maturity for a user.
        
        Args:
            user_id: User ID from JWT token
            data: ESG maturity data
            session: Database session
        
        Returns:
            Created ESGMaturity object
        
        Raises:
            HTTPException: If user not found or already has ESG maturity
        """
        # Trim user_id (defensive programming)
        user_id = user_id.strip()
        
        # Initialize repositories
        user_repo = UserRepository(session)
        esg_maturity_repo = ESGMaturityRepository(session)
        
        # 1. Check if user exists
        user = await user_repo.get(user_id)
        if not user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User not found"
            )
        
        # 2. Check if user already has ESG maturity
        existing = await esg_maturity_repo.get_by_user_id(user_id)
        if existing:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="ESG maturity already exists for this user"
            )
        
        # 3. Allocate ID
        esg_maturity_id = await allocate_id("ESG_MATURITY", session)
        if not esg_maturity_id:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to generate ESG maturity ID"
            )
        
        # 4. Create ESG maturity
        esg_maturity = ESGMaturity(
            esgMaturityId=esg_maturity_id,
            userId=user_id,
            **data.model_dump()
        )
        
        # 5. Save to database
        return await esg_maturity_repo.create(esg_maturity)
    
    @staticmethod
    async def get_esg_maturity_by_id(
        esg_maturity_id: str,
        session: AsyncSession
    ) -> ESGMaturity:
        """
        Fetch ESG maturity by ID.
        
        Args:
            esg_maturity_id: ESG Maturity ID
            session: Database session
        
        Returns:
            ESGMaturity object
        
        Raises:
            HTTPException: If ESG maturity not found
        """
        esg_maturity_repo = ESGMaturityRepository(session)
        
        esg_maturity = await esg_maturity_repo.get_by_id(esg_maturity_id.strip())
        if not esg_maturity:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="ESG maturity not found"
            )
        
        return esg_maturity
    
    @staticmethod
    async def get_esg_maturity_by_user(
        user_id: str,
        session: AsyncSession
    ) -> ESGMaturity:
        """
        Fetch ESG maturity by user ID.
        
        Args:
            user_id: User ID
            session: Database session
        
        Returns:
            ESGMaturity object
        
        Raises:
            HTTPException: If ESG maturity not found
        """
        esg_maturity_repo = ESGMaturityRepository(session)
        
        esg_maturity = await esg_maturity_repo.get_by_user_id(user_id.strip())
        if not esg_maturity:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="ESG maturity not found for this user"
            )
        
        return esg_maturity
    
    @staticmethod
    async def patch_esg_maturity(
        user_id: str,
        data: ESGMaturityUpdate,
        session: AsyncSession
    ) -> ESGMaturity:
        """
        Partially update ESG maturity for a user.
        
        Args:
            user_id: User ID from JWT token
            data: ESG maturity data to update (partial)
            session: Database session
        
        Returns:
            Updated ESGMaturity object
        
        Raises:
            HTTPException: If ESG maturity not found
        """
        user_id = user_id.strip()
        esg_maturity_repo = ESGMaturityRepository(session)
        
        # 1. Fetch existing record
        existing_esg_maturity = await esg_maturity_repo.get_by_user_id(user_id)
        if not existing_esg_maturity:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="ESG maturity not found for this user. Please create it first."
            )
        
        # 2. Apply updates: Get only the fields that were set in the pydantic model
        update_data = data.model_dump(exclude_unset=True)
        
        # 3. Apply updates to the existing model instance
        for key, value in update_data.items():
            setattr(existing_esg_maturity, key, value)
            
        # 4. Save to database (the repository update method handles updated_at)
        return await esg_maturity_repo.update(existing_esg_maturity)