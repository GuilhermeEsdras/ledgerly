"""Table definitions. Rows are storage details: the rest of the app sees domain objects.

Lengths and types come from the domain (OWNER_NAME_MAX_LENGTH, TransactionType, ...), so the
database, the HTTP schema and the front end can't disagree about them.
"""

import uuid
from datetime import datetime
from typing import Any

from sqlalchemy import (
    BigInteger,
    CheckConstraint,
    DateTime,
    Enum,
    ForeignKey,
    Identity,
    Index,
    Integer,
    String,
    func,
)
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column

from app.domain.account import OWNER_NAME_MAX_LENGTH
from app.domain.ledger import EntryKind
from app.domain.transaction import DESCRIPTION_MAX_LENGTH, TransactionType
from app.infrastructure.db.base import Base


class AccountRow(Base):
    __tablename__ = "accounts"
    # Last line of defense: even if a code path skips Account.withdraw, the database refuses a
    # negative balance (docs/en/DECISIONS.md #2).
    __table_args__ = (CheckConstraint("balance_cents >= 0", name="balance_not_negative"),)

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True)
    owner_name: Mapped[str] = mapped_column(String(OWNER_NAME_MAX_LENGTH))
    balance_cents: Mapped[int] = mapped_column(BigInteger, default=0)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())


class TransactionRow(Base):
    """One statement line. Rows are only ever inserted, never updated."""

    __tablename__ = "transactions"
    __table_args__ = (
        CheckConstraint("amount_cents > 0", name="amount_positive"),
        # The statement is read newest first, one page at a time (keyset pagination on id).
        Index("ix_transactions_account_id_id", "account_id", "id"),
    )

    # Sequential id: a stable order for the statement and a simple pagination cursor.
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
    balance_after_cents: Mapped[int] = mapped_column(BigInteger)
    transfer_id: Mapped[uuid.UUID | None]
    counterparty_account_id: Mapped[uuid.UUID | None] = mapped_column(ForeignKey("accounts.id"))
    description: Mapped[str | None] = mapped_column(String(DESCRIPTION_MAX_LENGTH))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())


class JournalEntryRow(Base):
    """One movement of money, in double entry (docs/en/DECISIONS.md #14)."""

    __tablename__ = "journal_entries"

    # For a transfer, the same id as the statement lines' transfer_id.
    id: Mapped[uuid.UUID] = mapped_column(primary_key=True)
    kind: Mapped[EntryKind] = mapped_column(
        Enum(
            EntryKind,
            name="entry_kind",
            values_callable=lambda enum: [member.value for member in enum],
        )
    )
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())


class PostingRow(Base):
    """One side of an entry. Positive puts money into the account; NULL account is EXTERNAL.

    A deferred constraint trigger (see the migration) refuses, at commit, any entry whose
    postings don't add up to zero.
    """

    __tablename__ = "postings"
    __table_args__ = (
        CheckConstraint("amount_cents <> 0", name="amount_not_zero"),
        Index("ix_postings_account_id", "account_id"),
        Index("ix_postings_entry_id", "entry_id"),
    )

    id: Mapped[int] = mapped_column(BigInteger, Identity(), primary_key=True)
    entry_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("journal_entries.id", ondelete="CASCADE")
    )
    account_id: Mapped[uuid.UUID | None] = mapped_column(ForeignKey("accounts.id"))
    amount_cents: Mapped[int] = mapped_column(BigInteger)


class IdempotencyKeyRow(Base):
    """A write that already ran, so a retry with the same key gets the same answer.

    Inserted in the same database transaction as the operation: both are saved or neither is.
    """

    __tablename__ = "idempotency_keys"

    key: Mapped[str] = mapped_column(String(255), primary_key=True)
    # Which endpoint and body the key was first used with (see IdempotencyKeyReused).
    endpoint: Mapped[str] = mapped_column(String(200))
    request_hash: Mapped[str] = mapped_column(String(64))
    response_status: Mapped[int] = mapped_column(Integer)
    response_body: Mapped[dict[str, Any]] = mapped_column(JSONB)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
