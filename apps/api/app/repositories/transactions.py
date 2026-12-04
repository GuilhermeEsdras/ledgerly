import uuid

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import Transaction


def add(session: Session, transaction: Transaction) -> Transaction:
    session.add(transaction)
    session.flush()
    return transaction


def list_page(
    session: Session, account_id: uuid.UUID, *, limit: int, before: int | None
) -> list[Transaction]:
    """Newest first. Keyset pagination: `before` is the last id of the previous page.

    Unlike OFFSET, the cost doesn't grow with the page number and a new transaction
    arriving between two requests doesn't shift items into the wrong page.
    """
    statement = (
        select(Transaction)
        .where(Transaction.account_id == account_id)
        .order_by(Transaction.id.desc())
        .limit(limit)
    )
    if before is not None:
        statement = statement.where(Transaction.id < before)
    return list(session.scalars(statement))
