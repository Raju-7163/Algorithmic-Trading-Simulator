from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from src.api.dependencies import get_current_user
from src.core.database import get_db
from src.models import User
from src.schemas.portfolio import PortfolioResponse
from src.services.portfolio_service import get_portfolio

router = APIRouter(
    prefix="/portfolio",
    tags=["Portfolio"]
)


@router.get("/", response_model=PortfolioResponse)
async def read_portfolio(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    try:
        return await get_portfolio(db, current_user.id)

    except ValueError as e:
        raise HTTPException(
            status_code=400,
            detail=str(e)
        )