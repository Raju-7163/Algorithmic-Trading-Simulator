
import pytest
import time
from unittest.mock import AsyncMock, patch

from src.services.pricing_service import (
    get_price,
    get_cached_price,
    save_cached_price,
    get_fallback_price,
    _price_cache
)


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

        assert result["symbol"] == "AAPL"
    assert result["price"] == 250.0
    assert result["is_stale"] is False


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

    

@pytest.mark.asyncio
async def test_get_price_normalizes_symbol():
    with patch(
        "src.services.pricing_service.fetch_price",
        new_callable=AsyncMock
    ) as mock_fetch:

        mock_fetch.return_value = {
            "symbol": "AAPL",
            "price": 250.0
        }

        result = await get_price(" aapl ")

        mock_fetch.assert_called_once_with("AAPL")

        assert result["price"] == 250.0


@pytest.mark.asyncio
async def test_get_price_case_insensitive_cache():
    mock_data = {
        "symbol": "AAPL",
        "price": 250.0
    }

    with patch(
        "src.services.pricing_service.fetch_price",
        new_callable=AsyncMock,
        return_value=mock_data
    ) as mock_fetch:

        await get_price("aapl")
        result = await get_price("AAPL")

        assert result["source"] == "cache"
        assert result["price"] == 250.0
        assert mock_fetch.call_count == 1


@pytest.mark.asyncio
async def test_get_price_cache_expiration():
    first_price = {
        "symbol": "AAPL",
        "price": 250.0
    }

    second_price = {
        "symbol": "AAPL",
        "price": 260.0
    }

    with patch(
        "src.services.pricing_service.fetch_price",
        new_callable=AsyncMock,
        side_effect=[first_price, second_price]
    ) as mock_fetch:

        await get_price("AAPL")

        # Expire the cache manually
        _price_cache["AAPL"] = (
            first_price.copy(),
            time.monotonic() - 31
        )

        result = await get_price("AAPL")

        assert result["price"] == 260.0
        assert mock_fetch.call_count == 2


@pytest.mark.asyncio
async def test_get_price_multiple_symbols_cache():
    aapl_data = {
        "symbol": "AAPL",
        "price": 250.0
    }

    tsla_data = {
        "symbol": "TSLA",
        "price": 300.0
    }

    with patch(
        "src.services.pricing_service.fetch_price",
        new_callable=AsyncMock,
        side_effect=[aapl_data, tsla_data]
    ) as mock_fetch:

        aapl_result = await get_price("AAPL")
        tsla_result = await get_price("TSLA")

        # Both symbols should have separate cache entries
        assert _price_cache["AAPL"][0]["price"] == 250.0
        assert _price_cache["TSLA"][0]["price"] == 300.0

        # Both API calls should happen only once
        assert mock_fetch.call_count == 2

        assert aapl_result["price"] == 250.0
        assert tsla_result["price"] == 300.0


@pytest.mark.asyncio
async def test_get_price_api_failure_preserves_cache():
    old_price = {
        "symbol": "AAPL",
        "price": 250.0
    }

    _price_cache["AAPL"] = (
        old_price.copy(),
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
    assert _price_cache["AAPL"][0]["price"] == 250.0


def test_get_cached_price():
    mock_data = {
        "symbol": "AAPL",
        "price": 250.0
    }

    save_cached_price("AAPL", mock_data)

    result = get_cached_price("AAPL")

    assert result[0]["price"] == 250.0


def test_save_cached_price():
    mock_data = {
        "symbol": "AAPL",
        "price": 250.0
    }

    save_cached_price("AAPL", mock_data)

    assert _price_cache["AAPL"][0] == mock_data


def test_get_fallback_price():
    cached_data = (
        {
            "symbol": "AAPL",
            "price": 250.0
        },
        time.monotonic() - 31
    )

    result = get_fallback_price(cached_data)

    assert result["price"] == 250.0
    assert result["source"] == "cache_fallback"
    assert result["is_stale"] is True








