
import asyncio

import pytest
from fastapi.testclient import TestClient
from starlette.websockets import WebSocketDisconnect

from src.main import app
from src.api.routes import websocket as websocket_route


@pytest.fixture
def test_client():
    return TestClient(app)


def mock_stream(monkeypatch):
    captured = {}

    async def fake_stream_prices(symbols):
        captured["symbols"] = symbols
        try:
            await asyncio.Event().wait()
        finally:
            captured["cancelled"] = True

    monkeypatch.setattr(
        websocket_route,
        "stream_prices",
        fake_stream_prices
    )

    return captured


def test_websocket_default_symbol(test_client, monkeypatch):
    captured = mock_stream(monkeypatch)

    with test_client.websocket_connect("/ws/prices"):
        pass

    assert captured["symbols"] == ["AAPL"]
    assert captured["cancelled"] is True


def test_websocket_multiple_symbols(test_client, monkeypatch):
    captured = mock_stream(monkeypatch)

    with test_client.websocket_connect(
        "/ws/prices?symbols=AAPL,MSFT,GOOGL"
    ):
        pass

    assert captured["symbols"] == ["AAPL", "MSFT", "GOOGL"]


def test_websocket_normalizes_symbols(test_client, monkeypatch):
    captured = mock_stream(monkeypatch)

    with test_client.websocket_connect(
        "/ws/prices?symbols=aapl, msft"
    ):
        pass

    assert captured["symbols"] == ["AAPL", "MSFT"]


def test_websocket_empty_symbols(test_client):
    with pytest.raises(WebSocketDisconnect) as exc:
        with test_client.websocket_connect(
            "/ws/prices?symbols=,%20,"
        ):
            pass

    assert exc.value.code == 1008


def test_websocket_disconnect_cleans_connection(
    test_client,
    monkeypatch
):
    captured = mock_stream(monkeypatch)

    with test_client.websocket_connect("/ws/prices"):
        assert len(websocket_route.manager.active_connections) > 0

    assert captured["cancelled"] is True
    assert len(websocket_route.manager.active_connections) == 0
