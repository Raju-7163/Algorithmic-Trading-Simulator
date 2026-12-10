
from fastapi import APIRouter, HTTPException

from src.services.pricing_service import get_price


router = APIRouter(
    prefix="/pricing",
    tags=["Pricing"]
)


@router.get("/{symbol}")
async def read_price(symbol: str):
    try:
        return await get_price(symbol)

    except ValueError as exc:
        raise HTTPException(
            status_code=400,
            detail=str(exc)
        ) from exc

    except RuntimeError as exc:
        raise HTTPException(
            status_code=503,
            detail=str(exc)
        ) from exc
