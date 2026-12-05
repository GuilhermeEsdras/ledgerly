"""One class per thing a client can ask for. Each depends only on a UnitOfWork (a port).

Use cases change state inside the unit of work and never commit: the caller decides the
transaction boundary (app.application.idempotency.run_idempotent for every write), so the
money movement and the idempotency record are saved together or not at all.
"""

from app.application.use_cases.accounts import (
    MAX_ACCOUNTS_PER_LOOKUP,
    GetAccount,
    GetAccounts,
    OpenAccount,
)
from app.application.use_cases.movements import Deposit, MovementCommand, Withdraw
from app.application.use_cases.statement import ListStatement, StatementPage
from app.application.use_cases.transfer import Transfer, TransferCommand, TransferResult

__all__ = [
    "MAX_ACCOUNTS_PER_LOOKUP",
    "Deposit",
    "GetAccount",
    "GetAccounts",
    "ListStatement",
    "MovementCommand",
    "OpenAccount",
    "StatementPage",
    "Transfer",
    "TransferCommand",
    "TransferResult",
    "Withdraw",
]
