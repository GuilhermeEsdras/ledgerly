"""Guard rails of the public demo: the write cap (429) and the daily purge, on real Postgres."""

from collections.abc import Iterator

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import Engine, text

from app.interfaces.http.app import create_app
from app.settings import Settings

SECRET = "test-cron-secret"


@pytest.fixture
def limited(settings: Settings, base_url: str) -> Iterator[TestClient]:
    app = create_app(settings.model_copy(update={"max_writes_per_hour": 3}))
    yield TestClient(app, base_url=base_url)
    app.state.engine.dispose()


@pytest.fixture
def with_cron(settings: Settings, base_url: str) -> Iterator[TestClient]:
    app = create_app(settings.model_copy(update={"cron_secret": SECRET}))
    yield TestClient(app, base_url=base_url)
    app.state.engine.dispose()


def age(engine: Engine, account_id: str, hours: int) -> None:
    with engine.begin() as connection:
        connection.execute(
            text(
                "UPDATE accounts SET created_at = now() - make_interval(hours => :h) WHERE id = :id"
            ),
            {"h": hours, "id": account_id},
        )


def test_writes_over_the_cap_get_429_and_reads_keep_working(limited: TestClient) -> None:
    open_ada = {"json": {"owner_name": "Ada"}, "headers": {"Idempotency-Key": "a"}}
    account_id = limited.post("/accounts", **open_ada).json()["id"]
    limited.post(f"/accounts/{account_id}/deposits", json={"amount_cents": 100})
    limited.post(f"/accounts/{account_id}/deposits", json={"amount_cents": 100})

    refused = limited.post(f"/accounts/{account_id}/deposits", json={"amount_cents": 100})

    assert refused.status_code == 429
    assert refused.json()["error"]["code"] == "write_limit_reached"
    assert limited.get(f"/accounts/{account_id}").json()["balance_cents"] == 200
    replay = limited.post("/accounts", **open_ada)
    assert replay.status_code == 201 and replay.headers["idempotent-replayed"] == "true"


@pytest.mark.parametrize("authorization", [None, "Bearer wrong", SECRET])
def test_purge_without_the_secret_does_not_exist(
    with_cron: TestClient, authorization: str | None
) -> None:
    headers = {"Authorization": authorization} if authorization else {}
    assert with_cron.get("/maintenance/purge", headers=headers).status_code == 404


def test_purge_is_off_when_no_secret_is_configured(client: TestClient) -> None:
    response = client.get("/maintenance/purge", headers={"Authorization": "Bearer "})
    assert response.status_code == 404


def test_purge_removes_old_accounts_and_whoever_they_moved_money_with(
    with_cron: TestClient, engine: Engine, make_account
) -> None:
    old, linked, unrelated = make_account("Old", 5000), make_account("Linked"), make_account("New")
    with_cron.post(
        "/transfers",
        json={"from_account_id": old, "to_account_id": linked, "amount_cents": 1000},
        headers={"Idempotency-Key": "transfer"},
    )
    age(engine, old, hours=49)
    with engine.begin() as connection:
        connection.execute(text("UPDATE idempotency_keys SET created_at = now() - interval '49h'"))

    report = with_cron.get("/maintenance/purge", headers={"Authorization": f"Bearer {SECRET}"})

    # Old's deposit and transfer line, Linked's received line; their two journal entries
    # (the deposit, the transfer); the stored transfer response.
    assert report.json() == {
        "accounts": 2,
        "transactions": 3,
        "journal_entries": 2,
        "idempotency_keys": 1,
    }
    assert with_cron.get(f"/accounts/{old}").status_code == 404
    assert with_cron.get(f"/accounts/{linked}").status_code == 404
    assert with_cron.get(f"/accounts/{unrelated}").status_code == 200


def test_purge_keeps_recent_data(with_cron: TestClient, make_account) -> None:
    account_id = make_account("Ada", 1000)

    report = with_cron.get("/maintenance/purge", headers={"Authorization": f"Bearer {SECRET}"})

    assert report.json() == {
        "accounts": 0,
        "transactions": 0,
        "journal_entries": 0,
        "idempotency_keys": 0,
    }
    assert with_cron.get(f"/accounts/{account_id}").json()["balance_cents"] == 1000
