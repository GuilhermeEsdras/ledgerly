from fastapi import APIRouter
from fastapi.responses import JSONResponse

from app.application.use_cases import Transfer, TransferCommand
from app.domain.errors import ErrorCode
from app.interfaces.http.deps import IdempotentDep
from app.interfaces.http.errors import responses
from app.interfaces.http.schemas import TransferCreate, TransferOut

router = APIRouter(prefix="/transfers", tags=["transfers"])


@router.post(
    "",
    status_code=201,
    response_model=TransferOut,
    responses=responses(
        ErrorCode.ACCOUNT_NOT_FOUND,
        ErrorCode.INSUFFICIENT_FUNDS,
        ErrorCode.SAME_ACCOUNT_TRANSFER,
        ErrorCode.INVALID_AMOUNT,
        ErrorCode.IDEMPOTENCY_KEY_REUSED,
        ErrorCode.WRITE_LIMIT_REACHED,
    ),
)
def create_transfer(body: TransferCreate, write: IdempotentDep) -> JSONResponse:
    """Move money between two accounts, atomically."""
    command = TransferCommand(
        body.from_account_id, body.to_account_id, body.amount_cents, body.description
    )
    return write(body, lambda: TransferOut.from_domain(Transfer(write.uow)(command)))
