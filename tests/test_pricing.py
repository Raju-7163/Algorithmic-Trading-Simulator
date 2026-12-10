
import pytest
from unittest.mock import AsyncMock, patch


@pytest.mark.asyncio
async def test_get_price_success(client):
    mock_data = {
        "symbol": "AAPL",
        "price": 250.0,
        "source": "twelve_data",
        "is_stale": False
    }

    with patch(
        "src.api.routes.pricing.get_price",
        new_callable=AsyncMock,
        return_value=mock_data
    ):
        response = await client.get("/pricing/AAPL")

    assert response.status_code == 200
    assert response.json()["symbol"] == "AAPL"
    assert response.json()["price"] == 250.0
    assert response.json()["is_stale"] is False


@pytest.mark.asyncio
async def test_get_price_invalid_symbol(client):
    with patch(
        "src.api.routes.pricing.get_price",
        new_callable=AsyncMock,
        side_effect=ValueError("Symbol cannot be empty")
    ):
        response = await client.get("/pricing/%20")

    assert response.status_code == 400
    assert response.json()["detail"] == "Symbol cannot be empty"


@pytest.mark.asyncio
async def test_get_price_api_failure(client):
    with patch(
        "src.api.routes.pricing.get_price",
        new_callable=AsyncMock,
        side_effect=RuntimeError("Market data API failed")
    ):
        response = await client.get("/pricing/AAPL")

    assert response.status_code == 503
    assert response.json()["detail"] == "Market data API failed"
