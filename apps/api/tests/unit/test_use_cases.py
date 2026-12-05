"""Use cases against the in-memory fakes: the orchestration, without Postgres."""

import uuid

import pytest

from app.application.idempotency import IdempotencyKeyReused, request_hash, run_idempotent
from app.application.ports import StoredResponse
from app.application.use_cases import (
    Deposit,
    GetAccount,
    GetAccounts,
    ListStatement,
    MovementCommand,
    OpenAccount,
    Transfer,
    TransferCommand,
    Withdraw,
)
from app.domain.errors import (
    AccountNotFound,
    InsufficientFunds,
    InvalidAmount,
    SameAccountTransfer,
)
from app.domain.money import Money
from app.domain.transaction import TransactionType

from .fakes import FakeUnitOfWork


@pytest.fixture
def uow() -> FakeUnitOfWork:
    return FakeUnitOfWork()


def open_with(uow: FakeUnitOfWork, name: str, cents: int = 0) -> uuid.UUID:
    account = OpenAccount(uow)(name)
    if cents:
        Deposit(uow)(MovementCommand(account.id, cents))
    uow.commit()
    return account.id


def balance(uow: FakeUnitOfWork, account_id: uuid.UUID) -> int:
    return GetAccount(uow)(account_id).balance.cents


def test_open_account_stores_it(uow: FakeUnitOfWork) -> None:
    account = OpenAccount(uow)("  Ada  ")

    assert GetAccount(uow)(account.id).owner_name == "Ada"
    assert account.created_at is not None


def test_get_accounts_keeps_order_skips_unknown_and_duplicates(uow: FakeUnitOfWork) -> None:
    ada, grace = open_with(uow, "Ada"), open_with(uow, "Grace")

    found = GetAccounts(uow)([grace, uuid.uuid4(), ada, grace])

    assert [account.owner_name for account in found] == ["Grace", "Ada"]


def test_deposit_and_withdraw_update_balance_and_statement(uow: FakeUnitOfWork) -> None:
    ada = open_with(uow, "Ada", 1000)

    line = Withdraw(uow)(MovementCommand(ada, 400, "Rent"))

    assert line.type is TransactionType.WITHDRAWAL
    assert line.balance_after == Money(600)
    assert line.id is not None
    assert balance(uow, ada) == 600


def test_withdraw_without_funds(uow: FakeUnitOfWork) -> None:
    ada = open_with(uow, "Ada", 100)

    with pytest.raises(InsufficientFunds):
        Withdraw(uow)(MovementCommand(ada, 101))


def test_unknown_account(uow: FakeUnitOfWork) -> None:
    with pytest.raises(AccountNotFound):
        Deposit(uow)(MovementCommand(uuid.uuid4(), 100))


def test_amount_is_checked_by_the_domain(uow: FakeUnitOfWork) -> None:
    ada = open_with(uow, "Ada")

    with pytest.raises(InvalidAmount):
        Deposit(uow)(MovementCommand(ada, 0))


def test_transfer_locks_in_a_fixed_order(uow: FakeUnitOfWork) -> None:
    ada = open_with(uow, "Ada", 500)
    grace = open_with(uow, "Grace")

    result = Transfer(uow)(TransferCommand(ada, grace, 200))
    Transfer(uow)(TransferCommand(grace, ada, 50))

    first_pair, second_pair = uow.accounts.locked[-4:-2], uow.accounts.locked[-2:]
    assert first_pair == second_pair == sorted([ada, grace])
    assert result.recipient.id == grace
    assert result.sent.type is TransactionType.TRANSFER_OUT
    assert (balance(uow, ada), balance(uow, grace)) == (350, 150)


def test_transfer_to_self_is_refused_before_any_lock(uow: FakeUnitOfWork) -> None:
    ada = open_with(uow, "Ada", 500)
    uow.accounts.locked.clear()

    with pytest.raises(SameAccountTransfer):
        Transfer(uow)(TransferCommand(ada, ada, 10))
    assert uow.accounts.locked == []


def test_statement_pages_newest_first(uow: FakeUnitOfWork) -> None:
    ada = open_with(uow, "Ada")
    for cents in range(1, 6):
        Deposit(uow)(MovementCommand(ada, cents))

    list_statement = ListStatement(uow)
    first = list_statement(ada, limit=2)
    second = list_statement(ada, limit=2, before=first.next_cursor)
    last = list_statement(ada, limit=2, before=second.next_cursor)

    assert [line.amount.cents for line in first.items] == [5, 4]
    assert [line.amount.cents for line in second.items] == [3, 2]
    assert [line.amount.cents for line in last.items] == [1]
    assert last.next_cursor is None


def test_statement_of_unknown_account(uow: FakeUnitOfWork) -> None:
    with pytest.raises(AccountNotFound):
        ListStatement(uow)(uuid.uuid4())


class TestRunIdempotent:
    def deposit(self, uow: FakeUnitOfWork, account_id: uuid.UUID, key: str | None, cents: int):
        return run_idempotent(
            uow,
            key=key,
            endpoint=f"POST /accounts/{account_id}/deposits",
            payload={"amount_cents": cents},
            status_code=201,
            operation=lambda: {
                "balance": Deposit(uow)(MovementCommand(account_id, cents)).balance_after.cents
            },
        )

    def test_same_key_replays_without_running_again(self, uow: FakeUnitOfWork) -> None:
        ada = open_with(uow, "Ada")

        first = self.deposit(uow, ada, "k", 1000)
        retry = self.deposit(uow, ada, "k", 1000)

        assert (first.replayed, retry.replayed) == (False, True)
        assert retry.body == first.body
        assert balance(uow, ada) == 1000

    def test_reused_key_with_another_body_is_refused(self, uow: FakeUnitOfWork) -> None:
        ada = open_with(uow, "Ada")
        self.deposit(uow, ada, "k", 1000)

        with pytest.raises(IdempotencyKeyReused):
            self.deposit(uow, ada, "k", 9999)

    def test_failure_rolls_back_and_keeps_the_key_free(self, uow: FakeUnitOfWork) -> None:
        ada = open_with(uow, "Ada")

        with pytest.raises(InvalidAmount):
            self.deposit(uow, ada, "k", 0)
        assert uow.idempotency.get("k") is None
        assert self.deposit(uow, ada, "k", 10).replayed is False

    def test_concurrent_winner_is_replayed_and_our_work_undone(self, uow: FakeUnitOfWork) -> None:
        ada = open_with(uow, "Ada", 1000)
        endpoint = f"POST /accounts/{ada}/deposits"
        # Another request with the same key deposited and committed while ours was running.
        uow.idempotency.committed_elsewhere["racing"] = StoredResponse(
            endpoint, request_hash(endpoint, {"amount_cents": 500}), 201, {"balance": 1500}
        )

        result = self.deposit(uow, ada, "racing", 500)

        assert result.replayed is True
        assert result.body == {"balance": 1500}
        # Our own deposit was rolled back (the fake doesn't replay the winner's money).
        assert balance(uow, ada) == 1000

    def test_every_write_commits_once(self, uow: FakeUnitOfWork) -> None:
        ada = open_with(uow, "Ada")
        before = uow.commits

        self.deposit(uow, ada, None, 10)

        assert uow.commits == before + 1
