from decimal import Decimal, InvalidOperation

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from src.models import Wallet, AssetHolding
from src.db.transaction_manager import lock_wallet


async def get_wallet(
    db: AsyncSession,
    user_id: int,
) -> Wallet | None:
    result = await db.execute(
        select(Wallet).where(Wallet.user_id == user_id)
    )
    return result.scalar_one_or_none()


async def update_wallet_balance(
    db: AsyncSession,
    user_id: int,
    amount: Decimal,
) -> Wallet:
    try:
        amount = Decimal(str(amount))
    except (InvalidOperation, TypeError, ValueError):
        raise ValueError("Invalid wallet amount")

    if not amount.is_finite():
        raise ValueError("Invalid wallet amount")

    wallet = await lock_wallet(db, user_id)

    new_balance = wallet.balance + amount

    if new_balance < Decimal("0"):
        raise ValueError("Insufficient wallet balance")

    wallet.balance = new_balance

    await db.flush()

    return wallet
async def update_asset_balance(
    db: AsyncSession,
    user_id: int,
    asset_id: int,
    quantity: Decimal,
    side: str,
) -> AssetHolding:

    try:
        quantity = Decimal(str(quantity))
    except (InvalidOperation, TypeError, ValueError):
        raise ValueError("Invalid asset quantity")

    if not quantity.is_finite() or quantity <= 0:
        raise ValueError("Invalid asset quantity")

    side = side.upper()

    if side not in ("BUY", "SELL"):
        raise ValueError("Invalid trade side")

    await lock_wallet(db, user_id)

    result = await db.execute(
        select(AssetHolding)
        .where(
            AssetHolding.user_id == user_id,
            AssetHolding.asset_id == asset_id,
        )
        .with_for_update()
    )

    holding = result.scalar_one_or_none()

    if holding is None:
        if side == "SELL":
            raise ValueError("Insufficient asset quantity")

        holding = AssetHolding(
            user_id=user_id,
            asset_id=asset_id,
            quantity=quantity,
        )
        db.add(holding)

    elif side == "BUY":
        holding.quantity += quantity

    else:
        if holding.quantity < quantity:
            raise ValueError("Insufficient asset quantity")

        holding.quantity -= quantity

    await db.flush()

    return holding
