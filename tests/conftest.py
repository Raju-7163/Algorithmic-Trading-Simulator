import pytest_asyncio

from httpx import ASGITransport, AsyncClient
from sqlalchemy import URL
from sqlalchemy.ext.asyncio import (
    create_async_engine,
    async_sessionmaker
)

from src.main import app
from src.core.config import settings
from src.core.database import Base, get_db
from src.models import User, Wallet


@pytest_asyncio.fixture
async def client():

    test_database_url = URL.create(
        drivername="postgresql+asyncpg",
        username=settings.DB_USER,
        password=settings.DB_PASSWORD,
        host=settings.DB_HOST,
        port=settings.DB_PORT,
        database="algorithmic_trading_test_db"
    )

    test_engine = create_async_engine(
        test_database_url,
        echo=False
    )

    TestSessionLocal = async_sessionmaker(
        bind=test_engine,
        expire_on_commit=False
    )

    # Create tables only in the testing database.
    async with test_engine.begin() as connection:
        await connection.run_sync(Base.metadata.drop_all)
        await connection.run_sync(Base.metadata.create_all)

    # Replace the application's database dependency.
    async def override_get_db():
        async with TestSessionLocal() as session:
            yield session

    app.dependency_overrides[get_db] = override_get_db

    transport = ASGITransport(app=app)

    try:
        async with AsyncClient(
            transport=transport,
            base_url="http://test"
        ) as test_client:
            yield test_client

    finally:
        app.dependency_overrides.clear()

        async with test_engine.begin() as connection:
            await connection.run_sync(Base.metadata.drop_all)

        await test_engine.dispose()