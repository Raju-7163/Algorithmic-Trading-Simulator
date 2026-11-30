
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from src.models.asset import Asset


async def create_asset(
    db: AsyncSession,
    asset_data
) -> Asset:
    asset = Asset(
        symbol=asset_data.symbol.upper(),
        name=asset_data.name,
        asset_type=asset_data.asset_type
    )

    db.add(asset)
    await db.commit()
    await db.refresh(asset)

    return asset


async def get_all_assets(
    db: AsyncSession
) -> list[Asset]:
    result = await db.execute(
        select(Asset).order_by(Asset.id)
    )

    return list(result.scalars().all())


async def get_asset_by_id(
    db: AsyncSession,
    asset_id: int
) -> Asset | None:
    result = await db.execute(
        select(Asset).where(Asset.id == asset_id)
    )

    return result.scalar_one_or_none()


async def get_asset_by_symbol(
    db: AsyncSession,
    symbol: str
) -> Asset | None:
    result = await db.execute(
        select(Asset).where(Asset.symbol == symbol.upper())
    )

    return result.scalar_one_or_none()


async def update_asset(
    db: AsyncSession,
    asset: Asset,
    asset_data
) -> Asset:
    update_data = asset_data.model_dump(exclude_unset=True)

    for field, value in update_data.items():
        if field == "symbol":
            value = value.upper()

        setattr(asset, field, value)

    await db.commit()
    await db.refresh(asset)

    return asset


