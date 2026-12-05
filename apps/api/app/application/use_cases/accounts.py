import uuid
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
