from fastapi import APIRouter
from fastapi.responses import JSONResponse

from app.schemas.account import AccountSummary
from app.schemas.error import ErrorResponse
from app.schemas.transaction import TransactionOut, TransferCreate, TransferOut
from app.services import wallet
from app.services.idempotency import run_idempotent

from .deps import IdempotencyKeyHeader, SessionDep, idempotent_response

router = APIRouter(prefix="/transfers", tags=["transfers"])


@router.post(
    "",
    status_code=201,
    response_model=TransferOut,
    responses={
        404: {"model": ErrorResponse, "description": "Source or destination not found"},
        409: {"model": ErrorResponse, "description": "Insufficient funds"},
        422: {"description": "Validation error, same account, or Idempotency-Key reused"},
    },
)
def create_transfer(
    body: TransferCreate, session: SessionDep, idempotency_key: IdempotencyKeyHeader = None
) -> JSONResponse:
    """Move money between two accounts, atomically."""

    def operation() -> TransferOut:
        sent, recipient = wallet.transfer(
            session,
            body.from_account_id,
            body.to_account_id,
            body.amount_cents,
            body.description,
        )
        return TransferOut(
            transfer_id=sent.transfer_id,
            to_account=AccountSummary.model_validate(recipient),
            amount_cents=sent.amount_cents,
            transaction=TransactionOut.model_validate(sent),
        )

    result = run_idempotent(
        session,
        key=idempotency_key,
        endpoint="POST /transfers",
        payload=body,
        status_code=201,
        operation=operation,
    )
    return idempotent_response(result)
