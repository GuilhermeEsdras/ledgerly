import uuid
from datetime import datetime
from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field, StringConstraints

from app.models import TransactionType
from app.schemas.account import AccountSummary
from app.schemas.money import AmountCents

Description = Annotated[str | None, StringConstraints(strip_whitespace=True, max_length=140)]


class MovementCreate(BaseModel):
    """Body of a deposit or a withdrawal."""

    amount_cents: AmountCents
    description: Description = None


class TransferCreate(BaseModel):
    from_account_id: uuid.UUID
    to_account_id: uuid.UUID
    amount_cents: AmountCents
    description: Description = None


class TransactionOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    account_id: uuid.UUID
    type: TransactionType
    amount_cents: int
    balance_after_cents: int
    transfer_id: uuid.UUID | None
    counterparty_account_id: uuid.UUID | None
    description: str | None
    created_at: datetime


class TransferOut(BaseModel):
    """Result of a transfer, as seen by the sender: only the sender's side of it."""

    transfer_id: uuid.UUID
    to_account: AccountSummary
    amount_cents: int
    transaction: TransactionOut


class TransactionPage(BaseModel):
    items: list[TransactionOut]
    # Pass as `before` to get the next (older) page; null when there is nothing older.
    next_cursor: int | None = Field(default=None)
