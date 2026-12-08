"""Scheduled maintenance, called by Vercel Cron once a day (apps/api/vercel.json).

Hidden from the OpenAPI schema: it is not part of the contract the front end uses.
"""

import hmac
from datetime import UTC, datetime, timedelta
from typing import Annotated

from fastapi import APIRouter, Header, HTTPException, Request

from app.application.demo_limits import PurgeExpiredDemoData
from app.interfaces.http.deps import UnitOfWorkDep
from app.settings import Settings

router = APIRouter(prefix="/maintenance", include_in_schema=False)


def _authorized(settings: Settings, authorization: str | None) -> bool:
    if not settings.cron_secret or authorization is None:
        return False
    # Constant-time comparison: the response time says nothing about how much of it matched.
    return hmac.compare_digest(authorization, f"Bearer {settings.cron_secret}")


@router.get("/purge")
def purge_expired_demo_data(
    request: Request,
    uow: UnitOfWorkDep,
    authorization: Annotated[str | None, Header()] = None,
) -> dict[str, int]:
    """Delete demo data older than DEMO_RETENTION_HOURS. Vercel Cron only sends GET."""
    settings: Settings = request.app.state.settings
    if not _authorized(settings, authorization):
        # 404 rather than 401: without the secret, the route doesn't exist.
        raise HTTPException(status_code=404)
    purge = PurgeExpiredDemoData(uow, timedelta(hours=settings.demo_retention_hours))
    report = purge(datetime.now(UTC))
    uow.commit()
    return {
        "accounts": report.accounts,
        "transactions": report.transactions,
        "journal_entries": report.journal_entries,
        "idempotency_keys": report.idempotency_keys,
    }


@router.get("/reconcile")
def reconcile_ledger(
    request: Request,
    uow: UnitOfWorkDep,
    authorization: Annotated[str | None, Header()] = None,
) -> dict[str, object]:
    """Compare every stored balance with the sum of its postings (DECISIONS #14)."""
    if not _authorized(request.app.state.settings, authorization):
        raise HTTPException(status_code=404)
    mismatches = uow.journal.mismatches()
    return {
        "balanced": not mismatches,
        "mismatches": [
            {
                "account_id": str(m.account_id),
                "stored_cents": m.stored_cents,
                "ledger_cents": m.ledger_cents,
            }
            for m in mismatches
        ],
    }
