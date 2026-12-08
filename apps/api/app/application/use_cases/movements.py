import uuid
from dataclasses import dataclass

from app.application.ports import UnitOfWork
from app.domain.ledger import JournalEntry
from app.domain.money import Money
from app.domain.transaction import Transaction


@dataclass(frozen=True, slots=True)
class MovementCommand:
    account_id: uuid.UUID
    amount_cents: int
    description: str | None = None


@dataclass(frozen=True, slots=True)
class Deposit:
    uow: UnitOfWork

    def __call__(self, command: MovementCommand) -> Transaction:
        amount = Money.amount(command.amount_cents)
        # Deposits lock too: two at once must both land, and each line's balance_after must
        # follow the one before it.
        account = self.uow.accounts.get_for_update(command.account_id)
        line = account.deposit(amount, command.description)
        self.uow.accounts.save(account)
        self.uow.journal.add(JournalEntry.deposit(account.id, amount))
        return self.uow.transactions.add(line)


@dataclass(frozen=True, slots=True)
class Withdraw:
    uow: UnitOfWork

    def __call__(self, command: MovementCommand) -> Transaction:
        amount = Money.amount(command.amount_cents)
        # The lock is what keeps two simultaneous withdrawals from both passing the balance
        # check: the second one waits here, then reads the balance the first one left.
        account = self.uow.accounts.get_for_update(command.account_id)
        line = account.withdraw(amount, command.description)
        self.uow.accounts.save(account)
        self.uow.journal.add(JournalEntry.withdrawal(account.id, amount))
        return self.uow.transactions.add(line)
