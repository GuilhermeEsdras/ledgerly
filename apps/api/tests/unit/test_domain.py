"""The business rules alone: no database, no HTTP. Each test runs in microseconds."""

import uuid

import pytest

from app.domain.account import Account, transfer
from app.domain.errors import (
    InsufficientFunds,
    InvalidAmount,
    InvalidOwnerName,
    SameAccountTransfer,
)
from app.domain.money import MAX_OPERATION_CENTS, Money
from app.domain.transaction import TransactionType


def funded(cents: int, name: str = "Ada") -> Account:
    account = Account.open(name)
    if cents:
        account.deposit(Money.amount(cents))
    return account


class TestMoney:
    def test_adds_and_subtracts_exactly(self) -> None:
        assert Money(10) + Money(20) == Money(30)
        assert Money(30) - Money(10) == Money(20)

    @pytest.mark.parametrize("cents", [10.5, "10", True, None])
    def test_only_whole_cents(self, cents: object) -> None:
        with pytest.raises(InvalidAmount):
            Money(cents)  # type: ignore[arg-type]

    def test_never_negative(self) -> None:
        with pytest.raises(InvalidAmount):
            Money(5) - Money(6)

    @pytest.mark.parametrize("cents", [0, -1, MAX_OPERATION_CENTS + 1])
    def test_an_operation_amount_has_limits(self, cents: int) -> None:
        with pytest.raises(InvalidAmount):
            Money.amount(cents)

    def test_the_limit_itself_is_allowed(self) -> None:
        assert Money.amount(MAX_OPERATION_CENTS).cents == MAX_OPERATION_CENTS


class TestAccount:
    def test_opens_with_zero_and_a_trimmed_name(self) -> None:
        account = Account.open("  Ada Lovelace  ")

        assert account.owner_name == "Ada Lovelace"
        assert account.balance == Money.zero()

    @pytest.mark.parametrize("name", ["", "   ", "x" * 61])
    def test_name_must_fit(self, name: str) -> None:
        with pytest.raises(InvalidOwnerName):
            Account.open(name)

    def test_deposit_returns_the_statement_line(self) -> None:
        account = Account.open("Ada")

        line = account.deposit(Money.amount(2550), "  Salary ")

        assert account.balance == Money(2550)
        assert line.type is TransactionType.DEPOSIT
        assert line.balance_after == Money(2550)
        assert line.description == "Salary"

    def test_withdrawal_can_empty_the_account(self) -> None:
        account = funded(1000)

        line = account.withdraw(Money.amount(1000))

        assert line.balance_after == Money.zero()

    def test_withdrawal_beyond_the_balance_changes_nothing(self) -> None:
        account = funded(1000)

        with pytest.raises(InsufficientFunds):
            account.withdraw(Money.amount(1001))
        assert account.balance == Money(1000)

    def test_blank_description_is_none(self) -> None:
        assert Account.open("Ada").deposit(Money.amount(1), "   ").description is None


class TestTransfer:
    def test_moves_money_and_writes_both_sides(self) -> None:
        ada, grace = funded(5000, "Ada"), funded(0, "Grace")

        sent, received = transfer(ada, grace, Money.amount(1250), "Dinner")

        assert (ada.balance, grace.balance) == (Money(3750), Money(1250))
        assert sent.type is TransactionType.TRANSFER_OUT
        assert received.type is TransactionType.TRANSFER_IN
        assert sent.transfer_id == received.transfer_id
        assert sent.counterparty_account_id == grace.id
        assert received.counterparty_account_id == ada.id

    def test_without_funds_moves_nothing(self) -> None:
        ada, grace = funded(100), funded(0, "Grace")

        with pytest.raises(InsufficientFunds):
            transfer(ada, grace, Money.amount(101))
        assert (ada.balance, grace.balance) == (Money(100), Money.zero())

    def test_to_the_same_account_is_refused(self) -> None:
        ada = funded(100)
        same = Account(id=ada.id, owner_name="Ada", balance=Money(100))

        with pytest.raises(SameAccountTransfer):
            transfer(ada, same, Money.amount(10))

    def test_ids_are_random(self) -> None:
        assert Account.open("A").id != Account.open("B").id
        assert isinstance(Account.open("A").id, uuid.UUID)
