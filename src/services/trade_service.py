from decimal import Decimal, InvalidOperation

from src.services.wallet_service import (
    get_wallet,
    update_wallet_balance,
    update_asset_balance,
)

from src.db.transaction_manager import (
    create_transaction,
    commit_transaction,
    rollback_transaction,
)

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


async def process_buy_order(
    db,
    user_id: int,
    asset,
    quantity: Decimal,
    price: Decimal,
    total_cost: Decimal,
):
    # Deduct money from the user's wallet
    await update_wallet_balance(db, user_id, -total_cost)

    # Add the purchased quantity to the user's asset holdings
    await update_asset_balance(
        db,
        user_id,
        asset.id,
        quantity,
        "BUY",
    )

    # Create a transaction record
    transaction = await create_transaction(
        db,
        user_id,
        asset.id,
        "BUY",
        quantity,
        price,
        total_cost,
    )

    return transaction

async def process_sell_order(
    db,
    user_id: int,
    asset,
    quantity: Decimal,
    price: Decimal,
    total_amount: Decimal,
):
    # Deduct the sold quantity from user's asset holdings
    await update_asset_balance(
        db,
        user_id,
        asset.id,
        quantity,
        "SELL",
    )

    # Add the sale amount to the user's wallet
    await update_wallet_balance(db, user_id, total_amount)

    # Create a transaction record
    transaction = await create_transaction(
        db,
        user_id,
        asset.id,
        "SELL",
        quantity,
        price,
        total_amount,
    )

    return transaction


async def execute_trade(
    db,
    user_id: int,
    symbol: str,
    quantity,
    side: str,
):
    try:
        # Step 1: Validate trade details
        symbol, quantity, side = validate_trade(
            symbol,
            quantity,
            side,
        )

        # Step 2: Get the asset from database
        asset = await get_asset(db, symbol)

        # Step 3: Get current market price
        price = await get_asset_price(symbol)

        # Step 4: Calculate total trade amount
        total_amount = calculate_trade_cost(quantity, price)

        # Step 5: Process BUY or SELL order
        if side == "BUY":
            transaction = await process_buy_order(
                db,
                user_id,
                asset,
                quantity,
                price,
                total_amount,
            )

        else:
            transaction = await process_sell_order(
                db,
                user_id,
                asset,
                quantity,
                price,
                total_amount,
            )

        # Step 6: Commit all database changes
        await commit_transaction(db)

        # Step 7: Refresh transaction from database
        await db.refresh(transaction)

        return transaction

    except Exception:
        # If anything fails, undo all database changes
        await rollback_transaction(db)
        raise