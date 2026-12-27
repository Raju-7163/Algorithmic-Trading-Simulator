import pytest

from unittest.mock import AsyncMock, patch


@pytest.mark.asyncio
async def test_trade_unauthorized(client):
    response = await client.post(
        "/trade/",
        json={
            "symbol": "AAPL",
            "quantity": 1,
            "side": "BUY"
        }
    )

    assert response.status_code == 401


@pytest.mark.asyncio
async def test_buy_trade_success(client):
    user_data = {
        "email": "trade@example.com",
        "password": "StrongPassword123"
    }

    # Register user
    await client.post("/auth/register", json=user_data)

    # Login user
    login_response = await client.post(
        "/auth/login",
        json=user_data
    )

    token = login_response.json()["access_token"]

    # Create asset
    await client.post(
        "/assets/",
        json={
            "symbol": "TCS",
            "name": "Tata Consultancy Services",
            "asset_type": "STOCK"
        }
    )

    # Mock market price
    with patch(
        "src.services.trade_service.get_price",
        new_callable=AsyncMock,
        return_value={"price": "3500.00"}
    ):
        response = await client.post(
            "/trade/",
            json={
                "symbol": "TCS",
                "quantity": 2,
                "side": "BUY"
            },
            headers={
                "Authorization": f"Bearer {token}"
            }
        )

    assert response.status_code == 200


@pytest.mark.asyncio
@pytest.mark.parametrize("quantity", [0, -1, -5])
async def test_trade_invalid_quantity(client, quantity):
    user_data = {
        "email": "invalid@example.com",
        "password": "StrongPassword123"
    }

    # Register user
    await client.post("/auth/register", json=user_data)

    # Login user
    login_response = await client.post(
        "/auth/login",
        json=user_data
    )

    token = login_response.json()["access_token"]

    # Send invalid quantity
    response = await client.post(
        "/trade/",
        json={
            "symbol": "TCS",
            "quantity": quantity,
            "side": "BUY"
        },
        headers={
            "Authorization": f"Bearer {token}"
        }
    )

    assert response.status_code == 422
@pytest.mark.asyncio
async def test_sell_insufficient_holdings(client):
    user_data = {
        "email": "selltest@example.com",
        "password": "StrongPassword123"
    }

    # Register user
    await client.post("/auth/register", json=user_data)

    # Login user
    login_response = await client.post(
        "/auth/login",
        json=user_data
    )

    token = login_response.json()["access_token"]

    # Create asset
    await client.post(
        "/assets/",
        json={
            "symbol": "TCS",
            "name": "Tata Consultancy Services",
            "asset_type": "STOCK"
        }
    )

    # Mock market price
    with patch(
        "src.services.trade_service.get_price",
        new_callable=AsyncMock,
        return_value={"price": "3500.00"}
    ):
        response = await client.post(
            "/trade/",
            json={
                "symbol": "TCS",
                "quantity": 1,
                "side": "SELL"
            },
            headers={
                "Authorization": f"Bearer {token}"
            }
        )

    assert response.status_code == 400
@pytest.mark.asyncio
async def test_buy_insufficient_balance(client):
    user_data = {
        "email": "balancetest@example.com",
        "password": "StrongPassword123"
    }

    # Register user
    await client.post("/auth/register", json=user_data)

    # Login user
    login_response = await client.post(
        "/auth/login",
        json=user_data
    )

    token = login_response.json()["access_token"]

    # Create asset
    await client.post(
        "/assets/",
        json={
            "symbol": "TCS",
            "name": "Tata Consultancy Services",
            "asset_type": "STOCK"
        }
    )

    # Mock market price
    with patch(
        "src.services.trade_service.get_price",
        new_callable=AsyncMock,
        return_value={"price": "3500.00"}
    ):
        response = await client.post(
            "/trade/",
            json={
                "symbol": "TCS",
                "quantity": 100,
                "side": "BUY"
            },
            headers={
                "Authorization": f"Bearer {token}"
            }
        )

    assert response.status_code == 400


