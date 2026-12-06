
import pytest
import httpx
from decimal import Decimal
from unittest.mock import AsyncMock, patch

from src.services.market_data_client import fetch_price
from src.core.config import settings

@pytest.fixture(autouse=True)
def mock_api_key(monkeypatch):
    monkeypatch.setattr(
        settings,
        "TWELVE_DATA_API_KEY",
        "test-api-key"
    )


def create_mock_response(status_code, json_data):
    request = httpx.Request(
        "GET",
        "https://api.twelvedata.com/price"
    )

    return httpx.Response(
        status_code,
        json=json_data,
        request=request
    )


@pytest.mark.asyncio
async def test_fetch_price_success():
    mock_response = create_mock_response(
        200,
        {"price": "250.50"}
    )

    with patch(
        "src.services.market_data_client.httpx.AsyncClient"
    ) as mock_client:

        mock_client.return_value.__aenter__.return_value.get = AsyncMock(
            return_value=mock_response
        )

        result = await fetch_price("AAPL")

        assert result["symbol"] == "AAPL"
        assert result["price"] == Decimal("250.50")
        assert result["source"] == "twelve_data"


@pytest.mark.asyncio
async def test_fetch_price_empty_symbol():
    with pytest.raises(ValueError, match="Symbol cannot be empty"):
        await fetch_price("")


@pytest.mark.asyncio
async def test_fetch_price_missing_api_key():
    with patch.object(settings, "TWELVE_DATA_API_KEY", None):
        with pytest.raises(RuntimeError, match="API key is not configured"):
            await fetch_price("AAPL")


@pytest.mark.asyncio
async def test_fetch_price_invalid_response():
    mock_response = create_mock_response(
        200,
        {"message": "Invalid symbol"}
    )

    with patch(
        "src.services.market_data_client.httpx.AsyncClient"
    ) as mock_client:

        mock_client.return_value.__aenter__.return_value.get = AsyncMock(
            return_value=mock_response
        )

        with pytest.raises(RuntimeError, match="Price information is missing"):
            await fetch_price("INVALID")


@pytest.mark.asyncio
async def test_fetch_price_rate_limit():
    mock_response = create_mock_response(
        429,
        {"message": "Rate limit exceeded"}
    )

    with patch(
        "src.services.market_data_client.httpx.AsyncClient"
    ) as mock_client:

        mock_client.return_value.__aenter__.return_value.get = AsyncMock(
            return_value=mock_response
        )

        with pytest.raises(RuntimeError, match="rate limit exceeded"):
            await fetch_price("AAPL")


@pytest.mark.asyncio
async def test_fetch_price_timeout():
    with patch(
        "src.services.market_data_client.httpx.AsyncClient"
    ) as mock_client:

        mock_client.return_value.__aenter__.return_value.get = AsyncMock(
            side_effect=httpx.TimeoutException("Request timed out")
        )

        with pytest.raises(RuntimeError, match="timed out"):
            await fetch_price("AAPL")
