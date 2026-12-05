from fastapi.testclient import TestClient
from sqlalchemy import Engine, text


def test_validation_errors_share_the_error_shape(client: TestClient, make_account) -> None:
    account_id = make_account()

    response = client.post(f"/accounts/{account_id}/deposits", json={"amount_cents": 0})

    assert response.status_code == 422
    error = response.json()["error"]
    assert error["code"] == "validation_error"
    assert [field["field"] for field in error["fields"]] == ["body.amount_cents"]


def test_invalid_account_id_in_the_path_is_a_validation_error(client: TestClient) -> None:
    response = client.get("/accounts/not-a-uuid")

    assert response.status_code == 422
    assert response.json()["error"]["code"] == "validation_error"


def test_the_key_remembers_the_endpoint_without_the_mount_prefix(
    client: TestClient, make_account, engine: Engine
) -> None:
    account_id = make_account()
    client.post(
        f"/accounts/{account_id}/deposits",
        json={"amount_cents": 10},
        headers={"Idempotency-Key": "fingerprint"},
    )

    with engine.connect() as connection:
        endpoint = connection.execute(
            text("SELECT endpoint FROM idempotency_keys WHERE key = 'fingerprint'")
        ).scalar_one()
    assert endpoint == f"POST /accounts/{account_id}/deposits"
