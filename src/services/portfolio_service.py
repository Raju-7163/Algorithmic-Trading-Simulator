from decimal import Decimal

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from src.models import AssetHolding
from src.schemas.portfolio import (
    AssetHoldingResponse,
    PortfolioResponse,
)
from src.services.wallet_service import get_wallet
from src.services.pricing_service import get_price


async def get_portfolio(
    db: AsyncSession,
    user_id: int,
) -> PortfolioResponse:

    wallet = await get_wallet(db, user_id)

    if wallet is None:
        raise ValueError("Wallet not found")

    result = await db.execute(
        select(AssetHolding)
        .options(selectinload(AssetHolding.asset))
        .where(
            AssetHolding.user_id == user_id,
            AssetHolding.quantity > 0,
        )
    )

    holdings = result.scalars().all()

    holdings_list = []
    total_asset_value = Decimal("0.00")

    for holding in holdings:
        price_data = await get_price(holding.asset.symbol)

        current_price = Decimal(str(price_data["price"]))
        current_value = holding.quantity * current_price

        total_asset_value += current_value

        holdings_list.append(
            AssetHoldingResponse(
                symbol=holding.asset.symbol,
                name=holding.asset.name,
                quantity=holding.quantity,
                current_price=current_price,
                current_value=current_value,
            )
        )

    return PortfolioResponse(
        user_id=user_id,
        cash_balance=wallet.balance,
        currency_code=wallet.currency_code,
        total_asset_value=total_asset_value,
        total_portfolio_value=wallet.balance + total_asset_value,
        holdings=holdings_list,
    )