from typing import Any

from sqlalchemy.orm import Session

from app.models import IdempotencyKey


def get(session: Session, key: str) -> IdempotencyKey | None:
    return session.get(IdempotencyKey, key)


def add(
    session: Session,
    *,
    key: str,
    endpoint: str,
    request_hash: str,
    response_status: int,
    response_body: dict[str, Any],
) -> None:
    session.add(
        IdempotencyKey(
            key=key,
            endpoint=endpoint,
            request_hash=request_hash,
            response_status=response_status,
            response_body=response_body,
        )
    )
    session.flush()
