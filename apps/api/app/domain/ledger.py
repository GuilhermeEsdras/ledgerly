"""Double-entry bookkeeping (docs/en/DECISIONS.md #14).

Every movement of money is a journal entry: a set of postings whose amounts add up to zero.
Money is never created or destroyed inside the system, only moved; money that enters or leaves
it (a deposit, a withdrawal) is posted against the outside world, `EXTERNAL`.

Sign convention: a positive posting puts money into a wallet account, a negative one takes it
out. A wallet's balance is the sum of its postings, and the stored balance must agree with it.
"""

from __future__ import annotations

import uuid
from dataclasses import dataclass, field
from enum import StrEnum

from app.domain.money import Money

# The other side of money that enters or leaves the system. Not a wallet account.
EXTERNAL: None = None


class EntryKind(StrEnum):
    DEPOSIT = "deposit"
    WITHDRAWAL = "withdrawal"
    TRANSFER = "transfer"


class UnbalancedEntry(ValueError):
    """A programming error, not a business one: an entry whose postings don't add up to zero."""


@dataclass(frozen=True, slots=True)
class Posting:
    account_id: uuid.UUID | None  # None is EXTERNAL
    amount_cents: int  # signed, never zero


@dataclass(frozen=True, slots=True)
class JournalEntry:
    kind: EntryKind
    postings: tuple[Posting, ...]
    id: uuid.UUID = field(default_factory=uuid.uuid4)

    def __post_init__(self) -> None:
        if len(self.postings) < 2:
            raise UnbalancedEntry("An entry needs at least two postings.")
        if any(posting.amount_cents == 0 for posting in self.postings):
            raise UnbalancedEntry("A posting can't be zero.")
        if sum(posting.amount_cents for posting in self.postings) != 0:
            raise UnbalancedEntry("The postings of an entry must add up to zero.")

    @classmethod
    def deposit(cls, account_id: uuid.UUID, amount: Money) -> JournalEntry:
        return cls(
            EntryKind.DEPOSIT,
            (Posting(account_id, amount.cents), Posting(EXTERNAL, -amount.cents)),
        )

    @classmethod
    def withdrawal(cls, account_id: uuid.UUID, amount: Money) -> JournalEntry:
        return cls(
            EntryKind.WITHDRAWAL,
            (Posting(account_id, -amount.cents), Posting(EXTERNAL, amount.cents)),
        )

    @classmethod
    def transfer(
        cls, source_id: uuid.UUID, destination_id: uuid.UUID, amount: Money, entry_id: uuid.UUID
    ) -> JournalEntry:
        """Same id as the transfer, so both statement lines point to their entry."""
        return cls(
            EntryKind.TRANSFER,
            (Posting(source_id, -amount.cents), Posting(destination_id, amount.cents)),
            id=entry_id,
        )
