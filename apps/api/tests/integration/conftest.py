import os

# Tests run against a real Postgres (row locks and constraints are part of what we test).
# TEST_DATABASE_URL lets a developer keep a separate test database; CI just uses DATABASE_URL.
# This must happen before the app is imported, because the engine is created at import time.
if test_url := os.environ.get("TEST_DATABASE_URL"):
    os.environ["DATABASE_URL"] = test_url

from collections.abc import Iterator  # noqa: E402
from pathlib import Path  # noqa: E402

import pytest  # noqa: E402
from alembic.config import Config  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402
from sqlalchemy import text  # noqa: E402

from alembic import command  # noqa: E402
from app.core.config import get_settings  # noqa: E402
from app.db.session import engine  # noqa: E402
from app.main import app  # noqa: E402

API_DIR = Path(__file__).resolve().parents[2]


LOCAL_HOSTS = {"localhost", "127.0.0.1", "::1"}


@pytest.fixture(scope="session", autouse=True)
def migrated_database() -> None:
    """Build the schema with the real migrations, so they are tested too."""
    # Every test empties the tables, so never run against a remote (e.g. production) database.
    if engine.url.host not in LOCAL_HOSTS:
        pytest.exit(f"Refusing to run tests against {engine.url.host}: use a local database.")
    command.upgrade(Config(str(API_DIR / "alembic.ini")), "head")


@pytest.fixture(autouse=True)
def clean_tables() -> Iterator[None]:
    yield
    with engine.begin() as connection:
        connection.execute(
            text("TRUNCATE transactions, idempotency_keys, accounts RESTART IDENTITY CASCADE")
        )


@pytest.fixture
def client() -> TestClient:
    # Requests like client.get("/health") go to /ledgerly/api/health, as in production.
    return TestClient(app, base_url=f"http://testserver{get_settings().api_prefix}")


@pytest.fixture
def make_account(client: TestClient):
    """Create an account, optionally with an opening deposit. Returns the account id."""

    def make(owner_name: str = "Ada", balance_cents: int = 0) -> str:
        account = client.post("/accounts", json={"owner_name": owner_name}).json()
        if balance_cents:
            response = client.post(
                f"/accounts/{account['id']}/deposits", json={"amount_cents": balance_cents}
            )
            assert response.status_code == 201
        return account["id"]

    return make
