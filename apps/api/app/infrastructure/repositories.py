"""SQLAlchemy implementations of the repository ports. They flush, never commit."""

import uuid
from collections.abc import Sequence

from psycopg.errors import UniqueViolation
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.application.ports import KeyAlreadyStored, StoredResponse
from app.domain.account import Account
from app.domain.errors import AccountNotFound
from app.domain.transaction import Transaction
from app.infrastructure import mappers
from app.infrastructure.orm import AccountRow, IdempotencyKeyRow, TransactionRow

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


def _violates(error: IntegrityError, constraint: str) -> bool:
    original = error.orig
    return isinstance(original, UniqueViolation) and original.diag.constraint_name == constraint
