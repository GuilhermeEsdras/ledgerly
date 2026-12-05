"""FastAPI dependencies: how a request gets its session, unit of work and idempotency runner."""

from collections.abc import Callable, Iterator
from datetime import UTC, datetime
from typing import Annotated

from fastapi import Depends, Header, Request
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.application.demo_limits import WriteQuota
from app.application.idempotency import run_idempotent
from app.application.ports import UnitOfWork
from app.infrastructure.db.engine import SessionFactory
from app.infrastructure.unit_of_work import SqlAlchemyUnitOfWork


def get_session(request: Request) -> Iterator[Session]:
    """One database session per request, always closed (and rolled back if not committed)."""
    factory: SessionFactory = request.app.state.session_factory
    with factory() as session:
        yield session


SessionDep = Annotated[Session, Depends(get_session)]


def get_unit_of_work(session: SessionDep) -> UnitOfWork:
    return SqlAlchemyUnitOfWork(session)


UnitOfWorkDep = Annotated[UnitOfWork, Depends(get_unit_of_work)]

IdempotencyKeyHeader = Annotated[
    str | None,
    Header(
        alias="Idempotency-Key",
        min_length=1,
        max_length=255,
        description=(
            "Any unique string per logical operation (a UUID is enough). Retrying with the "
            "same key returns the original response instead of repeating the operation."
        ),
    ),
]


class IdempotentWrite:
    """Runs a route's write once per Idempotency-Key and answers with the stored response.

    The route only says what to do. The endpoint fingerprint comes from the request itself
    and the success status from the route's own `status_code`, so neither is repeated.
    """

    def __init__(
        self, request: Request, uow: UnitOfWorkDep, idempotency_key: IdempotencyKeyHeader = None
    ) -> None:
        self._request = request
        self._key = idempotency_key
        self.uow = uow

    def __call__(self, payload: BaseModel, operation: Callable[[], BaseModel]) -> JSONResponse:
        quota: WriteQuota = self._request.app.state.write_quota
        result = run_idempotent(
            self.uow,
            key=self._key,
            endpoint=self._endpoint(),
            payload=payload.model_dump(mode="json"),
            status_code=self._request.scope["route"].status_code or 200,
            operation=lambda: operation().model_dump(mode="json"),
            before_write=lambda: quota.ensure_room(self.uow, datetime.now(UTC)),
        )
        headers = {"Idempotent-Replayed": "true"} if result.replayed else None
        return JSONResponse(status_code=result.status_code, content=result.body, headers=headers)

    def _endpoint(self) -> str:
        # "POST /accounts/<id>/deposits": the path inside the API, without the mount prefix.
        root = self._request.scope.get("root_path", "")
        return f"{self._request.method} {self._request.url.path.removeprefix(root)}"


IdempotentDep = Annotated[IdempotentWrite, Depends()]
