import uuid
from collections.abc import Sequence
from dataclasses import dataclass

from app.application.ports import UnitOfWork
from app.domain.account import Account


@dataclass(frozen=True, slots=True)
class OpenAccount:
    uow: UnitOfWork

    def __call__(self, owner_name: str) -> Account:
        return self.uow.accounts.add(Account.open(owner_name))


@dataclass(frozen=True, slots=True)
class GetAccount:
    uow: UnitOfWork

    def __call__(self, account_id: uuid.UUID) -> Account:
        return self.uow.accounts.get(account_id)


# A browser keeps a short list of accounts; this bounds the query and the response.
MAX_ACCOUNTS_PER_LOOKUP = 50


@dataclass(frozen=True, slots=True)
class GetAccounts:
    """Several accounts in one query, so a list of N cards costs 1 request, not N (no N+1)."""

    uow: UnitOfWork

    def __call__(self, account_ids: Sequence[uuid.UUID]) -> list[Account]:
        unique = list(dict.fromkeys(account_ids))[:MAX_ACCOUNTS_PER_LOOKUP]
        return self.uow.accounts.list_by_ids(unique) if unique else []
