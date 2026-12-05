import uuid

import pytest
from fastapi.testclient import TestClient

from app.domain.money import MAX_OPERATION_CENTS


def test_deposit_adds_to_balance(client: TestClient, make_account) -> None:
    account_id = make_account()

    response = client.post(
        f"/accounts/{account_id}/deposits",
        json={"amount_cents": 2550, "description": "Salary"},
    )

    assert response.status_code == 201
    body = response.json()
    assert body["type"] == "deposit"
    assert body["amount_cents"] == 2550
    assert body["balance_after_cents"] == 2550
    assert body["description"] == "Salary"
    assert client.get(f"/accounts/{account_id}").json()["balance_cents"] == 2550


def test_withdrawal_subtracts_from_balance(client: TestClient, make_account) -> None:
    account_id = make_account(balance_cents=1000)

    response = client.post(f"/accounts/{account_id}/withdrawals", json={"amount_cents": 400})

    assert response.status_code == 201
    assert response.json()["balance_after_cents"] == 600


def test_withdrawal_without_funds_is_409_and_changes_nothing(
    client: TestClient, make_account
) -> None:
    account_id = make_account(balance_cents=1000)

    response = client.post(f"/accounts/{account_id}/withdrawals", json={"amount_cents": 1001})

    assert response.status_code == 409
    assert response.json()["error"]["code"] == "insufficient_funds"
    assert client.get(f"/accounts/{account_id}").json()["balance_cents"] == 1000
    statement = client.get(f"/accounts/{account_id}/transactions").json()
    assert [item["type"] for item in statement["items"]] == ["deposit"]


def test_withdrawing_the_whole_balance_is_allowed(client: TestClient, make_account) -> None:
    account_id = make_account(balance_cents=1000)

    response = client.post(f"/accounts/{account_id}/withdrawals", json={"amount_cents": 1000})

    assert response.status_code == 201
    assert response.json()["balance_after_cents"] == 0


@pytest.mark.parametrize("amount", [0, -5, 10.5, "10", MAX_OPERATION_CENTS + 1])
def test_amount_must_be_a_positive_whole_number_of_cents(
    client: TestClient, make_account, amount: object
) -> None:
    account_id = make_account()

    response = client.post(f"/accounts/{account_id}/deposits", json={"amount_cents": amount})

    assert response.status_code == 422


def test_deposit_to_unknown_account_is_404(client: TestClient) -> None:
    response = client.post(f"/accounts/{uuid.uuid4()}/deposits", json={"amount_cents": 100})

    assert response.status_code == 404


def test_statement_is_paginated_newest_first(client: TestClient, make_account) -> None:
    account_id = make_account()
    for amount in range(1, 6):
        client.post(f"/accounts/{account_id}/deposits", json={"amount_cents": amount})

    first = client.get(f"/accounts/{account_id}/transactions", params={"limit": 2}).json()
    second = client.get(
        f"/accounts/{account_id}/transactions",
        params={"limit": 2, "before": first["next_cursor"]},
    ).json()
    last = client.get(
        f"/accounts/{account_id}/transactions",
        params={"limit": 2, "before": second["next_cursor"]},
    ).json()

    assert [item["amount_cents"] for item in first["items"]] == [5, 4]
    assert [item["amount_cents"] for item in second["items"]] == [3, 2]
    assert [item["amount_cents"] for item in last["items"]] == [1]
    assert last["next_cursor"] is None


def test_statement_of_unknown_account_is_404(client: TestClient) -> None:
    response = client.get(f"/accounts/{uuid.uuid4()}/transactions")

    assert response.status_code == 404
