"""Runs a write operation at most once per Idempotency-Key (docs/DECISIONS.md #3).

Flow, all in one database transaction:
1. Key already stored? Return the stored response (no new work).
2. Otherwise run the operation and store the key with its response, then commit.
3. If a concurrent request with the same key committed first, our INSERT of the key hits the
   primary key: roll back everything we did (including the money movement) and return the
   response the other request stored.

Errors (404, 409, ...) are not stored: the transaction rolls back, so the client can fix
the problem and retry with the same key.
"""

import hashlib
import json
from collections.abc import Callable
from dataclasses import dataclass
from typing import Any

from psycopg.errors import UniqueViolation
from pydantic import BaseModel
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.errors import IdempotencyKeyReused
from app.models import IdempotencyKey
from app.repositories import idempotency

KEY_CONSTRAINT = "pk_idempotency_keys"


@dataclass(frozen=True)
class IdempotentResult:
    status_code: int
    body: dict[str, Any]
    replayed: bool


def request_hash(endpoint: str, payload: BaseModel) -> str:
    canonical = json.dumps(
        {"endpoint": endpoint, "payload": payload.model_dump(mode="json")}, sort_keys=True
    )
    return hashlib.sha256(canonical.encode()).hexdigest()


def run_idempotent(
    session: Session,
    *,
    key: str | None,
    endpoint: str,
    payload: BaseModel,
    status_code: int,
    operation: Callable[[], BaseModel],
) -> IdempotentResult:
    fingerprint = request_hash(endpoint, payload)

    if key is not None and (stored := idempotency.get(session, key)) is not None:
        return _replay(stored, fingerprint)

    try:
        body = operation().model_dump(mode="json")
        if key is not None:
            idempotency.add(
                session,
                key=key,
                endpoint=endpoint,
                request_hash=fingerprint,
                response_status=status_code,
                response_body=body,
            )
        session.commit()
    except IntegrityError as error:
        session.rollback()
        if key is None or not _is_key_conflict(error):
            raise
        stored = idempotency.get(session, key)
        if stored is None:  # pragma: no cover - the conflicting row was committed
            raise
        return _replay(stored, fingerprint)
    except Exception:
        session.rollback()
        raise

    return IdempotentResult(status_code=status_code, body=body, replayed=False)


def _replay(stored: IdempotencyKey, fingerprint: str) -> IdempotentResult:
    if stored.request_hash != fingerprint:
        raise IdempotencyKeyReused()
    return IdempotentResult(
        status_code=stored.response_status, body=stored.response_body, replayed=True
    )


def _is_key_conflict(error: IntegrityError) -> bool:
    original = error.orig
    return isinstance(original, UniqueViolation) and original.diag.constraint_name == KEY_CONSTRAINT
