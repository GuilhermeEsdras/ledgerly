"""What the use cases need from the outside world, described as interfaces (Protocols).

The use cases depend on these shapes, not on SQLAlchemy. Production plugs in the classes in
app/infrastructure; the unit tests plug in dictionaries (tests/unit/fakes.py). That is the
Dependency Inversion in SOLID: the inner layer owns the interface, the outer layer implements it.
"""

from __future__ import annotations

import uuid
from collections.abc import Sequence
from dataclasses import dataclass
from datetime import datetime
from typing import Any, Protocol

from app.domain.account import Account
from app.domain.ledger import JournalEntry
from app.domain.transaction import Transaction


@dataclass(frozen=True, slots=True)
class StoredResponse:
    """The first answer given to a write that carried an Idempotency-Key."""

    endpoint: str
    request_hash: str
    status_code: int
    body: dict[str, Any]


class KeyAlreadyStored(Exception):
    """Another request saved the same Idempotency-Key first (a concurrent retry)."""


class AccountRepository(Protocol):
    def add(self, account: Account) -> Account:
        """Insert a new account and return it with the values storage assigned."""
        ...

    def get(self, account_id: uuid.UUID) -> Account:
        """Read an account. Raises AccountNotFound."""
        ...

    def list_by_ids(self, account_ids: Sequence[uuid.UUID]) -> list[Account]:
        """The accounts that exist among these ids, in the order given. Unknown ids are skipped."""
        ...

    def get_for_update(self, account_id: uuid.UUID) -> Account:
        """Read and lock an account until the transaction ends. Raises AccountNotFound."""
        ...

    def save(self, account: Account) -> None:
        """Write back the balance of an account read with get_for_update."""
        ...


class TransactionRepository(Protocol):
    def add(self, transaction: Transaction) -> Transaction:
        """Append a statement line and return it with its id and created_at."""
        ...

    def list_page(
        self, account_id: uuid.UUID, *, limit: int, before: int | None
    ) -> list[Transaction]:
        """Newest first, with ids lower than `before` when given."""
        ...


@dataclass(frozen=True, slots=True)
class BalanceMismatch:
    """An account whose stored balance disagrees with the sum of its postings."""

    account_id: uuid.UUID
    stored_cents: int
    ledger_cents: int


class Journal(Protocol):
    def add(self, entry: JournalEntry) -> None:
        """Record an entry and its postings in the current transaction."""
        ...

    def mismatches(self) -> list[BalanceMismatch]:
        """Accounts whose balance isn't the sum of their postings. Empty when all is well."""
        ...


class IdempotencyStore(Protocol):
    def get(self, key: str) -> StoredResponse | None: ...

    def save(self, key: str, response: StoredResponse) -> None:
        """Store the response in the current transaction. Raises KeyAlreadyStored."""
        ...


@dataclass(frozen=True, slots=True)
class PurgeReport:
    """How many rows a purge of expired demo data deleted, per table."""

    accounts: int
    transactions: int
    journal_entries: int
    idempotency_keys: int


class DemoData(Protocol):
    """The public demo's guard rails: how much was written, and removing what expired."""

    def count_writes_since(self, since: datetime) -> int:
        """Accounts opened plus statement lines written at or after `since`."""
        ...

    def purge_created_before(self, cutoff: datetime) -> PurgeReport:
        """Delete accounts opened before `cutoff`, every account that moved money with one of
        them (so no statement is left with half a transfer), their lines, and idempotency keys
        stored before `cutoff`."""
        ...


class UnitOfWork(Protocol):
    """One database transaction and the repositories that work inside it.

    Nothing is saved until commit(). rollback() undoes everything since the last commit.
    """

    accounts: AccountRepository
    transactions: TransactionRepository
    journal: Journal
    idempotency: IdempotencyStore
    demo_data: DemoData

    def commit(self) -> None: ...

    def rollback(self) -> None: ...
