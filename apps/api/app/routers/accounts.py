import uuid
from typing import Annotated

from fastapi import APIRouter, Query
from fastapi.responses import JSONResponse

from app.schemas.account import AccountCreate, AccountOut
from app.schemas.error import ErrorResponse
from app.schemas.transaction import MovementCreate, TransactionOut, TransactionPage
from app.services import wallet
from app.services.idempotency import run_idempotent

from .deps import IdempotencyKeyHeader, SessionDep, idempotent_response

router = APIRouter(prefix="/accounts", tags=["accounts"])

NOT_FOUND = {404: {"model": ErrorResponse, "description": "Account not found"}}
REUSED_KEY = {422: {"description": "Validation error or Idempotency-Key reused"}}


@router.post("", status_code=201, response_model=AccountOut, responses=REUSED_KEY)
def create_account(
    body: AccountCreate, session: SessionDep, idempotency_key: IdempotencyKeyHeader = None
) -> JSONResponse:
    """Open an account with a zero balance."""
    result = run_idempotent(
        session,
        key=idempotency_key,
        endpoint="POST /accounts",
        payload=body,
        status_code=201,
        operation=lambda: AccountOut.model_validate(
            wallet.create_account(session, body.owner_name)
        ),
    )
    return idempotent_response(result)


@router.get("/{account_id}", response_model=AccountOut, responses=NOT_FOUND)
def get_account(account_id: uuid.UUID, session: SessionDep) -> AccountOut:
    return AccountOut.model_validate(wallet.get_account(session, account_id))


@router.post(
    "/{account_id}/deposits",
    status_code=201,
    response_model=TransactionOut,
    responses={**NOT_FOUND, **REUSED_KEY},
)
def deposit(
    account_id: uuid.UUID,
    body: MovementCreate,
    session: SessionDep,
    idempotency_key: IdempotencyKeyHeader = None,
) -> JSONResponse:
    result = run_idempotent(
        session,
        key=idempotency_key,
        endpoint=f"POST /accounts/{account_id}/deposits",
        payload=body,
        status_code=201,
        operation=lambda: TransactionOut.model_validate(
            wallet.deposit(session, account_id, body.amount_cents, body.description)
        ),
    )
    return idempotent_response(result)


@router.post(
    "/{account_id}/withdrawals",
    status_code=201,
    response_model=TransactionOut,
    responses={
        **NOT_FOUND,
        **REUSED_KEY,
        409: {"model": ErrorResponse, "description": "Insufficient funds"},
    },
)
def withdraw(
    account_id: uuid.UUID,
    body: MovementCreate,
    session: SessionDep,
    idempotency_key: IdempotencyKeyHeader = None,
) -> JSONResponse:
    result = run_idempotent(
        session,
        key=idempotency_key,
        endpoint=f"POST /accounts/{account_id}/withdrawals",
        payload=body,
        status_code=201,
        operation=lambda: TransactionOut.model_validate(
            wallet.withdraw(session, account_id, body.amount_cents, body.description)
        ),
    )
    return idempotent_response(result)


@router.get("/{account_id}/transactions", response_model=TransactionPage, responses=NOT_FOUND)
def list_transactions(
    account_id: uuid.UUID,
    session: SessionDep,
    limit: Annotated[int, Query(ge=1, le=100)] = 20,
    before: Annotated[int | None, Query(description="next_cursor from the previous page")] = None,
) -> TransactionPage:
    """Account statement, newest first."""
    items, next_cursor = wallet.list_transactions(session, account_id, limit=limit, before=before)
    return TransactionPage(
        items=[TransactionOut.model_validate(item) for item in items], next_cursor=next_cursor
    )
