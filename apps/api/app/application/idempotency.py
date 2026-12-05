"""Run a write at most once per Idempotency-Key (docs/en/DECISIONS.md #3).

All in one database transaction:
1. Key already stored? Return the stored response; no new work.
2. Otherwise run the operation, store the key with its response, commit.
3. If a concurrent request with the same key committed first, saving our key fails: roll back
   everything (including the money movement) and return the response the other one stored.

Errors (404, 409, ...) are not stored: the transaction rolls back, so the client can fix the
problem and retry with the same key. This module is also the transaction boundary for every
write, with or without a key: the use cases change state, this decides when it is saved.
"""

from __future__ import annotations

import hashlib
import json
from collections.abc import Callable
from dataclasses import dataclass
from typing import Any

from app.application.ports import KeyAlreadyStored, StoredResponse, UnitOfWork
from app.domain.errors import DomainError, ErrorCode


class IdempotencyKeyReused(DomainError):
    """A key sent again with a different request: a client bug, never a silent replay."""

    code = ErrorCode.IDEMPOTENCY_KEY_REUSED

    def __init__(self) -> None:
        super().__init__("This Idempotency-Key was already used for a different request.")


@dataclass(frozen=True, slots=True)
class IdempotentResult:
    status_code: int
    body: dict[str, Any]
    replayed: bool


def request_hash(endpoint: str, payload: dict[str, Any]) -> str:
    """Fingerprint of a request, so a reused key with another body is caught."""
    canonical = json.dumps({"endpoint": endpoint, "payload": payload}, sort_keys=True)
    return hashlib.sha256(canonical.encode()).hexdigest()


def run_idempotent(
    uow: UnitOfWork,
    *,
    key: str | None,
    endpoint: str,
    payload: dict[str, Any],
    status_code: int,
    operation: Callable[[], dict[str, Any]],
    before_write: Callable[[], None] | None = None,
) -> IdempotentResult:
    """`before_write` runs only for a new write, never for a replay: a retry of a write that
    already happened must get its answer even when the demo is at its write limit."""
    fingerprint = request_hash(endpoint, payload)

    if key is not None and (stored := uow.idempotency.get(key)) is not None:
        return _replay(stored, fingerprint)

    try:
        if before_write is not None:
            before_write()
        body = operation()
        if key is not None:
            uow.idempotency.save(key, StoredResponse(endpoint, fingerprint, status_code, body))
        uow.commit()
    except KeyAlreadyStored:
        uow.rollback()
        stored = uow.idempotency.get(key) if key is not None else None
        if stored is None:  # pragma: no cover - the conflicting row was committed
            raise
        return _replay(stored, fingerprint)
    except Exception:
        uow.rollback()
        raise

    return IdempotentResult(status_code=status_code, body=body, replayed=False)


def _replay(stored: StoredResponse, fingerprint: str) -> IdempotentResult:
    if stored.request_hash != fingerprint:
        raise IdempotencyKeyReused()
    return IdempotentResult(status_code=stored.status_code, body=stored.body, replayed=True)
