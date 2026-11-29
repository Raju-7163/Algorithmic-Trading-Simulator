import pytest


@pytest.mark.asyncio
async def test_get_transactions_unauthorized(client):
    response = await client.get("/transactions/")

    assert response.status_code == 401


@pytest.mark.asyncio
async def test_get_transactions_success(client):
    user_data = {
        "email": "transaction@example.com",
        "password": "StrongPassword123"
    }

    # Register user
    await client.post(
        "/auth/register",
        json=user_data
    )

    # Login user
    login_response = await client.post(
        "/auth/login",
        json=user_data
    )

    token = login_response.json()["access_token"]

    # Access transactions API
    response = await client.get(
        "/transactions/",
        headers={
            "Authorization": f"Bearer {token}"
        }
    )

    assert response.status_code == 200
    assert response.json() == []