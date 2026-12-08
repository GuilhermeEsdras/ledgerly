"""Double entry in plain Python: every entry adds up to zero."""

import uuid

import pytest

from app.domain.ledger import EXTERNAL, EntryKind, JournalEntry, Posting, UnbalancedEntry
from app.domain.money import Money


def test_a_deposit_takes_the_money_from_outside() -> None:
    account = uuid.uuid4()
    entry = JournalEntry.deposit(account, Money.amount(500))
    assert entry.kind is EntryKind.DEPOSIT
    assert entry.postings == (Posting(account, 500), Posting(EXTERNAL, -500))


def test_a_withdrawal_sends_the_money_outside() -> None:
    account = uuid.uuid4()
    entry = JournalEntry.withdrawal(account, Money.amount(500))
    assert entry.postings == (Posting(account, -500), Posting(EXTERNAL, 500))


def test_a_transfer_keeps_the_money_inside_and_reuses_the_transfer_id() -> None:
    source, destination, transfer_id = uuid.uuid4(), uuid.uuid4(), uuid.uuid4()
    entry = JournalEntry.transfer(source, destination, Money.amount(70), entry_id=transfer_id)
    assert entry.id == transfer_id
    assert entry.postings == (Posting(source, -70), Posting(destination, 70))


@pytest.mark.parametrize(
    "postings",
    [
        (Posting(uuid.uuid4(), 10),),
        (Posting(uuid.uuid4(), 10), Posting(EXTERNAL, -9)),
        (Posting(uuid.uuid4(), 0), Posting(EXTERNAL, 0)),
    ],
)
def test_an_unbalanced_entry_cannot_exist(postings: tuple[Posting, ...]) -> None:
    with pytest.raises(UnbalancedEntry):
        JournalEntry(EntryKind.DEPOSIT, postings)
