"""Translate between ORM rows and domain objects, in one place."""

from app.application.ports import StoredResponse
from app.domain.account import Account
from app.domain.money import Money
from app.domain.transaction import Transaction
from app.infrastructure.orm import AccountRow, IdempotencyKeyRow, TransactionRow


def account_from_row(row: AccountRow) -> Account:
    return Account(
        id=row.id,
        owner_name=row.owner_name,
        balance=Money(row.balance_cents),
        created_at=row.created_at,
    )


def account_to_row(account: Account) -> AccountRow:
    return AccountRow(
        id=account.id, owner_name=account.owner_name, balance_cents=account.balance.cents
    )


def transaction_from_row(row: TransactionRow) -> Transaction:
    return Transaction(
        id=row.id,
        account_id=row.account_id,
        type=row.type,
        amount=Money(row.amount_cents),
        balance_after=Money(row.balance_after_cents),
        transfer_id=row.transfer_id,
        counterparty_account_id=row.counterparty_account_id,
        description=row.description,
        created_at=row.created_at,
    )


def transaction_to_row(transaction: Transaction) -> TransactionRow:
    return TransactionRow(
        account_id=transaction.account_id,
        type=transaction.type,
        amount_cents=transaction.amount.cents,
        balance_after_cents=transaction.balance_after.cents,
        transfer_id=transaction.transfer_id,
        counterparty_account_id=transaction.counterparty_account_id,
        description=transaction.description,
    )


def stored_response_from_row(row: IdempotencyKeyRow) -> StoredResponse:
    return StoredResponse(
        endpoint=row.endpoint,
        request_hash=row.request_hash,
        status_code=row.response_status,
        body=row.response_body,
    )


def stored_response_to_row(key: str, response: StoredResponse) -> IdempotencyKeyRow:
    return IdempotencyKeyRow(
        key=key,
        endpoint=response.endpoint,
        request_hash=response.request_hash,
        response_status=response.status_code,
        response_body=response.body,
    )
