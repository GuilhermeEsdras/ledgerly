"""Guard rails for a public demo with no sign-in (docs/en/DECISIONS.md #13).

Anyone can write to the live demo, so two limits keep it from filling the free database or
running up its compute: a global cap on writes per hour, and a daily purge of old data.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timedelta

from app.application.ports import PurgeReport, UnitOfWork
from app.domain.errors import DomainError, ErrorCode

WRITE_WINDOW = timedelta(hours=1)


class WriteLimitReached(DomainError):
    """The demo took as many writes as it accepts in the last hour. Reads keep working."""

    code = ErrorCode.WRITE_LIMIT_REACHED

    def __init__(self) -> None:
        super().__init__("The demo reached its write limit for now. Try again later.")


@dataclass(frozen=True, slots=True)
class WriteQuota:
    """A global cap, not per visitor: it bounds what the database can grow by in an hour.

    The count and the write that follows aren't atomic, so concurrent requests can pass the
    cap by a few rows. That is fine for a budget; it is not a business rule.
    """

    max_writes_per_hour: int

    def ensure_room(self, uow: UnitOfWork, now: datetime) -> None:
        if uow.demo_data.count_writes_since(now - WRITE_WINDOW) >= self.max_writes_per_hour:
            raise WriteLimitReached()


@dataclass(frozen=True, slots=True)
class PurgeExpiredDemoData:
    """Delete demo data older than the retention period. The caller commits."""

    uow: UnitOfWork
    retention: timedelta

    def __call__(self, now: datetime) -> PurgeReport:
        return self.uow.demo_data.purge_created_before(now - self.retention)
