from sqlalchemy.orm import Session

from app.infrastructure.repositories import (
    SqlAlchemyAccountRepository,
    SqlAlchemyDemoData,
    SqlAlchemyIdempotencyStore,
    SqlAlchemyJournal,
    SqlAlchemyTransactionRepository,
)


class SqlAlchemyUnitOfWork:
    """One SQLAlchemy session = one database transaction, with explicit commit and rollback.

    Whoever opened the session closes it; closing without commit() rolls back.
    """

    def __init__(self, session: Session) -> None:
        self._session = session
        self.accounts = SqlAlchemyAccountRepository(session)
        self.transactions = SqlAlchemyTransactionRepository(session)
        self.journal = SqlAlchemyJournal(session)
        self.idempotency = SqlAlchemyIdempotencyStore(session)
        self.demo_data = SqlAlchemyDemoData(session)

    def commit(self) -> None:
        self._session.commit()

    def rollback(self) -> None:
        self._session.rollback()
