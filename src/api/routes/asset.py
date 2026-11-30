
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from src.core.database import get_db
from src.schemas.asset import AssetCreate, AssetUpdate, AssetResponse
from src.services.asset_service import (
    create_asset,
    get_all_assets,
    get_asset_by_id,
    get_asset_by_symbol,
    update_asset
)

router = APIRouter(
    prefix="/assets",
    tags=["Assets"]
)


@router.post(
    "/",
    response_model=AssetResponse,
    status_code=status.HTTP_201_CREATED
)
async def create_new_asset(
    asset_data: AssetCreate,
    db: AsyncSession = Depends(get_db)
):
    existing_asset = await get_asset_by_symbol(
        db, asset_data.symbol
    )

    if existing_asset:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Asset already exists"
        )

    return await create_asset(db, asset_data)


@router.get(
    "/",
    response_model=list[AssetResponse]
)
async def read_all_assets(
    db: AsyncSession = Depends(get_db)
):
    return await get_all_assets(db)


@router.get(
    "/{asset_id}",
    response_model=AssetResponse
)
async def read_asset_by_id(
    asset_id: int,
    db: AsyncSession = Depends(get_db)
):
    asset = await get_asset_by_id(db, asset_id)

    if asset is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Asset not found"
        )

    return asset


@router.put(
    "/{asset_id}",
    response_model=AssetResponse
)
async def update_existing_asset(
    asset_id: int,
    asset_data: AssetUpdate,
    db: AsyncSession = Depends(get_db)
):
    asset = await get_asset_by_id(db, asset_id)

    if asset is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Asset not found"
        )

    return await update_asset(db, asset, asset_data)


