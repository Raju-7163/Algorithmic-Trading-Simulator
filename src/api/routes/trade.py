from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from src.api.dependencies import get_current_user
from src.core.database import get_db
from src.models import User
from src.schemas.trade import TradeRequest, TradeResponse
from src.services.trade_service import execute_trade

router = APIRouter(
    prefix="/trade",
    tags=["Trading"]
)


@router.post("/", response_model=TradeResponse)
async def place_trade(
    trade: TradeRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    try:
        transaction = await execute_trade(
            db=db,
            user_id=current_user.id,
            symbol=trade.symbol,
            quantity=trade.quantity,
            side=trade.side
        )

        return transaction

    except ValueError as e:
        raise HTTPException(
            status_code=400,
            detail=str(e)
        )