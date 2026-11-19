from decimal import Decimal

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.exc import IntegrityError

from src.models import User, Wallet
from src.core.security import (
    hash_password,
    verify_password,
    create_access_token
)


INITIAL_WALLET_BALANCE = Decimal("100000.00")


async def get_user_by_email(
    db: AsyncSession,
    email: str
) -> User | None:
    """
    Find a user using their email address.
    """

    result = await db.execute(
        select(User).where(User.email == email)
    )

    return result.scalar_one_or_none()


async def create_user(
    db: AsyncSession,
    email: str,
    password: str
) -> User:
    """
    Register a new user and create their wallet.
    """

    existing_user = await get_user_by_email(db, email)

    if existing_user:
        raise ValueError("Email is already registered")

    hashed_password = hash_password(password)

    new_user = User(
        email=email,
        hashed_password=hashed_password
    )

    try:
        db.add(new_user)

        # Save the user temporarily to obtain their ID.
        await db.flush()

        # Automatically create the user's wallet.
        new_wallet = Wallet(
            user_id=new_user.id,
            balance=INITIAL_WALLET_BALANCE,
            currency_code="INR"
        )

        db.add(new_wallet)

        # Save user and wallet together.
        await db.commit()

        await db.refresh(new_user)

        return new_user

    except IntegrityError as exc:
        await db.rollback()
        raise ValueError("Email is already registered") from exc

    except Exception:
        await db.rollback()
        raise


async def authenticate_user(
    db: AsyncSession,
    email: str,
    password: str
) -> User | None:
    """
    Verify the user's login credentials.
    """

    user = await get_user_by_email(db, email)

    if not user:
        return None

    if not verify_password(password, user.hashed_password):
        return None

    if not user.is_active:
        return None

    return user


def create_user_access_token(user: User) -> str:
    """
    Generate a JWT token for an authenticated user.
    """

    access_token = create_access_token(
        data={"sub": str(user.id)}
    )

    return access_token