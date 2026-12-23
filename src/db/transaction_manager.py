
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from src.models import Wallet, Transaction


async def lock_wallet(
    db: AsyncSession,
    user_id: int,
) -> Wallet:
    """
    Retrieve and lock a user's wallet for update.
    """

    result = await db.execute(
        select(Wallet)
        .where(Wallet.user_id == user_id)
        .with_for_update()
    )

    wallet = result.scalar_one_or_none()

    if wallet is None:
        raise ValueError("Wallet not found")

    return wallet


async def create_transaction(
    db: AsyncSession,
    user_id: int,
    asset_id: int,
    transaction_type: str,
    quantity,
    price_per_unit,
    total_amount,
) -> Transaction:
    """
    Create a transaction ledger entry.

    Does not commit independently.
    """

    if transaction_type not in ("BUY", "SELL"):
        raise ValueError("Invalid transaction type")

    transaction = Transaction(
        user_id=user_id,
        asset_id=asset_id,
        transaction_type=transaction_type,
        quantity=quantity,
        price_per_unit=price_per_unit,
        total_amount=total_amount,
    )

    db.add(transaction)

    await db.flush()

    return transaction


async def commit_transaction(db: AsyncSession) -> None:
    """
    Commit all successful trade operations.
    Called by TradeService only.
    """

    await db.commit()


async def rollback_transaction(db: AsyncSession) -> None:
    """
    Roll back all operations when a trade fails.
    """

    await db.rollback()
