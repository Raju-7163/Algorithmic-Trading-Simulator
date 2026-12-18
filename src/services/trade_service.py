from src.services.wallet_service import get_wallet
from src.services.pricing_service import get_price
from src.services.asset_service import get_asset_by_symbol


def validate_trade(symbol: str, quantity, side: str):
    # Validate symbol
    if not isinstance(symbol, str) or not symbol.strip():
        raise ValueError("Symbol must be a valid string")

    symbol = symbol.strip().upper()

    # Validate quantity
    try:
        quantity = Decimal(str(quantity))
    except (InvalidOperation, ValueError, TypeError):
        raise ValueError("Quantity must be a valid number")

    if not quantity.is_finite() or quantity <= 0:
        raise ValueError("Quantity must be greater than zero")

    # Validate trade side
    side = side.strip().upper() if isinstance(side, str) else ""

    if side not in ("BUY", "SELL"):
        raise ValueError("Trade side must be BUY or SELL")

    return symbol, quantity, side


from decimal import Decimal, InvalidOperation


def calculate_trade_cost(quantity, price):
    try:
        quantity = Decimal(str(quantity))
        price = Decimal(str(price))
    except (InvalidOperation, ValueError, TypeError):
        raise ValueError("Quantity and price must be valid numbers")

    if not quantity.is_finite() or quantity <= 0:
        raise ValueError("Quantity must be greater than zero")

    if not price.is_finite() or price <= 0:
        raise ValueError("Price must be greater than zero")

    total_cost = quantity * price

    return total_cost.quantize(Decimal("0.01"))

async def check_sufficient_balance(db, user_id: int, required_amount: Decimal):
    wallet = await get_wallet(db, user_id)

    if wallet is None:
        raise ValueError("Wallet not found")

    if wallet.balance < required_amount:
        raise ValueError("Insufficient wallet balance")

    return wallet

async def get_asset_price(symbol: str) -> Decimal:
    price_data = await get_price(symbol)

    price = Decimal(str(price_data["price"]))

    if not price.is_finite() or price <= 0:
        raise ValueError("Invalid market price")

    return price

async def get_asset(db, symbol: str):
    asset = await get_asset_by_symbol(db, symbol)

    if asset is None:
        raise ValueError(f"Asset '{symbol}' not found")

    return asset