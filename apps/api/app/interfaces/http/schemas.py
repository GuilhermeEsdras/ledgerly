"""Pydantic request and response models: the HTTP contract and the OpenAPI schema.

Every limit comes from the domain, so the API, the database and the front end (which reads
these limits from openapi.json) share one source of truth.
"""

from __future__ import annotations

import uuid
from datetime import datetime
from typing import Annotated

from pydantic import BaseModel, Field, StrictInt, StringConstraints

from app.application.use_cases import StatementPage, TransferResult
from app.domain.account import OWNER_NAME_MAX_LENGTH, Account
from app.domain.errors import ErrorCode
from app.domain.money import MAX_OPERATION_CENTS
from app.domain.transaction import DESCRIPTION_MAX_LENGTH, Transaction, TransactionType

# StrictInt refuses 10.5 and "10": amounts are whole cents only.
AmountCents = Annotated[
    StrictInt,
    Field(gt=0, le=MAX_OPERATION_CENTS, description="Amount in cents (e.g. 1050 = 10.50 USD)."),
]
OwnerName = Annotated[
    str, StringConstraints(strip_whitespace=True, min_length=1, max_length=OWNER_NAME_MAX_LENGTH)
]
Description = Annotated[
    str | None, StringConstraints(strip_whitespace=True, max_length=DESCRIPTION_MAX_LENGTH)
]


# ── Requests ─────────────────────────────────────────────────────────────


class AccountCreate(BaseModel):
    owner_name: OwnerName


class MovementCreate(BaseModel):
    """Body of a deposit or a withdrawal."""

    amount_cents: AmountCents
    description: Description = None


class TransferCreate(BaseModel):
    from_account_id: uuid.UUID
    to_account_id: uuid.UUID
    amount_cents: AmountCents
    description: Description = None


# ── Responses ────────────────────────────────────────────────────────────


class AccountOut(BaseModel):
    id: uuid.UUID
    owner_name: str
    balance_cents: int
    created_at: datetime

    @classmethod
    def from_domain(cls, account: Account) -> AccountOut:
        assert account.created_at is not None, "a stored account has a creation time"
        return cls(
            id=account.id,
            owner_name=account.owner_name,
            balance_cents=account.balance.cents,
            created_at=account.created_at,
        )


class AccountSummary(BaseModel):
    """What a sender may see about the destination of a transfer: no balance."""

    id: uuid.UUID
    owner_name: str

    @classmethod
    def from_domain(cls, account: Account) -> AccountSummary:
        return cls(id=account.id, owner_name=account.owner_name)


class TransactionOut(BaseModel):
    id: int
    account_id: uuid.UUID
    type: TransactionType
    amount_cents: int
    balance_after_cents: int
    transfer_id: uuid.UUID | None
    counterparty_account_id: uuid.UUID | None
    description: str | None
    created_at: datetime

    @classmethod
    def from_domain(cls, line: Transaction) -> TransactionOut:
        assert line.id is not None and line.created_at is not None, "a stored line"
        return cls(
            id=line.id,
            account_id=line.account_id,
            type=line.type,
            amount_cents=line.amount.cents,
            balance_after_cents=line.balance_after.cents,
            transfer_id=line.transfer_id,
            counterparty_account_id=line.counterparty_account_id,
            description=line.description,
            created_at=line.created_at,
        )


class TransferOut(BaseModel):
    """Result of a transfer, as seen by the sender: only the sender's side of it."""

    transfer_id: uuid.UUID
    to_account: AccountSummary
    amount_cents: int
    transaction: TransactionOut

    @classmethod
    def from_domain(cls, result: TransferResult) -> TransferOut:
        assert result.sent.transfer_id is not None, "a transfer line has a transfer_id"
        return cls(
            transfer_id=result.sent.transfer_id,
            to_account=AccountSummary.from_domain(result.recipient),
            amount_cents=result.sent.amount.cents,
            transaction=TransactionOut.from_domain(result.sent),
        )


class TransactionPage(BaseModel):
    items: list[TransactionOut]
    # Pass as `before` to get the next (older) page; null when there is nothing older.
    next_cursor: int | None = None

    @classmethod
    def from_domain(cls, page: StatementPage) -> TransactionPage:
        return cls(
            items=[TransactionOut.from_domain(line) for line in page.items],
            next_cursor=page.next_cursor,
        )


class HealthOut(BaseModel):
    status: str
    database: str | None = None


# ── Errors ───────────────────────────────────────────────────────────────


class FieldError(BaseModel):
    field: str = Field(description='Where the problem is, e.g. "body.amount_cents".')
    message: str


class ErrorDetail(BaseModel):
    code: ErrorCode
    message: str
    fields: list[FieldError] | None = Field(
        default=None, description="Only for validation_error: one entry per invalid field."
    )


class ErrorResponse(BaseModel):
    """The one error shape of the API, for every status code."""

    error: ErrorDetail
