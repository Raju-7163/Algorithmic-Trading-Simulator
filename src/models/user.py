from datetime import datetime

from sqlalchemy import Boolean, DateTime, Integer, String, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from src.core.database import Base

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from src.models.wallet import Wallet
    from src.models.transaction import Transaction

class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        index=True
    )

    email: Mapped[str] = mapped_column(
        String(255),
        unique=True,
        index=True,
        nullable=False
    )

    hashed_password: Mapped[str] = mapped_column(
        String(255),
        nullable=False
    )

    is_active: Mapped[bool] = mapped_column(
        Boolean,
        default=True,
        nullable=False
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )

    wallet: Mapped["Wallet"] = relationship(
        back_populates="user",
        uselist=False
    )

    transactions: Mapped[list["Transaction"]] = relationship(
    "Transaction",
    back_populates="user"
    )