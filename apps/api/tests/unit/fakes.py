"""In-memory stand-ins for the ports, so use cases are tested without Postgres.

They keep the contract that matters (commit/rollback, not-found, conflicting keys) and skip
what only a real database can prove (row locks), which tests/integration covers.
"""

from __future__ import annotations

import copy
import uuid
from collections.abc import Sequence
from dataclasses import replace
from datetime import UTC, datetime

from app.application.ports import BalanceMismatch, KeyAlreadyStored, PurgeReport, StoredResponse
from app.domain.account import Account
from app.domain.errors import AccountNotFound
from app.domain.ledger import JournalEntry
from app.domain.transaction import Transaction


class FakeAccounts:
    def __init__(self, rows: dict[uuid.UUID, Account]) -> None:
        self.rows = rows
        self.locked: list[uuid.UUID] = []

    def add(self, account: Account) -> Account:
        stored = replace(account, created_at=datetime.now(UTC))
        self.rows[account.id] = stored
        return copy.copy(stored)

    def get(self, account_id: uuid.UUID) -> Account:
        if account_id not in self.rows:
            raise AccountNotFound()
        return copy.copy(self.rows[account_id])

    def list_by_ids(self, account_ids: Sequence[uuid.UUID]) -> list[Account]:
        return [copy.copy(self.rows[i]) for i in account_ids if i in self.rows]

    def get_for_update(self, account_id: uuid.UUID) -> Account:
        account = self.get(account_id)
        self.locked.append(account_id)
        return account

    def save(self, account: Account) -> None:
        self.rows[account.id] = copy.copy(account)


class FakeTransactions:
    def __init__(self, rows: list[Transaction]) -> None:
        self.rows = rows

    def add(self, transaction: Transaction) -> Transaction:
        stored = replace(transaction, id=len(self.rows) + 1, created_at=datetime.now(UTC))
        self.rows.append(stored)
        return stored

    def list_page(
        self, account_id: uuid.UUID, *, limit: int, before: int | None
    ) -> list[Transaction]:
        mine = [row for row in reversed(self.rows) if row.account_id == account_id]
        if before is not None:
            mine = [row for row in mine if row.id is not None and row.id < before]
        return mine[:limit]


class FakeJournal:
    def __init__(self, accounts: dict[uuid.UUID, Account], entries: list[JournalEntry]) -> None:
        self._accounts = accounts
        self.entries = entries

    def add(self, entry: JournalEntry) -> None:
        self.entries.append(entry)

    def mismatches(self) -> list[BalanceMismatch]:
        totals = dict.fromkeys(self._accounts, 0)
        for entry in self.entries:
            for posting in entry.postings:
                if posting.account_id is not None:
                    totals[posting.account_id] += posting.amount_cents
        return [
            BalanceMismatch(account_id, account.balance.cents, totals[account_id])
            for account_id, account in self._accounts.items()
            if account.balance.cents != totals[account_id]
        ]


class FakeIdempotency:
    def __init__(self, rows: dict[str, StoredResponse]) -> None:
        self.rows = rows
        # Simulates a concurrent request that committed the same key a moment earlier.
        self.committed_elsewhere: dict[str, StoredResponse] = {}

    def get(self, key: str) -> StoredResponse | None:
        return self.rows.get(key)

    def save(self, key: str, response: StoredResponse) -> None:
        if key in self.committed_elsewhere:
            raise KeyAlreadyStored(key)
        if key in self.rows:
            raise KeyAlreadyStored(key)
        self.rows[key] = response


class FakeDemoData:
    def __init__(self, accounts: dict[uuid.UUID, Account], transactions: list[Transaction]):
        self._accounts = accounts
        self._transactions = transactions

    def count_writes_since(self, since: datetime) -> int:
        rows = [*self._accounts.values(), *self._transactions]
        return sum(1 for row in rows if row.created_at is not None and row.created_at >= since)

    def purge_created_before(self, cutoff: datetime) -> PurgeReport:
        # Following transfers between accounts is SQL (a recursive CTE): tests/integration.
        raise NotImplementedError


class FakeUnitOfWork:
    """State lives in plain dicts; rollback restores the snapshot taken at the last commit."""

    def __init__(self) -> None:
        self._accounts: dict[uuid.UUID, Account] = {}
        self._transactions: list[Transaction] = []
        self._keys: dict[str, StoredResponse] = {}
        self._entries: list[JournalEntry] = []
        self.accounts = FakeAccounts(self._accounts)
        self.transactions = FakeTransactions(self._transactions)
        self.journal = FakeJournal(self._accounts, self._entries)
        self.idempotency = FakeIdempotency(self._keys)
        self.demo_data = FakeDemoData(self._accounts, self._transactions)
        self.commits = 0
        self._snapshot = self._take_snapshot()

    def commit(self) -> None:
        self.commits += 1
        self._snapshot = self._take_snapshot()

    def rollback(self) -> None:
        accounts, transactions, keys, entries = copy.deepcopy(self._snapshot)
        self._accounts.clear()
        self._accounts.update(accounts)
        self._transactions[:] = transactions
        self._keys.clear()
        self._keys.update(keys)
        self._entries[:] = entries
        # The conflicting key is visible once our transaction is over.
        self._keys.update(self.idempotency.committed_elsewhere)

    def _take_snapshot(self) -> tuple[dict, list, dict, list]:
        return copy.deepcopy((self._accounts, self._transactions, self._keys, self._entries))
