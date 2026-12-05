"""The write cap and how it combines with idempotency, against the in-memory fakes."""

from datetime import UTC, datetime, timedelta

import pytest

from app.application.demo_limits import WriteLimitReached, WriteQuota
from app.application.idempotency import run_idempotent
from app.application.use_cases import OpenAccount

from .fakes import FakeUnitOfWork


@pytest.fixture
def uow() -> FakeUnitOfWork:
    return FakeUnitOfWork()


def open_account(uow: FakeUnitOfWork, quota: WriteQuota, key: str | None = None):
    return run_idempotent(
        uow,
        key=key,
        endpoint="POST /accounts",
        payload={"owner_name": "Ada"},
        status_code=201,
        operation=lambda: {"id": str(OpenAccount(uow)("Ada").id)},
        before_write=lambda: quota.ensure_room(uow, datetime.now(UTC)),
    )


def test_quota_counts_writes_of_the_last_hour(uow: FakeUnitOfWork) -> None:
    quota = WriteQuota(max_writes_per_hour=2)
    OpenAccount(uow)("Ada")
    quota.ensure_room(uow, datetime.now(UTC))

    OpenAccount(uow)("Grace")
    with pytest.raises(WriteLimitReached):
        quota.ensure_room(uow, datetime.now(UTC))
    # Two hours later, those writes no longer count.
    quota.ensure_room(uow, datetime.now(UTC) + timedelta(hours=2))


def test_write_over_the_cap_is_refused_and_saves_nothing(uow: FakeUnitOfWork) -> None:
    quota = WriteQuota(max_writes_per_hour=1)
    open_account(uow, quota)

    with pytest.raises(WriteLimitReached):
        open_account(uow, quota)
    assert len(uow.accounts.rows) == 1


def test_replay_is_answered_even_at_the_cap(uow: FakeUnitOfWork) -> None:
    quota = WriteQuota(max_writes_per_hour=1)
    first = open_account(uow, quota, key="k")

    retry = open_account(uow, quota, key="k")

    assert retry.replayed and retry.body == first.body
