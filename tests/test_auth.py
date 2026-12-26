import pytest


@pytest.mark.asyncio
async def test_register_user(client):
    response = await client.post(
        "/auth/register",
        json={
            "email": "student@example.com",
            "password": "StrongPassword123"
        }
    )

    assert response.status_code == 201
    assert response.json()["email"] == "student@example.com"
    assert response.json()["is_active"] is True


@pytest.mark.asyncio
async def test_register_duplicate_email(client):
    user_data = {
        "email": "student@example.com",
        "password": "StrongPassword123"
    }

    first_response = await client.post(
        "/auth/register",
        json=user_data
    )

    second_response = await client.post(
        "/auth/register",
        json=user_data
    )

    assert first_response.status_code == 201
    assert second_response.status_code == 409


@pytest.mark.asyncio
async def test_register_invalid_email(client):
    response = await client.post(
        "/auth/register",
        json={
            "email": "invalid-email",
            "password": "StrongPassword123"
        }
    )

    assert response.status_code == 422


@pytest.mark.asyncio
async def test_register_weak_password(client):
    response = await client.post(
        "/auth/register",
        json={
            "email": "student@example.com",
            "password": "123"
        }
    )

    assert response.status_code == 422


@pytest.mark.asyncio
async def test_login_success(client):
    user_data = {
        "email": "student@example.com",
        "password": "StrongPassword123"
    }

    await client.post(
        "/auth/register",
        json=user_data
    )

    response = await client.post(
        "/auth/login",
        json=user_data
    )

    assert response.status_code == 200
    assert "access_token" in response.json()
    assert response.json()["token_type"] == "bearer"


@pytest.mark.asyncio
async def test_login_wrong_password(client):
    await client.post(
        "/auth/register",
        json={
            "email": "student@example.com",
            "password": "StrongPassword123"
        }
    )

    response = await client.post(
        "/auth/login",
        json={
            "email": "student@example.com",
            "password": "WrongPassword123"
        }
    )

    assert response.status_code == 401
    assert response.json()["detail"] == "Invalid email or password"



@pytest.mark.asyncio
async def test_login_nonexistent_user(client):
    response = await client.post(
        "/auth/login",
        json={
            "email": "unknown@example.com",
            "password": "StrongPassword123"
        }
    )

    assert response.status_code == 401
    assert response.json()["detail"] == "Invalid email or password"



@pytest.mark.asyncio
async def test_login_invalid_email(client):
    response = await client.post(
        "/auth/login",
        json={
            "email": "invalid-email",
            "password": "StrongPassword123"
        }
    )

    assert response.status_code == 422


@pytest.mark.asyncio
async def test_login_token_contains_user_id(client):
    from src.core.security import decode_access_token

    user_data = {
        "email": "token@example.com",
        "password": "StrongPassword123"
    }

    register_response = await client.post(
        "/auth/register",
        json=user_data
    )

    assert register_response.status_code == 201

    user_id = register_response.json()["id"]

    login_response = await client.post(
        "/auth/login",
        json=user_data
    )

    assert login_response.status_code == 200

    token = login_response.json()["access_token"]
    payload = decode_access_token(token)

    assert payload["sub"] == str(user_id)
    assert "exp" in payload
