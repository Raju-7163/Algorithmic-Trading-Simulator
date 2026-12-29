import pytest
from decimal import Decimal
from unittest.mock import patch, AsyncMock


@pytest.mark.asyncio
async def test_portfolio_unauthorized(client):
    response = await client.get("/portfolio/")

    assert response.status_code == 401


@pytest.mark.asyncio
async def test_portfolio_empty(client):
    user_data = {
        "email": "portfolio@example.com",
        "password": "StrongPassword123"
    }

    await client.post("/auth/register", json=user_data)

    login_response = await client.post(
        "/auth/login",
        json=user_data
    )

    token = login_response.json()["access_token"]

    response = await client.get(
        "/portfolio/",
        headers={
            "Authorization": f"Bearer {token}"
        }
    )

    assert response.status_code == 200

    data = response.json()

    assert data["holdings"] == []
    assert float(data["total_asset_value"]) == 0


@pytest.mark.asyncio
async def test_portfolio_with_holdings(client):
    user_data = {
        "email": "holdings@example.com",
        "password": "StrongPassword123"
    }

    await client.post("/auth/register", json=user_data)

    login_response = await client.post(
        "/auth/login",
        json=user_data
    )

    token = login_response.json()["access_token"]

    headers = {
        "Authorization": f"Bearer {token}"
    }

    await client.post(
        "/assets/",
        json={
            "symbol": "TCS",
            "name": "Tata Consultancy Services",
            "asset_type": "STOCK"
        }
    )

    with patch(
        "src.services.trade_service.get_price",
        new_callable=AsyncMock,
        return_value={"price": "3500.00"}
    ):
        trade_response = await client.post(
            "/trade/",
            json={
                "symbol": "TCS",
                "quantity": 2,
                "side": "BUY"
            },
            headers=headers
        )

    assert trade_response.status_code == 200

    with patch(
        "src.services.portfolio_service.get_price",
        new_callable=AsyncMock,
        return_value={"price": "3500.00"}
    ):
        response = await client.get(
            "/portfolio/",
            headers=headers
        )

    assert response.status_code == 200

    data = response.json()

    assert len(data["holdings"]) == 1
    assert data["holdings"][0]["symbol"] == "TCS"
    assert float(data["holdings"][0]["quantity"]) == 2
    assert float(data["holdings"][0]["current_price"]) == 3500
    assert float(data["total_asset_value"]) == 7000


@pytest.mark.asyncio
async def test_portfolio_after_sell(client):
    user_data = {
        "email": "sell@example.com",
        "password": "StrongPassword123"
    }

    await client.post("/auth/register", json=user_data)

    login_response = await client.post(
        "/auth/login",
        json=user_data
    )

    token = login_response.json()["access_token"]

    headers = {
        "Authorization": f"Bearer {token}"
    }

    # Create asset
    await client.post(
        "/assets/",
        json={
            "symbol": "TCS",
            "name": "Tata Consultancy Services",
            "asset_type": "STOCK"
        }
    )

    # Mock trade and portfolio prices
    with patch(
        "src.services.trade_service.get_price",
        new_callable=AsyncMock,
        return_value={"price": "3500.00"}
    ), patch(
        "src.services.portfolio_service.get_price",
        new_callable=AsyncMock,
        return_value={"price": "3500.00"}
    ):
        # BUY 2 shares
        buy_response = await client.post(
            "/trade/",
            json={
                "symbol": "TCS",
                "quantity": 2,
                "side": "BUY"
            },
            headers=headers
        )

        assert buy_response.status_code == 200

        # Get portfolio before SELL
        before_response = await client.get(
            "/portfolio/",
            headers=headers
        )

        assert before_response.status_code == 200

        before_data = before_response.json()

        # SELL 1 share
        sell_response = await client.post(
            "/trade/",
            json={
                "symbol": "TCS",
                "quantity": 1,
                "side": "SELL"
            },
            headers=headers
        )

        assert sell_response.status_code == 200

        # Get portfolio after SELL
        response = await client.get(
            "/portfolio/",
            headers=headers
        )

    assert response.status_code == 200

    data = response.json()

    assert len(data["holdings"]) == 1

    holding = data["holdings"][0]

    assert holding["symbol"] == "TCS"
    assert Decimal(str(holding["quantity"])) == Decimal("1")
    assert Decimal(str(holding["current_value"])) == Decimal("3500")
    assert Decimal(str(data["total_asset_value"])) == Decimal("3500")

    assert Decimal(str(data["cash_balance"])) == (
        Decimal(str(before_data["cash_balance"])) + Decimal("3500")
    )

    assert Decimal(str(data["total_portfolio_value"])) == (
        Decimal(str(data["cash_balance"])) + Decimal("3500")
    )