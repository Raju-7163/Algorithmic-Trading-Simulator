
import asyncio
from decimal import Decimal

import pytest
import pytest_asyncio

from sqlalchemy import URL, select, func
from sqlalchemy.ext.asyncio import (
    create_async_engine,
    async_sessionmaker,
)

from src.core.config import settings
from src.core.database import Base
from src.models import User, Wallet, Asset, AssetHolding, Transaction

from src.db.transaction_manager import (
    create_transaction,
    commit_transaction,
    rollback_transaction,
)

from src.services.wallet_service import (
    update_wallet_balance,
    update_asset_balance,
)


@pytest_asyncio.fixture
async def concurrency_sessions():
    test_url = URL.create(
        drivername="postgresql+asyncpg",
        username=settings.DB_USER,
        password=settings.DB_PASSWORD,
        host=settings.DB_HOST,
        port=settings.DB_PORT,
        database="algorithmic_trading_test_db",
    )

    engine = create_async_engine(test_url, echo=False)

    SessionLocal = async_sessionmaker(
        bind=engine,
        expire_on_commit=False,
    )

    async with engine.begin() as connection:
        await connection.run_sync(Base.metadata.drop_all)
        await connection.run_sync(Base.metadata.create_all)

    try:
        yield SessionLocal
    finally:
        async with engine.begin() as connection:
            await connection.run_sync(Base.metadata.drop_all)

        await engine.dispose()


async def create_test_data(SessionLocal, balance):
    async with SessionLocal() as db:
        user = User(
            email="concurrency@example.com",
            hashed_password="test_password",
        )

        db.add(user)
        await db.flush()

        wallet = Wallet(
            user_id=user.id,
            balance=balance,
            currency_code="INR",
        )

        asset = Asset(
            symbol="TEST",
            name="Test Asset",
            asset_type="STOCK",
        )

        db.add_all([wallet, asset])
        await db.flush()

        user_id = user.id
        asset_id = asset.id

        await db.commit()

        return user_id, asset_id


@pytest.mark.asyncio
async def test_concurrent_buy_prevents_overspending(
    concurrency_sessions,
):
    SessionLocal = concurrency_sessions

    user_id, asset_id = await create_test_data(
        SessionLocal,
        Decimal("100.00"),
    )

    async def execute_buy():
        async with SessionLocal() as db:
            try:
                await update_wallet_balance(
                    db,
                    user_id,
                    Decimal("-60.00"),
                )

                await update_asset_balance(
                    db,
                    user_id,
                    asset_id,
                    Decimal("1"),
                    "BUY",
                )

                await create_transaction(
                    db,
                    user_id,
                    asset_id,
                    "BUY",
                    Decimal("1"),
                    Decimal("60"),
                    Decimal("60"),
                )

                await commit_transaction(db)

                return "SUCCESS"

            except ValueError as error:
                await rollback_transaction(db)
                return str(error)

    results = await asyncio.gather(
        execute_buy(),
        execute_buy(),
    )

    assert results.count("SUCCESS") == 1
    assert results.count("Insufficient wallet balance") == 1

    async with SessionLocal() as db:
        wallet_result = await db.execute(
            select(Wallet).where(Wallet.user_id == user_id)
        )

        wallet = wallet_result.scalar_one()

        holding_result = await db.execute(
            select(AssetHolding).where(
                AssetHolding.user_id == user_id,
                AssetHolding.asset_id == asset_id,
            )
        )

        holding = holding_result.scalar_one()

        transaction_count = await db.scalar(
            select(func.count(Transaction.id)).where(
                Transaction.user_id == user_id
            )
        )

        assert wallet.balance == Decimal("40.00")
        assert holding.quantity == Decimal("1")
        assert transaction_count == 1


@pytest.mark.asyncio
async def test_trade_rollback_restores_wallet_and_holding(
    concurrency_sessions,
):
    SessionLocal = concurrency_sessions

    user_id, asset_id = await create_test_data(
        SessionLocal,
        Decimal("100.00"),
    )

    async with SessionLocal() as db:
        await update_wallet_balance(
            db,
            user_id,
            Decimal("-25.00"),
        )

        await update_asset_balance(
            db,
            user_id,
            asset_id,
            Decimal("1"),
            "BUY",
        )

        await create_transaction(
            db,
            user_id,
            asset_id,
            "BUY",
            Decimal("1"),
            Decimal("25"),
            Decimal("25"),
        )

        await rollback_transaction(db)

    async with SessionLocal() as db:
        wallet_result = await db.execute(
            select(Wallet).where(Wallet.user_id == user_id)
        )

        wallet = wallet_result.scalar_one()

        holding_result = await db.execute(
            select(AssetHolding).where(
                AssetHolding.user_id == user_id,
                AssetHolding.asset_id == asset_id,
            )
        )

        holding = holding_result.scalar_one_or_none()

        transaction_count = await db.scalar(
            select(func.count(Transaction.id)).where(
                Transaction.user_id == user_id
            )
        )

        assert wallet.balance == Decimal("100.00")
        assert holding is None
        assert transaction_count == 0
