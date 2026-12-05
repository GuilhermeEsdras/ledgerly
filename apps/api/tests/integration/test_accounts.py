import uuid

from fastapi.testclient import TestClient


def test_create_account_starts_at_zero(client: TestClient) -> None:
    response = client.post("/accounts", json={"owner_name": "  Ada Lovelace  "})

    assert response.status_code == 201
    body = response.json()
    assert body["owner_name"] == "Ada Lovelace"
    assert body["balance_cents"] == 0
    assert uuid.UUID(body["id"])


def test_create_account_requires_a_name(client: TestClient) -> None:
    response = client.post("/accounts", json={"owner_name": "   "})

    assert response.status_code == 422


def test_get_account(client: TestClient, make_account) -> None:
    account_id = make_account("Grace", balance_cents=1500)

    response = client.get(f"/accounts/{account_id}")

    assert response.status_code == 200
    assert response.json()["balance_cents"] == 1500


def test_unknown_account_is_404_with_error_code(client: TestClient) -> None:
    response = client.get(f"/accounts/{uuid.uuid4()}")

    assert response.status_code == 404
    assert response.json() == {
        "error": {"code": "account_not_found", "message": "Account not found."}
    }


def test_list_accounts_in_one_request(client: TestClient, make_account) -> None:
    ada = make_account("Ada", balance_cents=100)
    grace = make_account("Grace")

    response = client.get("/accounts", params={"ids": [grace, str(uuid.uuid4()), ada]})

    assert response.status_code == 200
    assert [(a["owner_name"], a["balance_cents"]) for a in response.json()] == [
        ("Grace", 0),
        ("Ada", 100),
    ]


def test_list_accounts_limits_how_many_ids(client: TestClient) -> None:
    ids = [str(uuid.uuid4()) for _ in range(51)]

    response = client.get("/accounts", params={"ids": ids})

    assert response.status_code == 422
