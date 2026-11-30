
import pytest


@pytest.mark.asyncio
async def test_create_asset(client):
    response = await client.post(
        "/assets/",
        json={
            "symbol": "TCS",
            "name": "Tata Consultancy Services",
            "asset_type": "STOCK"
        }
    )

    assert response.status_code == 201

    data = response.json()

    assert data["symbol"] == "TCS"
    assert data["name"] == "Tata Consultancy Services"
    assert data["asset_type"] == "STOCK"


@pytest.mark.asyncio
async def test_get_all_assets(client):
    await client.post(
        "/assets/",
        json={
            "symbol": "TCS",
            "name": "Tata Consultancy Services",
            "asset_type": "STOCK"
        }
    )

    response = await client.get("/assets/")

    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["symbol"] == "TCS"


@pytest.mark.asyncio
async def test_get_asset_by_id(client):
    create_response = await client.post(
        "/assets/",
        json={
            "symbol": "INFY",
            "name": "Infosys",
            "asset_type": "STOCK"
        }
    )

    asset_id = create_response.json()["id"]

    response = await client.get(f"/assets/{asset_id}")

    assert response.status_code == 200
    assert response.json()["symbol"] == "INFY"


@pytest.mark.asyncio
async def test_get_nonexistent_asset(client):
    response = await client.get("/assets/9999")

    assert response.status_code == 404


@pytest.mark.asyncio
async def test_update_asset(client):
    create_response = await client.post(
        "/assets/",
        json={
            "symbol": "WIPRO",
            "name": "Wipro",
            "asset_type": "STOCK"
        }
    )

    asset_id = create_response.json()["id"]

    response = await client.put(
        f"/assets/{asset_id}",
        json={"name": "Wipro Limited"}
    )

    assert response.status_code == 200
    assert response.json()["name"] == "Wipro Limited"

