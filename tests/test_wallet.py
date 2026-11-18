import pytest


@pytest.mark.asyncio
async def test_get_wallet_details(client):
    await client.post(
        "/auth/register",
        json={
            "email": "wallet@example.com",
            "password": "StrongPassword123"
        }
    )

    login_response = await client.post(
        "/auth/login",
        json={
            "email": "wallet@example.com",
            "password": "StrongPassword123"
        }
    )

    token = login_response.json()["access_token"]

    response = await client.get(
        "/wallet/me",
        headers={"Authorization": f"Bearer {token}"}
    )

    assert response.status_code == 200
    assert response.json()["balance"] == "100000.00"
    assert response.json()["currency_code"] == "INR"


@pytest.mark.asyncio
async def test_get_wallet_balance(client):
    await client.post(
        "/auth/register",
        json={
            "email": "balance@example.com",
            "password": "StrongPassword123"
        }
    )

    login_response = await client.post(
        "/auth/login",
        json={
            "email": "balance@example.com",
            "password": "StrongPassword123"
        }
    )

    token = login_response.json()["access_token"]

    response = await client.get(
        "/wallet/balance",
        headers={"Authorization": f"Bearer {token}"}
    )

    assert response.status_code == 200
    assert response.json()["balance"] == "100000.00"
    assert response.json()["currency_code"] == "INR"


@pytest.mark.asyncio
async def test_wallet_without_token(client):
    response = await client.get("/wallet/me")

    assert response.status_code == 401

@pytest.mark.asyncio
async def test_wallet_with_invalid_token(client):
    response = await client.get(
        "/wallet/me",
        headers={"Authorization": "Bearer invalid.token.value"}
    )

    assert response.status_code == 401