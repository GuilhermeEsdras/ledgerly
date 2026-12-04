import uuid
from datetime import datetime
from enum import StrEnum

from sqlalchemy import (
    BigInteger,
    CheckConstraint,
    DateTime,
    Enum,
    ForeignKey,
    Identity,
    Index,
    String,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base


class TransactionType(StrEnum):
    DEPOSIT = "deposit"
    WITHDRAWAL = "withdrawal"
    TRANSFER_IN = "transfer_in"
    TRANSFER_OUT = "transfer_out"


class Transaction(Base):
    """One line of an account statement. Rows are only ever inserted, never updated."""

    __tablename__ = "transactions"
    __table_args__ = (
        CheckConstraint("amount_cents > 0", name="amount_positive"),
        # The statement is read newest first, one page at a time (keyset pagination on id).
        Index("ix_transactions_account_id_id", "account_id", "id"),
    )

    # Sequential id: gives a stable order for the statement and a simple pagination cursor.
    id: Mapped[int] = mapped_column(BigInteger, Identity(), primary_key=True)
    account_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("accounts.id"))
    type: Mapped[TransactionType] = mapped_column(
        Enum(
            TransactionType,
            name="transaction_type",
            values_callable=lambda enum: [member.value for member in enum],
        )
    )
    amount_cents: Mapped[int] = mapped_column(BigInteger)
    # Balance right after this transaction: the statement and the balance chart need no
    # extra query, and any row can be checked against the one before it.
    balance_after_cents: Mapped[int] = mapped_column(BigInteger)
    # Transfers write two rows (one per account) that share a transfer_id.
    transfer_id: Mapped[uuid.UUID | None]
    counterparty_account_id: Mapped[uuid.UUID | None] = mapped_column(ForeignKey("accounts.id"))
    description: Mapped[str | None] = mapped_column(String(140))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
