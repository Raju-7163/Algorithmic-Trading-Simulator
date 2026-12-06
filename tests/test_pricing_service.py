
import pytest
import time
from unittest.mock import AsyncMock, patch

from src.services.pricing_service import get_price, _price_cache


@pytest.fixture(autouse=True)
def clear_cache():
    _price_cache.clear()
    yield
    _price_cache.clear()


@pytest.mark.asyncio
async def test_get_price_success():
    mock_data = {
        "symbol": "AAPL",
        "price": 250.0
    }

    with patch(
        "src.services.pricing_service.fetch_price",
        new_callable=AsyncMock,
        return_value=mock_data
    ):
        result = await get_price("AAPL")

    assert result == mock_data


@pytest.mark.asyncio
async def test_get_price_uses_cache():
    mock_data = {
        "symbol": "AAPL",
        "price": 250.0
    }

    with patch(
        "src.services.pricing_service.fetch_price",
        new_callable=AsyncMock,
        return_value=mock_data
    ) as mock_fetch:

        await get_price("AAPL")
        result = await get_price("AAPL")

        assert result["source"] == "cache"
        assert mock_fetch.call_count == 1



@pytest.mark.asyncio
async def test_get_price_cache_fallback():
    mock_data = {
        "symbol": "AAPL",
        "price": 250.0
    }

    with patch(
        "src.services.pricing_service.fetch_price",
        new_callable=AsyncMock,
        return_value=mock_data
    ):
        await get_price("AAPL")

    # Expire the cached price
    _price_cache["AAPL"] = (
        mock_data.copy(),
        time.monotonic() - 31
    )

    with patch(
        "src.services.pricing_service.fetch_price",
        new_callable=AsyncMock,
        side_effect=RuntimeError("API failed")
    ):
        result = await get_price("AAPL")

    assert result["price"] == 250.0
    assert result["source"] == "cache_fallback"



@pytest.mark.asyncio
async def test_get_price_empty_symbol():
    with pytest.raises(ValueError, match="Symbol cannot be empty"):
        await get_price("")


@pytest.mark.asyncio
async def test_get_price_api_failure_without_cache():

    with patch(
        "src.services.pricing_service.fetch_price",
        new_callable=AsyncMock,
        side_effect=RuntimeError("API failed")
    ):
        with pytest.raises(RuntimeError, match="API failed"):
            await get_price("AAPL")        


