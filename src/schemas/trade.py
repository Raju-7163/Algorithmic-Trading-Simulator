
from decimal import Decimal
from typing import Literal
from datetime import datetime

from pydantic import BaseModel,ConfigDict, Field


class TradeRequest(BaseModel):
    symbol: str = Field(min_length=1, max_length=20)
    quantity: Decimal = Field(gt=0)
    side: Literal["BUY", "SELL"]

class TradeResponse(BaseModel):
    id: int
    user_id: int
    asset_id: int
    transaction_type: str
    quantity: Decimal
    price_per_unit: Decimal
    total_amount: Decimal
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
