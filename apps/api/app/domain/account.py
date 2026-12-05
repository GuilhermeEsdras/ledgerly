"""An account and the one rule that matters most: its balance never goes below zero."""

from __future__ import annotations

import uuid
from dataclasses import dataclass, field
from datetime import datetime

from app.domain.errors import InsufficientFunds, InvalidOwnerName, SameAccountTransfer
from app.domain.money import Money
from app.domain.transaction import Transaction, TransactionType, clean_description

OWNER_NAME_MAX_LENGTH = 60


@dataclass(slots=True)
class Account:
    id: uuid.UUID
    owner_name: str
    balance: Money = field(default_factory=Money.zero)
    created_at: datetime | None = None

    @classmethod
    def open(cls, owner_name: str) -> Account:
        """A new account with a zero balance. Random UUIDs can't be guessed or enumerated."""
        name = owner_name.strip()
        if not 1 <= len(name) <= OWNER_NAME_MAX_LENGTH:
            raise InvalidOwnerName()
        return cls(id=uuid.uuid4(), owner_name=name)

    def deposit(self, amount: Money, description: str | None = None) -> Transaction:
        self.balance = self.balance + amount
        return self._entry(TransactionType.DEPOSIT, amount, description)

    def withdraw(self, amount: Money, description: str | None = None) -> Transaction:
        self._take(amount)
        return self._entry(TransactionType.WITHDRAWAL, amount, description)

    def _take(self, amount: Money) -> None:
        # The invariant. The database repeats it as a CHECK constraint (DECISIONS #2), so a code
        # path that forgets this method still can't save a negative balance.
        if amount > self.balance:
            raise InsufficientFunds()
        self.balance = self.balance - amount

    def _entry(
        self,
        type_: TransactionType,
        amount: Money,
        description: str | None,
        *,
        transfer_id: uuid.UUID | None = None,
        counterparty: uuid.UUID | None = None,
    ) -> Transaction:
        return Transaction(
            account_id=self.id,
            type=type_,
            amount=amount,
            balance_after=self.balance,
            description=clean_description(description),
            transfer_id=transfer_id,
            counterparty_account_id=counterparty,
        )


def transfer(
    source: Account, destination: Account, amount: Money, description: str | None = None
) -> tuple[Transaction, Transaction]:
    """Move money between two accounts. Returns (sent, received): both lines or neither."""
    if source.id == destination.id:
        raise SameAccountTransfer()
    source._take(amount)
    destination.balance = destination.balance + amount
    transfer_id = uuid.uuid4()
    sent = source._entry(
        TransactionType.TRANSFER_OUT,
        amount,
        description,
        transfer_id=transfer_id,
        counterparty=destination.id,
    )
    received = destination._entry(
        TransactionType.TRANSFER_IN,
        amount,
        description,
        transfer_id=transfer_id,
        counterparty=source.id,
    )
    return sent, received
