from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError

from src.core.database import get_db
from src.api.routes import auth, wallet, transaction, asset, pricing, trade, portfolio, websocket

app = FastAPI(
    title="Algorithmic Trading Simulator API",
    description="Backend API for a mock stock and crypto trading simulator",
    version="1.0.0"
)

app.include_router(auth.router)
app.include_router(wallet.router)
app.include_router(transaction.router)
app.include_router(asset.router)
app.include_router(pricing.router)
app.include_router(trade.router)
app.include_router(portfolio.router)
app.include_router(websocket.router)


@app.get("/")
async def root():
    return {
        "message": "Algorithmic Trading Simulator API is running"
    }


@app.get("/health")
async def health_check(db: AsyncSession = Depends(get_db)):
    try:
        await db.execute(text("SELECT 1"))

        return {
            "status": "healthy",
            "database": "connected"
        }

    except SQLAlchemyError:
        raise HTTPException(
            status_code=503,
            detail="Database connection failed"
        )