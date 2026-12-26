
import asyncio

from fastapi import APIRouter, WebSocket, WebSocketDisconnect

from src.services.websocket_service import (
    manager,
    stream_prices
)


router = APIRouter(tags=["WebSocket"])


@router.websocket("/ws/prices")
async def websocket_prices(websocket: WebSocket):
    """Stream real-time prices to connected clients."""

    symbols_param = websocket.query_params.get("symbols", "AAPL")

    symbols = [
        symbol.strip().upper()
        for symbol in symbols_param.split(",")
        if symbol.strip()
    ]

    if not symbols:
        await websocket.close(code=1008)
        return

    await manager.connect(websocket)

    price_task = asyncio.create_task(
        stream_prices(symbols)
    )

    try:
        while True:
            await websocket.receive_text()

    except WebSocketDisconnect:
        pass

    finally:
        price_task.cancel()

        try:
            await price_task
        except asyncio.CancelledError:
            pass

        manager.disconnect(websocket)
