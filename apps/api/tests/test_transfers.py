import uuid

from fastapi.testclient import TestClient


def transfer(client: TestClient, source: str, destination: str, amount: int):
    return client.post(
        "/transfers",
        json={"from_account_id": source, "to_account_id": destination, "amount_cents": amount},
    )


def test_transfer_moves_money_and_writes_both_sides(client: TestClient, make_account) -> None:
    ada = make_account("Ada", balance_cents=5000)
    grace = make_account("Grace")

    response = transfer(client, ada, grace, 1250)

    assert response.status_code == 201
    body = response.json()
    assert body["amount_cents"] == 1250
    assert body["to_account"] == {"id": grace, "owner_name": "Grace"}
    assert body["transaction"]["type"] == "transfer_out"
    assert body["transaction"]["balance_after_cents"] == 3750

    assert client.get(f"/accounts/{ada}").json()["balance_cents"] == 3750
    assert client.get(f"/accounts/{grace}").json()["balance_cents"] == 1250

    received = client.get(f"/accounts/{grace}/transactions").json()["items"][0]
    assert received["type"] == "transfer_in"
    assert received["counterparty_account_id"] == ada
    assert received["transfer_id"] == body["transfer_id"]


def test_transfer_response_does_not_reveal_the_recipient_balance(
    client: TestClient, make_account
) -> None:
    ada = make_account("Ada", balance_cents=5000)
    grace = make_account("Grace", balance_cents=99_00)

    body = transfer(client, ada, grace, 100).json()

    assert "balance_cents" not in body["to_account"]


def test_transfer_without_funds_is_409_and_changes_nothing(
    client: TestClient, make_account
) -> None:
    ada = make_account("Ada", balance_cents=100)
    grace = make_account("Grace")

    response = transfer(client, ada, grace, 101)

    assert response.status_code == 409
    assert client.get(f"/accounts/{ada}").json()["balance_cents"] == 100
    assert client.get(f"/accounts/{grace}").json()["balance_cents"] == 0


def test_transfer_to_the_same_account_is_rejected(client: TestClient, make_account) -> None:
    ada = make_account("Ada", balance_cents=100)

    response = transfer(client, ada, ada, 10)

    assert response.status_code == 422
    assert response.json()["error"]["code"] == "same_account_transfer"


def test_transfer_to_unknown_account_is_404_and_changes_nothing(
    client: TestClient, make_account
) -> None:
    ada = make_account("Ada", balance_cents=100)

    response = transfer(client, ada, str(uuid.uuid4()), 10)

    assert response.status_code == 404
    assert client.get(f"/accounts/{ada}").json()["balance_cents"] == 100
