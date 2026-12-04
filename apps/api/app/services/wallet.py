"""Wallet operations. Each one runs inside the caller's database transaction and only
flushes; app.services.idempotency commits (or rolls back) the whole unit of work.
"""

import uuid

from sqlalchemy.orm import Session

from app.core.errors import InsufficientFunds, SameAccountTransfer
from app.models import Account, Transaction, TransactionType
from app.repositories import accounts, transactions


def create_account(session: Session, owner_name: str) -> Account:
    return accounts.add(session, owner_name)


def get_account(session: Session, account_id: uuid.UUID) -> Account:
    return accounts.get(session, account_id)


def deposit(
    session: Session, account_id: uuid.UUID, amount_cents: int, description: str | None
) -> Transaction:
    # Deposits lock too: two deposits at once must both land, and each row's
    # balance_after_cents must follow the one before it.
    account = accounts.get_for_update(session, account_id)
    account.balance_cents += amount_cents
    return transactions.add(
        session,
        Transaction(
            account_id=account.id,
            type=TransactionType.DEPOSIT,
            amount_cents=amount_cents,
            balance_after_cents=account.balance_cents,
            description=description,
        ),
    )


def withdraw(
    session: Session, account_id: uuid.UUID, amount_cents: int, description: str | None
) -> Transaction:
    account = accounts.get_for_update(session, account_id)
    if account.balance_cents < amount_cents:
        raise InsufficientFunds()
    account.balance_cents -= amount_cents
    return transactions.add(
        session,
        Transaction(
            account_id=account.id,
            type=TransactionType.WITHDRAWAL,
            amount_cents=amount_cents,
            balance_after_cents=account.balance_cents,
            description=description,
        ),
    )


def transfer(
    session: Session,
    from_account_id: uuid.UUID,
    to_account_id: uuid.UUID,
    amount_cents: int,
    description: str | None,
) -> tuple[Transaction, Account]:
    """Move money between two accounts. Returns the sender's transaction and the recipient.

    Both rows are locked in a fixed order (smallest id first). If A -> B and B -> A run at the
    same time, both requests try to lock the same row first, so one simply waits for the
    other instead of each holding one lock and waiting for the other's: no deadlock.
    """
    if from_account_id == to_account_id:
        raise SameAccountTransfer()

    locked = {
        account_id: accounts.get_for_update(session, account_id)
        for account_id in sorted((from_account_id, to_account_id))
    }
    source, destination = locked[from_account_id], locked[to_account_id]

    if source.balance_cents < amount_cents:
        raise InsufficientFunds()
    source.balance_cents -= amount_cents
    destination.balance_cents += amount_cents

    transfer_id = uuid.uuid4()
    sent = transactions.add(
        session,
        Transaction(
            account_id=source.id,
            type=TransactionType.TRANSFER_OUT,
            amount_cents=amount_cents,
            balance_after_cents=source.balance_cents,
            transfer_id=transfer_id,
            counterparty_account_id=destination.id,
            description=description,
        ),
    )
    transactions.add(
        session,
        Transaction(
            account_id=destination.id,
            type=TransactionType.TRANSFER_IN,
            amount_cents=amount_cents,
            balance_after_cents=destination.balance_cents,
            transfer_id=transfer_id,
            counterparty_account_id=source.id,
            description=description,
        ),
    )
    return sent, destination


def list_transactions(
    session: Session, account_id: uuid.UUID, *, limit: int, before: int | None
) -> tuple[list[Transaction], int | None]:
    accounts.get(session, account_id)  # 404 for an unknown account, not an empty page
    # Ask for one extra row: if it comes back, there is an older page.
    rows = transactions.list_page(session, account_id, limit=limit + 1, before=before)
    page = rows[:limit]
    next_cursor = page[-1].id if len(rows) > limit else None
    return page, next_cursor
