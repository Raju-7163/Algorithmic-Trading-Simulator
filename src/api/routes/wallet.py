from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from src.core.database import get_db
from src.models import User
from src.schemas.wallet import WalletResponse, WalletBalanceResponse
from src.services.wallet_service import get_wallet
from src.api.dependencies import get_current_user


router = APIRouter(
    prefix="/wallet",
    tags=["Wallet"]
)


@router.get(
    "/me",
    response_model=WalletResponse
)
async def get_my_wallet(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    wallet = await get_wallet(
        db=db,
        user_id=current_user.id
    )

    if wallet is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Wallet not found"
        )

    return wallet


@router.get(
    "/balance",
    response_model=WalletBalanceResponse
)
async def get_my_wallet_balance(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    wallet = await get_wallet(
        db=db,
        user_id=current_user.id
    )

    if wallet is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Wallet not found"
        )

    return WalletBalanceResponse(
        balance=wallet.balance,
        currency_code=wallet.currency_code
    )