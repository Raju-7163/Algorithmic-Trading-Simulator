
from datetime import datetime
from decimal import Decimal
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class TransactionCreate(BaseModel):
    asset_id: int = Field(gt=0)
    transaction_type: Literal["BUY", "SELL"]
    quantity: Decimal = Field(gt=0)


class TransactionResponse(BaseModel):
    id: int
    user_id: int
    asset_id: int
    transaction_type: str
    quantity: Decimal
    price_per_unit: Decimal
    total_amount: Decimal
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)

