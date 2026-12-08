"""The journal on real Postgres: every write posts a balanced entry, and the database
refuses one that isn't, even from code that skips the domain."""

import uuid
from collections.abc import Iterator

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import Engine, text
from sqlalchemy.exc import DBAPIError

from app.interfaces.http.app import create_app
from app.settings import Settings

SECRET = "test-cron-secret"
AUTH = {"Authorization": f"Bearer {SECRET}"}


@pytest.fixture
def with_cron(settings: Settings, base_url: str) -> Iterator[TestClient]:
    app = create_app(settings.model_copy(update={"cron_secret": SECRET}))
    yield TestClient(app, base_url=base_url)
    app.state.engine.dispose()


def postings(engine: Engine) -> list[tuple[str, str | None, int]]:
    with engine.connect() as connection:
        rows = connection.execute(
            text(
                "SELECT e.kind::text, p.account_id::text, p.amount_cents"
                " FROM postings p JOIN journal_entries e ON e.id = p.entry_id ORDER BY p.id"
            )
        )
        return [tuple(row) for row in rows]


def test_every_write_posts_a_balanced_entry(
    client: TestClient, engine: Engine, make_account
) -> None:
    ada, grace = make_account("Ada", 1000), make_account("Grace")
    client.post(f"/accounts/{ada}/withdrawals", json={"amount_cents": 100})
    client.post(
        "/transfers", json={"from_account_id": ada, "to_account_id": grace, "amount_cents": 300}
    )

    assert postings(engine) == [
        ("deposit", ada, 1000),
        ("deposit", None, -1000),
        ("withdrawal", ada, -100),
        ("withdrawal", None, 100),
        ("transfer", ada, -300),
        ("transfer", grace, 300),
    ]


def test_a_refused_write_posts_nothing(client: TestClient, engine: Engine, make_account) -> None:
    ada = make_account("Ada", 100)
    response = client.post(f"/accounts/{ada}/withdrawals", json={"amount_cents": 500})
    assert response.status_code == 409
    assert len(postings(engine)) == 2  # only the opening deposit


def test_the_database_refuses_an_unbalanced_entry_at_commit(engine: Engine, make_account) -> None:
    ada = make_account("Ada")
    entry = uuid.uuid4()
    with pytest.raises(DBAPIError, match="unbalanced"), engine.begin() as connection:
        connection.execute(
            text("INSERT INTO journal_entries (id, kind) VALUES (:id, 'deposit')"), {"id": entry}
        )
        connection.execute(
            text("INSERT INTO postings (entry_id, account_id, amount_cents) VALUES (:e, :a, 500)"),
            {"e": entry, "a": ada},
        )
    assert postings(engine) == []


def test_reconcile_reports_balanced_books(with_cron: TestClient, make_account) -> None:
    ada, grace = make_account("Ada", 1000), make_account("Grace")
    with_cron.post(
        "/transfers", json={"from_account_id": ada, "to_account_id": grace, "amount_cents": 250}
    )

    assert with_cron.get("/maintenance/reconcile", headers=AUTH).json() == {
        "balanced": True,
        "mismatches": [],
    }


def test_reconcile_finds_a_balance_changed_behind_the_ledger(
    with_cron: TestClient, engine: Engine, make_account
) -> None:
    ada = make_account("Ada", 1000)
    with engine.begin() as connection:
        connection.execute(
            text("UPDATE accounts SET balance_cents = 999 WHERE id = :id"), {"id": ada}
        )

    report = with_cron.get("/maintenance/reconcile", headers=AUTH).json()

    assert report == {
        "balanced": False,
        "mismatches": [{"account_id": ada, "stored_cents": 999, "ledger_cents": 1000}],
    }


def test_reconcile_without_the_secret_does_not_exist(client: TestClient) -> None:
    assert client.get("/maintenance/reconcile").status_code == 404
