
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from src.models.transaction import Transaction


async def get_user_transactions(
    db: AsyncSession,
    user_id: int
) -> list[Transaction]:
    """
    Retrieve all transactions made by a specific user.
    """

    result = await db.execute(
        select(Transaction)
        .where(Transaction.user_id == user_id)
        .order_by(Transaction.created_at.desc())
    )

    return list(result.scalars().all())
