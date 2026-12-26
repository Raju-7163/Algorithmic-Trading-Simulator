
import asyncio
from decimal import Decimal

from fastapi import WebSocket, WebSocketDisconnect

from src.services.pricing_service import get_price


class ConnectionManager:
    """Manage active WebSocket client connections."""

    def __init__(self):
        self.active_connections: list[WebSocket] = []

    async def connect(self, websocket: WebSocket):
        """Accept and register a new client."""
        await websocket.accept()
        self.active_connections.append(websocket)

    def disconnect(self, websocket: WebSocket):
        """Remove a disconnected client."""
        if websocket in self.active_connections:
            self.active_connections.remove(websocket)

    async def broadcast(self, message: dict):
        """Send a message to all connected clients."""
        for connection in self.active_connections.copy():
            try:
                await connection.send_json(message)
            except (WebSocketDisconnect, RuntimeError):
                self.disconnect(connection)


manager = ConnectionManager()


async def broadcast_price_updates(symbols: list[str]):
    """Fetch and broadcast prices for subscribed symbols."""

    for symbol in symbols:
        try:
            price_data = await get_price(symbol)

            message = {
                "type": "price_update",
                "symbol": price_data["symbol"],
                "price": str(Decimal(str(price_data["price"]))),
                "source": price_data["source"],
                "is_stale": price_data["is_stale"]
            }

            await manager.broadcast(message)

        except (ValueError, RuntimeError, KeyError) as exc:
            await manager.broadcast({
                "type": "error",
                "symbol": symbol,
                "message": str(exc)
            })


async def stream_prices(
    symbols: list[str],
    interval: int = 5
):
    """Continuously broadcast prices until cancelled."""

    while True:
        await broadcast_price_updates(symbols)
        await asyncio.sleep(interval)
