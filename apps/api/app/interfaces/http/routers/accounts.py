"""Thin routes: parse the request, call one use case, shape the response."""

import uuid
from typing import Annotated

from fastapi import APIRouter, Query
from fastapi.responses import JSONResponse

from app.application.use_cases import (
    MAX_ACCOUNTS_PER_LOOKUP,
    Deposit,
    GetAccount,
    GetAccounts,
    ListStatement,
    MovementCommand,
    OpenAccount,
    Withdraw,
)
from app.domain.errors import ErrorCode
from app.interfaces.http.deps import IdempotentDep, UnitOfWorkDep
from app.interfaces.http.errors import responses
from app.interfaces.http.schemas import (
    AccountCreate,
    AccountOut,
    MovementCreate,
    TransactionOut,
    TransactionPage,
)

router = APIRouter(prefix="/accounts", tags=["accounts"])

NOT_FOUND = ErrorCode.ACCOUNT_NOT_FOUND
REUSED_KEY = ErrorCode.IDEMPOTENCY_KEY_REUSED
LIMIT = ErrorCode.WRITE_LIMIT_REACHED


@router.post(
    "",
    status_code=201,
    response_model=AccountOut,
    responses=responses(ErrorCode.INVALID_OWNER_NAME, REUSED_KEY, LIMIT),
)
def create_account(body: AccountCreate, write: IdempotentDep) -> JSONResponse:
    """Open an account with a zero balance."""
    return write(body, lambda: AccountOut.from_domain(OpenAccount(write.uow)(body.owner_name)))


@router.get("", responses=responses())
def list_accounts(
    uow: UnitOfWorkDep,
    ids: Annotated[
        list[uuid.UUID],
        Query(
            max_length=MAX_ACCOUNTS_PER_LOOKUP,
            description="Repeat the parameter: ?ids=<uuid>&ids=<uuid>. Unknown ids are skipped.",
        ),
    ],
) -> list[AccountOut]:
    """Several accounts at once, in the order asked: one request for a whole list of cards."""
    return [AccountOut.from_domain(account) for account in GetAccounts(uow)(ids)]


@router.get("/{account_id}", responses=responses(NOT_FOUND))
def get_account(account_id: uuid.UUID, uow: UnitOfWorkDep) -> AccountOut:
    return AccountOut.from_domain(GetAccount(uow)(account_id))


@router.post(
    "/{account_id}/deposits",
    status_code=201,
    response_model=TransactionOut,
    responses=responses(NOT_FOUND, ErrorCode.INVALID_AMOUNT, REUSED_KEY, LIMIT),
)
def deposit(account_id: uuid.UUID, body: MovementCreate, write: IdempotentDep) -> JSONResponse:
    command = MovementCommand(account_id, body.amount_cents, body.description)
    return write(body, lambda: TransactionOut.from_domain(Deposit(write.uow)(command)))


@router.post(
    "/{account_id}/withdrawals",
    status_code=201,
    response_model=TransactionOut,
    responses=responses(
        NOT_FOUND, ErrorCode.INSUFFICIENT_FUNDS, ErrorCode.INVALID_AMOUNT, REUSED_KEY, LIMIT
    ),
)
def withdraw(account_id: uuid.UUID, body: MovementCreate, write: IdempotentDep) -> JSONResponse:
    command = MovementCommand(account_id, body.amount_cents, body.description)
    return write(body, lambda: TransactionOut.from_domain(Withdraw(write.uow)(command)))


@router.get("/{account_id}/transactions", responses=responses(NOT_FOUND))
def list_transactions(
    account_id: uuid.UUID,
    uow: UnitOfWorkDep,
    limit: Annotated[int, Query(ge=1, le=100)] = 20,
    before: Annotated[int | None, Query(description="next_cursor from the previous page")] = None,
) -> TransactionPage:
    """Account statement, newest first."""
    page = ListStatement(uow)(account_id, limit=limit, before=before)
    return TransactionPage.from_domain(page)
