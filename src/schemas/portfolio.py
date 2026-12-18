
from decimal import Decimal

from pydantic import BaseModel


class AssetHoldingResponse(BaseModel):
    symbol: str
    name: str
    quantity: Decimal
    current_price: Decimal
    current_value: Decimal


class PortfolioResponse(BaseModel):
    user_id: int
    cash_balance: Decimal
    currency_code: str
    total_asset_value: Decimal
    total_portfolio_value: Decimal
    holdings: list[AssetHoldingResponse]
