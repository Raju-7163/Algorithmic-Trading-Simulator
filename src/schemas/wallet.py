from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict


class WalletResponse(BaseModel):
    id: int
    user_id: int
    balance: Decimal
    currency_code: str
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)

class WalletBalanceResponse(BaseModel):
    balance: Decimal
    currency_code: str