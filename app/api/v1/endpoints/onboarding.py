# 16/12/2025: APN reviewed by: ANK
from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession
from app.db.session import get_db
from app.services.onboarding_service import OptionsService, CompanyBasicsService, ESGIntentService, ESGMaturityService
from app.schemas.onboarding import CompanyBasicsCreate, CompanyBasicsResponse, ESGIntentCreate, ESGIntentResponse, ESGMaturityCreate, ESGMaturityResponse
from app.schemas.onboarding import CompanyBasicsUpdate, ESGIntentUpdate, ESGMaturityUpdate
from app.core.dependencies import get_current_user
from typing import Dict

router = APIRouter(prefix="/onboarding", tags=["Onboarding"])

# ==================== Company Basics Endpoints ====================

@router.get("/company-basics/form-options")
async def get_form_options():
    """Get all dropdown options for the onboarding form"""
    return OptionsService.get_form_options()

@router.post(
    "/company-basics",
    response_model=CompanyBasicsResponse,
    status_code=status.HTTP_201_CREATED
)
async def create_company_basics(
    data: CompanyBasicsCreate,
    current_user: Dict = Depends(get_current_user),
    session: AsyncSession = Depends(get_db)
):
    """
    Create company basics for the authenticated user.
    
    Requires authentication (JWT token).
    """
    return await CompanyBasicsService.create_company_basics(
        user_id=current_user["userId"],
        data=data,
        session=session
    )

@router.get(
    "/company-basics/{company_basics_id}",
    response_model=CompanyBasicsResponse
)
async def get_company_basics_by_id(
    company_basics_id: str,
    session: AsyncSession = Depends(get_db)
):
    """
    Get company basics by ID.
    
    Public endpoint - no authentication required.
    """
    return await CompanyBasicsService.get_company_basics_by_id(
        company_basics_id=company_basics_id,
        session=session
    )


@router.get(
    "/company-basics/user/me",
    response_model=CompanyBasicsResponse
)
async def get_my_company_basics(
    current_user: Dict = Depends(get_current_user),
    session: AsyncSession = Depends(get_db)
):
    """
    Get company basics for the authenticated user.
    
    Requires authentication (JWT token).
    """
    return await CompanyBasicsService.get_company_basics_by_user(
        user_id=current_user["userId"],
        session=session
    )

@router.patch(
    "/company-basics",
    response_model=CompanyBasicsResponse,
)
async def patch_company_basics(
    data: CompanyBasicsUpdate,
    current_user: Dict = Depends(get_current_user),
    session: AsyncSession = Depends(get_db)
):
    """
    Update company basics (partial patch) for the authenticated user.
    
    Requires authentication (JWT token).
    """
    return await CompanyBasicsService.patch_company_basics(
        user_id=current_user["userId"],
        data=data,
        session=session
    )

# ==================== ESG Intent Endpoints ====================

@router.get("/esg-intent/question-options")
async def get_esg_intent_options():
    """Get ESG Intent & Drivers question options"""
    return OptionsService.get_esg_intent_options()

@router.post(
    "/esg-intent",
    response_model=ESGIntentResponse,
    status_code=status.HTTP_201_CREATED
)

async def create_esg_intent(
    data: ESGIntentCreate,
    current_user: Dict = Depends(get_current_user),
    session: AsyncSession = Depends(get_db)
):
    """
    Create ESG intent for the authenticated user.
    
    Requires authentication (JWT token).
    """
    return await ESGIntentService.create_esg_intent(
        user_id=current_user["userId"],
        data=data,
        session=session
    )

@router.get(
    "/esg-intent/{esg_intent_id}",
    response_model=ESGIntentResponse
)
async def get_esg_intent_by_id(
    esg_intent_id: str,
    session: AsyncSession = Depends(get_db)
):
    """
    Get ESG intent by ID.
    
    Public endpoint - no authentication required.
    """
    return await ESGIntentService.get_esg_intent_by_id(
        esg_intent_id=esg_intent_id,
        session=session
    )


@router.get(
    "/esg-intent/user/me",
    response_model=ESGIntentResponse
)
async def get_my_esg_intent(
    current_user: Dict = Depends(get_current_user),
    session: AsyncSession = Depends(get_db)
):
    """
    Get ESG intent for the authenticated user.
    
    Requires authentication (JWT token).
    """
    return await ESGIntentService.get_esg_intent_by_user(
        user_id=current_user["userId"],
        session=session
    )

@router.patch(
    "/esg-intent",
    response_model=ESGIntentResponse,
)
async def patch_esg_intent(
    data: ESGIntentUpdate,
    current_user: Dict = Depends(get_current_user),
    session: AsyncSession = Depends(get_db)
):
    """
    Update ESG intent (partial patch) for the authenticated user.
    
    Requires authentication (JWT token).
    """
    return await ESGIntentService.patch_esg_intent(
        user_id=current_user["userId"],
        data=data,
        session=session
    )

# ==================== ESG Maturity Endpoints ====================

@router.get("/current-maturity/question-options")
async def get_current_maturity_options():
    """Get Current Maturity question options"""
    return OptionsService.get_current_maturity_options()

@router.post(
    "/esg-maturity",
    response_model=ESGMaturityResponse,
    status_code=status.HTTP_201_CREATED
)
async def create_esg_maturity(
    data: ESGMaturityCreate,
    current_user: Dict = Depends(get_current_user),
    session: AsyncSession = Depends(get_db)
):
    """
    Create ESG maturity assessment for the authenticated user.
    
    Requires authentication (JWT token).
    """
    return await ESGMaturityService.create_esg_maturity(
        user_id=current_user["userId"],
        data=data,
        session=session
    )

@router.get(
    "/esg-maturity/{esg_maturity_id}",
    response_model=ESGMaturityResponse
)
async def get_esg_maturity_by_id(
    esg_maturity_id: str,
    session: AsyncSession = Depends(get_db)
):
    """
    Get ESG maturity by ID.
    
    Public endpoint - no authentication required.
    """
    return await ESGMaturityService.get_esg_maturity_by_id(
        esg_maturity_id=esg_maturity_id,
        session=session
    )


@router.get(
    "/esg-maturity/user/me",
    response_model=ESGMaturityResponse
)
async def get_my_esg_maturity(
    current_user: Dict = Depends(get_current_user),
    session: AsyncSession = Depends(get_db)
):
    """
    Get ESG maturity for the authenticated user.
    
    Requires authentication (JWT token).
    """
    return await ESGMaturityService.get_esg_maturity_by_user(
        user_id=current_user["userId"],
        session=session
    )

@router.patch(
    "/esg-maturity",
    response_model=ESGMaturityResponse,
)
async def patch_esg_maturity(
    data: ESGMaturityUpdate,
    current_user: Dict = Depends(get_current_user),
    session: AsyncSession = Depends(get_db)
):
    """
    Update ESG maturity assessment (partial patch) for the authenticated user.
    
    Requires authentication (JWT token).
    """
    return await ESGMaturityService.patch_esg_maturity(
        user_id=current_user["userId"],
        data=data,
        session=session
    )