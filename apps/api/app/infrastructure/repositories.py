"""SQLAlchemy implementations of the repository ports. They flush, never commit."""

import uuid
from collections.abc import Sequence
from datetime import datetime

from psycopg.errors import UniqueViolation
from sqlalchemy import CursorResult, Delete, delete, func, select, text
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.application.ports import (
    BalanceMismatch,
    KeyAlreadyStored,
    PurgeReport,
    StoredResponse,
)
from app.domain.account import Account
from app.domain.errors import AccountNotFound
from app.domain.ledger import JournalEntry
from app.domain.transaction import Transaction
from app.infrastructure import mappers
from app.infrastructure.orm import (
    AccountRow,
    IdempotencyKeyRow,
    JournalEntryRow,
    PostingRow,
    TransactionRow,
)

IDEMPOTENCY_KEY_CONSTRAINT = "pk_idempotency_keys"


class SqlAlchemyAccountRepository:
    def __init__(self, session: Session) -> None:
        self._session = session

    def add(self, account: Account) -> Account:
        row = mappers.account_to_row(account)
        self._session.add(row)
        self._session.flush()
        return mappers.account_from_row(row)

    def get(self, account_id: uuid.UUID) -> Account:
        row = self._session.get(AccountRow, account_id)
        if row is None:
            raise AccountNotFound()
        return mappers.account_from_row(row)

    def list_by_ids(self, account_ids: Sequence[uuid.UUID]) -> list[Account]:
        rows = self._session.scalars(select(AccountRow).where(AccountRow.id.in_(account_ids)))
        by_id = {row.id: row for row in rows}
        return [mappers.account_from_row(by_id[i]) for i in account_ids if i in by_id]

    def get_for_update(self, account_id: uuid.UUID) -> Account:
        """SELECT ... FOR UPDATE: the row stays locked until the transaction ends.

        A second request for the same row waits here, then reads the balance the first one
        left. populate_existing makes sure the freshly locked values win over a cached object.
        """
        statement = (
            select(AccountRow)
            .where(AccountRow.id == account_id)
            .with_for_update()
            .execution_options(populate_existing=True)
        )
        row = self._session.scalars(statement).one_or_none()
        if row is None:
            raise AccountNotFound()
        return mappers.account_from_row(row)

    def save(self, account: Account) -> None:
        # The row is already in the session (get_for_update loaded it): no extra query.
        row = self._session.get(AccountRow, account.id)
        if row is None:
            raise AccountNotFound()
        row.balance_cents = account.balance.cents
        self._session.flush()


class SqlAlchemyTransactionRepository:
    def __init__(self, session: Session) -> None:
        self._session = session

    def add(self, transaction: Transaction) -> Transaction:
        row = mappers.transaction_to_row(transaction)
        self._session.add(row)
        self._session.flush()
        return mappers.transaction_from_row(row)

    def list_page(
        self, account_id: uuid.UUID, *, limit: int, before: int | None
    ) -> list[Transaction]:
        statement = (
            select(TransactionRow)
            .where(TransactionRow.account_id == account_id)
            .order_by(TransactionRow.id.desc())
            .limit(limit)
        )
        if before is not None:
            statement = statement.where(TransactionRow.id < before)
        return [mappers.transaction_from_row(row) for row in self._session.scalars(statement)]


class SqlAlchemyIdempotencyStore:
    def __init__(self, session: Session) -> None:
        self._session = session

    def get(self, key: str) -> StoredResponse | None:
        row = self._session.get(IdempotencyKeyRow, key)
        return mappers.stored_response_from_row(row) if row else None

    def save(self, key: str, response: StoredResponse) -> None:
        self._session.add(mappers.stored_response_to_row(key, response))
        try:
            self._session.flush()
        except IntegrityError as error:
            if _violates(error, IDEMPOTENCY_KEY_CONSTRAINT):
                raise KeyAlreadyStored(key) from error
            raise


# Accounts opened before the cutoff, plus every account linked to one of them by a transfer,
# transitively. Each transfer writes a line on both sides, so following counterparty_account_id
# from the doomed side reaches the other account. UNION (not UNION ALL) stops on cycles.
_DOOMED_ACCOUNTS = text(
    """
    WITH RECURSIVE doomed(id) AS (
        SELECT id FROM accounts WHERE created_at < :cutoff
      UNION
        SELECT t.counterparty_account_id
        FROM transactions t JOIN doomed d ON t.account_id = d.id
        WHERE t.counterparty_account_id IS NOT NULL
    )
    SELECT id FROM doomed
    """
)


class SqlAlchemyJournal:
    def __init__(self, session: Session) -> None:
        self._session = session

    def add(self, entry: JournalEntry) -> None:
        self._session.add(JournalEntryRow(id=entry.id, kind=entry.kind))
        self._session.add_all(
            PostingRow(entry_id=entry.id, account_id=p.account_id, amount_cents=p.amount_cents)
            for p in entry.postings
        )
        self._session.flush()

    def mismatches(self) -> list[BalanceMismatch]:
        ledger = func.coalesce(func.sum(PostingRow.amount_cents), 0)
        rows = self._session.execute(
            select(AccountRow.id, AccountRow.balance_cents, ledger)
            .outerjoin(PostingRow, PostingRow.account_id == AccountRow.id)
            .group_by(AccountRow.id)
            .having(AccountRow.balance_cents != ledger)
        )
        # sum() of BIGINT is NUMERIC in Postgres: back to int.
        return [
            BalanceMismatch(account_id, stored, int(total)) for account_id, stored, total in rows
        ]


class SqlAlchemyDemoData:
    def __init__(self, session: Session) -> None:
        self._session = session

    def count_writes_since(self, since: datetime) -> int:
        accounts = (
            select(func.count()).select_from(AccountRow).where(AccountRow.created_at >= since)
        )
        lines = (
            select(func.count())
            .select_from(TransactionRow)
            .where(TransactionRow.created_at >= since)
        )
        return self._session.scalar(select(accounts.scalar_subquery() + lines.scalar_subquery()))

    def purge_created_before(self, cutoff: datetime) -> PurgeReport:
        ids = list(self._session.scalars(_DOOMED_ACCOUNTS, {"cutoff": cutoff}))
        transactions = entries = accounts = 0
        if ids:
            # Entries first (their postings go with them, ON DELETE CASCADE), then lines: both
            # reference accounts on each side of a transfer.
            touched = select(PostingRow.entry_id).where(PostingRow.account_id.in_(ids))
            entries = self._delete(delete(JournalEntryRow).where(JournalEntryRow.id.in_(touched)))
            lines = delete(TransactionRow).where(TransactionRow.account_id.in_(ids))
            transactions = self._delete(lines)
            accounts = self._delete(delete(AccountRow).where(AccountRow.id.in_(ids)))
        keys = self._delete(delete(IdempotencyKeyRow).where(IdempotencyKeyRow.created_at < cutoff))
        return PurgeReport(
            accounts=accounts,
            transactions=transactions,
            journal_entries=entries,
            idempotency_keys=keys,
        )

    def _delete(self, statement: Delete) -> int:
        result: CursorResult = self._session.execute(statement)  # type: ignore[assignment]
        return result.rowcount


def _violates(error: IntegrityError, constraint: str) -> bool:
    original = error.orig
    return isinstance(original, UniqueViolation) and original.diag.constraint_name == constraint
