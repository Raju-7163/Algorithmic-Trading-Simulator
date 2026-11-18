from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from src.models import Wallet


async def get_wallet(
    db: AsyncSession,
    user_id: int
) -> Wallet | None:
    """
    Retrieve a wallet using the user's ID.
    """

    result = await db.execute(
        select(Wallet).where(Wallet.user_id == user_id)
    )

    return result.scalar_one_or_none()