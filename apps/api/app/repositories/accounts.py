import uuid

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.errors import AccountNotFound
from app.models import Account


def add(session: Session, owner_name: str) -> Account:
    account = Account(owner_name=owner_name, balance_cents=0)
    session.add(account)
    session.flush()
    return account


def get(session: Session, account_id: uuid.UUID) -> Account:
    account = session.get(Account, account_id)
    if account is None:
        raise AccountNotFound()
    return account


def get_for_update(session: Session, account_id: uuid.UUID) -> Account:
    """Load the account and lock its row until the transaction ends (SELECT ... FOR UPDATE).

    A second request that wants the same row waits here, then reads the balance the first
    one left. That is what keeps two simultaneous withdrawals from both passing the check.
    populate_existing makes sure we use the freshly locked values, not a cached object.
    """
    statement = (
        select(Account)
        .where(Account.id == account_id)
        .with_for_update()
        .execution_options(populate_existing=True)
    )
    account = session.scalars(statement).one_or_none()
    if account is None:
        raise AccountNotFound()
    return account
