import pytest
from decimal import Decimal
from unittest.mock import AsyncMock, patch
from types import SimpleNamespace

from src.services.trade_service import (
    validate_trade,
    calculate_trade_cost,
    check_sufficient_balance,
    get_asset_price,
    get_asset,
)

def test_validate_trade_success():
    symbol, quantity, side = validate_trade("aapl", 5, "buy")

    assert symbol == "AAPL"
    assert quantity == Decimal("5")
    assert side == "BUY"


def test_validate_trade_empty_symbol():
    with pytest.raises(ValueError, match="Symbol"):
        validate_trade("", 5, "BUY")


def test_validate_trade_invalid_quantity():
    with pytest.raises(ValueError, match="Quantity"):
        validate_trade("AAPL", 0, "BUY")


def test_validate_trade_invalid_side():
    with pytest.raises(ValueError, match="Trade side"):
        validate_trade("AAPL", 5, "HOLD")


def test_validate_trade_invalid_quantity_string():
    with pytest.raises(ValueError, match="valid number"):
        validate_trade("AAPL", "abc", "BUY")



def test_calculate_trade_cost_success():
    result = calculate_trade_cost(10, 1500)

    assert result == Decimal("15000.00")


def test_calculate_trade_cost_decimal_values():
    result = calculate_trade_cost(5, 2500.50)

    assert result == Decimal("12502.50")


def test_calculate_trade_cost_zero_quantity():
    with pytest.raises(ValueError, match="Quantity"):
        calculate_trade_cost(0, 1500)


def test_calculate_trade_cost_negative_price():
    with pytest.raises(ValueError, match="Price"):
        calculate_trade_cost(5, -100)


def test_calculate_trade_cost_invalid_price():
    with pytest.raises(ValueError, match="valid numbers"):
        calculate_trade_cost(5, "abc")


@pytest.mark.asyncio
@patch("src.services.trade_service.get_wallet", new_callable=AsyncMock)
async def test_check_sufficient_balance_success(mock_get_wallet):
    mock_wallet = AsyncMock()
    mock_wallet.balance = Decimal("10000.00")
    mock_get_wallet.return_value = mock_wallet

    wallet = await check_sufficient_balance(
        db=None,
        user_id=1,
        required_amount=Decimal("5000.00")
    )

    assert wallet.balance == Decimal("10000.00")


@pytest.mark.asyncio
@patch("src.services.trade_service.get_wallet", new_callable=AsyncMock)
async def test_check_sufficient_balance_insufficient(mock_get_wallet):
    mock_wallet = AsyncMock()
    mock_wallet.balance = Decimal("1000.00")
    mock_get_wallet.return_value = mock_wallet

    with pytest.raises(ValueError, match="Insufficient wallet balance"):
        await check_sufficient_balance(
            db=None,
            user_id=1,
            required_amount=Decimal("5000.00")
        )


@pytest.mark.asyncio
@patch("src.services.trade_service.get_wallet", new_callable=AsyncMock)
async def test_check_sufficient_balance_wallet_not_found(mock_get_wallet):
    mock_get_wallet.return_value = None

    with pytest.raises(ValueError, match="Wallet not found"):
        await check_sufficient_balance(
            db=None,
            user_id=1,
            required_amount=Decimal("5000.00")
        )


@pytest.mark.asyncio
@patch("src.services.trade_service.get_price", new_callable=AsyncMock)
async def test_get_asset_price_success(mock_get_price):
    mock_get_price.return_value = {
        "symbol": "AAPL",
        "price": Decimal("250.50"),
        "source": "twelve_data",
        "is_stale": False
    }

    price = await get_asset_price("AAPL")

    assert price == Decimal("250.50")
    mock_get_price.assert_awaited_once_with("AAPL")


@pytest.mark.asyncio
@patch("src.services.trade_service.get_price", new_callable=AsyncMock)
async def test_get_asset_price_zero(mock_get_price):
    mock_get_price.return_value = {
        "symbol": "AAPL",
        "price": Decimal("0")
    }

    with pytest.raises(ValueError, match="Invalid market price"):
        await get_asset_price("AAPL")


@pytest.mark.asyncio
@patch("src.services.trade_service.get_price", new_callable=AsyncMock)
async def test_get_asset_price_negative(mock_get_price):
    mock_get_price.return_value = {
        "symbol": "AAPL",
        "price": Decimal("-100")
    }

    with pytest.raises(ValueError, match="Invalid market price"):
        await get_asset_price("AAPL")


@pytest.mark.asyncio
@patch("src.services.trade_service.get_asset_by_symbol", new_callable=AsyncMock)
async def test_get_asset_success(mock_get_asset):
    mock_asset = SimpleNamespace(
        id=1,
        symbol="AAPL",
        name="Apple Inc."
    )

    mock_get_asset.return_value = mock_asset

    asset = await get_asset(None, "AAPL")

    assert asset.id == 1
    assert asset.symbol == "AAPL"


@pytest.mark.asyncio
@patch("src.services.trade_service.get_asset_by_symbol", new_callable=AsyncMock)
async def test_get_asset_not_found(mock_get_asset):
    mock_get_asset.return_value = None

    with pytest.raises(ValueError, match="Asset 'AAPL' not found"):
        await get_asset(None, "AAPL")


@pytest.mark.asyncio
@patch("src.services.trade_service.get_asset_by_symbol", new_callable=AsyncMock)
async def test_get_asset_calls_service_with_symbol(mock_get_asset):
    mock_get_asset.return_value = SimpleNamespace(
        id=1,
        symbol="AAPL"
    )

    await get_asset(None, "AAPL")

    mock_get_asset.assert_awaited_once_with(None, "AAPL")