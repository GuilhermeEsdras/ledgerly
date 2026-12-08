import uuid
from dataclasses import dataclass

from app.application.ports import UnitOfWork
from app.domain.account import Account, transfer
from app.domain.errors import SameAccountTransfer
from app.domain.ledger import JournalEntry
from app.domain.money import Money
from app.domain.transaction import Transaction


@dataclass(frozen=True, slots=True)
class TransferCommand:
    from_account_id: uuid.UUID
    to_account_id: uuid.UUID
    amount_cents: int
    description: str | None = None


@dataclass(frozen=True, slots=True)
class TransferResult:
    """What the sender may see: their own line and who received it, not the other balance."""

    sent: Transaction
    recipient: Account


@dataclass(frozen=True, slots=True)
class Transfer:
    uow: UnitOfWork

    def __call__(self, command: TransferCommand) -> TransferResult:
        amount = Money.amount(command.amount_cents)
        if command.from_account_id == command.to_account_id:
            raise SameAccountTransfer()

        # Lock both rows in a fixed order (smallest id first). If A -> B and B -> A run at the
        # same time, both try to lock the same row first, so one simply waits for the other
        # instead of each holding one lock and waiting for the other's: no deadlock.
        locked = {
            account_id: self.uow.accounts.get_for_update(account_id)
            for account_id in sorted((command.from_account_id, command.to_account_id))
        }
        source, destination = locked[command.from_account_id], locked[command.to_account_id]

        sent, received = transfer(source, destination, amount, command.description)
        self.uow.accounts.save(source)
        self.uow.accounts.save(destination)
        assert sent.transfer_id is not None
        self.uow.journal.add(
            JournalEntry.transfer(source.id, destination.id, amount, entry_id=sent.transfer_id)
        )
        stored_sent = self.uow.transactions.add(sent)
        self.uow.transactions.add(received)
        return TransferResult(sent=stored_sent, recipient=destination)
