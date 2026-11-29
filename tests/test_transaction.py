import pytest
from pydantic import ValidationError

from src.schemas.transaction import TransactionCreate


def test_valid_buy_transaction():
    transaction = TransactionCreate(
        asset_id=1,
        transaction_type="BUY",
        quantity=10
    )

    assert transaction.asset_id == 1
    assert transaction.transaction_type == "BUY"


def test_valid_sell_transaction():
    transaction = TransactionCreate(
        asset_id=1,
        transaction_type="SELL",
        quantity=10
    )

    assert transaction.transaction_type == "SELL"


def test_invalid_asset_id():
    with pytest.raises(ValidationError):
        TransactionCreate(
            asset_id=0,
            transaction_type="BUY",
            quantity=10
        )


def test_invalid_transaction_type():
    with pytest.raises(ValidationError):
        TransactionCreate(
            asset_id=1,
            transaction_type="HOLD",
            quantity=10
        )


def test_invalid_quantity():
    with pytest.raises(ValidationError):
        TransactionCreate(
            asset_id=1,
            transaction_type="BUY",
            quantity=0
        )


from unittest.mock import AsyncMock, MagicMock

from src.services.transaction_service import get_user_transactions


@pytest.mark.asyncio
async def test_get_user_transactions():
    db = AsyncMock()

    transaction1 = MagicMock()
    transaction2 = MagicMock()

    mock_result = MagicMock()
    mock_result.scalars.return_value.all.return_value = [
        transaction1,
        transaction2
    ]

    db.execute.return_value = mock_result

    result = await get_user_transactions(db, user_id=1)

    assert len(result) == 2
    assert result[0] == transaction1
    assert result[1] == transaction2

    db.execute.assert_awaited_once()
