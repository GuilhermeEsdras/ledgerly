from fastapi.testclient import TestClient


def test_retry_with_same_key_does_not_deposit_twice(client: TestClient, make_account) -> None:
    account_id = make_account()
    headers = {"Idempotency-Key": "deposit-1"}
    body = {"amount_cents": 1000}

    first = client.post(f"/accounts/{account_id}/deposits", json=body, headers=headers)
    retry = client.post(f"/accounts/{account_id}/deposits", json=body, headers=headers)

    assert first.status_code == retry.status_code == 201
    assert retry.json() == first.json()
    assert "idempotent-replayed" not in first.headers
    assert retry.headers["idempotent-replayed"] == "true"
    assert client.get(f"/accounts/{account_id}").json()["balance_cents"] == 1000


def test_new_key_means_new_operation(client: TestClient, make_account) -> None:
    account_id = make_account()

    for key in ("a", "b"):
        client.post(
            f"/accounts/{account_id}/deposits",
            json={"amount_cents": 1000},
            headers={"Idempotency-Key": key},
        )

    assert client.get(f"/accounts/{account_id}").json()["balance_cents"] == 2000


def test_reusing_a_key_for_a_different_request_is_rejected(
    client: TestClient, make_account
) -> None:
    account_id = make_account()
    headers = {"Idempotency-Key": "same-key"}
    client.post(f"/accounts/{account_id}/deposits", json={"amount_cents": 1000}, headers=headers)

    response = client.post(
        f"/accounts/{account_id}/deposits", json={"amount_cents": 9999}, headers=headers
    )

    assert response.status_code == 422
    assert response.json()["error"]["code"] == "idempotency_key_reused"
    assert client.get(f"/accounts/{account_id}").json()["balance_cents"] == 1000


def test_failed_request_does_not_burn_the_key(client: TestClient, make_account) -> None:
    account_id = make_account()
    headers = {"Idempotency-Key": "withdraw-1"}
    body = {"amount_cents": 500}

    failed = client.post(f"/accounts/{account_id}/withdrawals", json=body, headers=headers)
    client.post(f"/accounts/{account_id}/deposits", json={"amount_cents": 500})
    retried = client.post(f"/accounts/{account_id}/withdrawals", json=body, headers=headers)

    assert failed.status_code == 409
    assert retried.status_code == 201
    assert client.get(f"/accounts/{account_id}").json()["balance_cents"] == 0


def test_transfer_retry_moves_money_once(client: TestClient, make_account) -> None:
    ada = make_account("Ada", balance_cents=1000)
    grace = make_account("Grace")
    body = {"from_account_id": ada, "to_account_id": grace, "amount_cents": 300}

    for _ in range(3):
        client.post("/transfers", json=body, headers={"Idempotency-Key": "transfer-1"})

    assert client.get(f"/accounts/{ada}").json()["balance_cents"] == 700
    assert client.get(f"/accounts/{grace}").json()["balance_cents"] == 300
