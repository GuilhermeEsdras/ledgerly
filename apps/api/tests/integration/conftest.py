"""Integration tests: the real app against a real Postgres.

Row locks and constraints are part of what is tested, so there is no SQLite stand-in.
TEST_DATABASE_URL lets a developer keep a separate test database; CI uses DATABASE_URL.
"""

import os
from collections.abc import Iterator
from pathlib import Path

import pytest
from alembic.config import Config
from fastapi import FastAPI
from fastapi.testclient import TestClient
from sqlalchemy import Engine, text

from alembic import command
from app.interfaces.http.app import create_app
from app.settings import Settings

API_DIR = Path(__file__).resolve().parents[2]
LOCAL_HOSTS = {"localhost", "127.0.0.1", "::1"}


@pytest.fixture(scope="session")
def settings() -> Settings:
    if test_url := os.environ.get("TEST_DATABASE_URL"):
        return Settings(database_url=test_url)
    return Settings()


@pytest.fixture(scope="session")
def app(settings: Settings) -> FastAPI:
    return create_app(settings)


@pytest.fixture(scope="session")
def engine(app: FastAPI) -> Engine:
    return app.state.engine


@pytest.fixture(scope="session")
def base_url(settings: Settings) -> str:
    # Requests like client.get("/health") go to /ledgerly/api/health, as in production.
    return f"http://testserver{settings.api_prefix}"


@pytest.fixture(scope="session", autouse=True)
def migrated_database(engine: Engine, settings: Settings) -> None:
    """Build the schema with the real migrations, so they are tested too."""
    # Every test empties the tables, so never run against a remote (e.g. production) database.
    if engine.url.host not in LOCAL_HOSTS:
        pytest.exit(f"Refusing to run tests against {engine.url.host}: use a local database.")
    config = Config(str(API_DIR / "alembic.ini"))
    config.attributes["database_url"] = settings.database_url
    command.upgrade(config, "head")


@pytest.fixture(autouse=True)
def clean_tables(engine: Engine) -> Iterator[None]:
    yield
    with engine.begin() as connection:
        connection.execute(
            text(
                "TRUNCATE journal_entries, postings, transactions, idempotency_keys, accounts"
                " RESTART IDENTITY CASCADE"
            )
        )


@pytest.fixture
def client(app: FastAPI, base_url: str) -> TestClient:
    return TestClient(app, base_url=base_url)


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
