"""One line of an account statement. Lines are only ever added, never changed."""

from __future__ import annotations

import uuid
from dataclasses import dataclass
from datetime import datetime
from enum import StrEnum

from app.domain.money import Money

DESCRIPTION_MAX_LENGTH = 140


class TransactionType(StrEnum):
    DEPOSIT = "deposit"
    WITHDRAWAL = "withdrawal"
    TRANSFER_IN = "transfer_in"
    TRANSFER_OUT = "transfer_out"


def clean_description(description: str | None) -> str | None:
    """Trim it, turn blank into None and cut nothing silently: too long is a caller bug."""
    if description is None:
        return None
    text = description.strip()
    if len(text) > DESCRIPTION_MAX_LENGTH:
        raise ValueError(f"Description is longer than {DESCRIPTION_MAX_LENGTH} characters.")
    return text or None


@dataclass(frozen=True, slots=True)
class Transaction:
    account_id: uuid.UUID
    type: TransactionType
    amount: Money
    # Balance right after this line: the statement and the chart need no extra query, and any
    # line can be checked against the one before it.
    balance_after: Money
    description: str | None = None
    # Transfers write two lines (one per account) that share a transfer_id.
    transfer_id: uuid.UUID | None = None
    counterparty_account_id: uuid.UUID | None = None
    # Assigned by storage: a sequential id (stable order, pagination cursor) and the time.
    id: int | None = None
    created_at: datetime | None = None
