"""Requests that race each other, each in its own thread and database connection.

These only make sense against Postgres: they check the row locks and constraints, not
Python code paths.
"""

from collections.abc import Callable
from concurrent.futures import ThreadPoolExecutor
from threading import Barrier

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from sqlalchemy import Engine, text


@pytest.fixture
def run_at_once(app: FastAPI, base_url: str):
    """Start every call at the same moment and return their status codes."""

    def run_all(*calls: Callable[[TestClient], int]) -> list[int]:
        barrier = Barrier(len(calls))

        def run(call: Callable[[TestClient], int]) -> int:
            with TestClient(app, base_url=base_url) as client:
                barrier.wait()
                return call(client)

        with ThreadPoolExecutor(max_workers=len(calls)) as pool:
            return list(pool.map(run, calls))

    return run_all


def test_two_simultaneous_withdrawals_cannot_overdraw(
    client: TestClient, make_account, run_at_once
) -> None:
    account_id = make_account(balance_cents=100)

    def withdraw_all(c: TestClient) -> int:
        return c.post(f"/accounts/{account_id}/withdrawals", json={"amount_cents": 100}).status_code

    statuses = run_at_once(withdraw_all, withdraw_all)

    assert sorted(statuses) == [201, 409]
    assert client.get(f"/accounts/{account_id}").json()["balance_cents"] == 0


def test_simultaneous_retries_with_same_key_deposit_once(
    client: TestClient, make_account, run_at_once
) -> None:
    account_id = make_account()

    def deposit(c: TestClient) -> int:
        return c.post(
            f"/accounts/{account_id}/deposits",
            json={"amount_cents": 1000},
            headers={"Idempotency-Key": "racing-key"},
        ).status_code

    statuses = run_at_once(deposit, deposit, deposit)

    assert statuses == [201, 201, 201]
    assert client.get(f"/accounts/{account_id}").json()["balance_cents"] == 1000


def test_opposite_transfers_at_once_do_not_deadlock(
    client: TestClient, make_account, run_at_once
) -> None:
    ada = make_account("Ada", balance_cents=1000)
    grace = make_account("Grace", balance_cents=1000)

    def send(source: str, destination: str) -> Callable[[TestClient], int]:
        def call(c: TestClient) -> int:
            body = {"from_account_id": source, "to_account_id": destination, "amount_cents": 10}
            return c.post("/transfers", json=body).status_code

        return call

    statuses = run_at_once(*[send(ada, grace), send(grace, ada)] * 5)

    assert statuses == [201] * 10
    assert client.get(f"/accounts/{ada}").json()["balance_cents"] == 1000
    assert client.get(f"/accounts/{grace}").json()["balance_cents"] == 1000


def test_concurrent_transfer_storm_conserves_money(
    client: TestClient, engine: Engine, make_account, run_at_once
) -> None:
    """Many crossing transfers, some overdrawing: no cent is created, lost or overdrawn."""
    accounts = [make_account(name, balance_cents=50) for name in ("Ada", "Grace", "Alan", "Edsger")]

    def send(source: str, destination: str, amount: int) -> Callable[[TestClient], int]:
        def call(c: TestClient) -> int:
            body = {"from_account_id": source, "to_account_id": destination, "amount_cents": amount}
            return c.post("/transfers", json=body).status_code

        return call

    # Every ordered pair, twice, with amounts big enough that some must be refused.
    calls = [
        send(a, b, amount) for amount in (30, 40) for a in accounts for b in accounts if a != b
    ]
    statuses = run_at_once(*calls)

    assert set(statuses) <= {201, 409}
    assert 201 in statuses
    balances = [client.get(f"/accounts/{a}").json()["balance_cents"] for a in accounts]
    assert sum(balances) == 200
    assert min(balances) >= 0
    # And the journal agrees with every balance.
    with engine.connect() as connection:
        ledger = connection.execute(
            text(
                "SELECT a.balance_cents, COALESCE(sum(p.amount_cents), 0) FROM accounts a"
                " LEFT JOIN postings p ON p.account_id = a.id GROUP BY a.id"
            )
        ).all()
    assert all(stored == posted for stored, posted in ledger)
