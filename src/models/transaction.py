from datetime import datetime
from decimal import Decimal
from typing import TYPE_CHECKING

from sqlalchemy import (
    CheckConstraint,
    DateTime,
    ForeignKey,
    Integer,
    Numeric,
    String,
    func
)

from sqlalchemy.orm import Mapped, mapped_column, relationship

from src.core.database import Base

if TYPE_CHECKING:
    from src.models.user import User
    from src.models.asset import Asset


class Transaction(Base):
    __tablename__ = "transactions"

    __table_args__ = (
        CheckConstraint(
            "transaction_type IN ('BUY', 'SELL')",
            name="ck_transactions_type"
        ),
        CheckConstraint(
            "quantity > 0",
            name="ck_transactions_quantity"
        ),
        CheckConstraint(
            "price_per_unit > 0",
            name="ck_transactions_price"
        ),
        CheckConstraint(
            "total_amount >= 0",
            name="ck_transactions_total"
        ),
    )

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        index=True
    )

    user_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("users.id"),
        index=True,
        nullable=False
    )

    asset_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("assets.id"),
        index=True,
        nullable=False
    )

    transaction_type: Mapped[str] = mapped_column(
        String(4),
        nullable=False
    )

    quantity: Mapped[Decimal] = mapped_column(
        Numeric(20, 8),
        nullable=False
    )

    price_per_unit: Mapped[Decimal] = mapped_column(
        Numeric(20, 8),
        nullable=False
    )

    total_amount: Mapped[Decimal] = mapped_column(
        Numeric(20, 2),
        nullable=False
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )

    user: Mapped["User"] = relationship(
        "User",
        back_populates="transactions"
    )

    asset: Mapped["Asset"] = relationship(
        "Asset",
        back_populates="transactions"
    )