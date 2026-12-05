"""Business errors. They say *what* went wrong, never *how* to answer it.

There is no HTTP here: the status code for each code lives in one map, in
app/interfaces/http/errors.py. A CLI or a queue worker could reuse these errors unchanged.
"""

from enum import StrEnum


class ErrorCode(StrEnum):
    """Every stable code a client may receive in {"error": {"code": ...}}.

    The OpenAPI schema exposes this enum, so the front end's generated types list the same
    codes and its translations are checked against them.
    """

    # A request that doesn't match the schema. Raised by the HTTP layer, listed here so the
    # enum is the complete list a client must handle.
    VALIDATION_ERROR = "validation_error"
    ACCOUNT_NOT_FOUND = "account_not_found"
    INSUFFICIENT_FUNDS = "insufficient_funds"
    SAME_ACCOUNT_TRANSFER = "same_account_transfer"
    INVALID_AMOUNT = "invalid_amount"
    INVALID_OWNER_NAME = "invalid_owner_name"
    IDEMPOTENCY_KEY_REUSED = "idempotency_key_reused"
    WRITE_LIMIT_REACHED = "write_limit_reached"


class DomainError(Exception):
    """Base class: a rule of the business was broken. Carries a code and a readable message."""

    code: ErrorCode

    def __init__(self, message: str) -> None:
        super().__init__(message)
        self.message = message


class AccountNotFound(DomainError):
    code = ErrorCode.ACCOUNT_NOT_FOUND

    def __init__(self) -> None:
        super().__init__("Account not found.")


class InsufficientFunds(DomainError):
    code = ErrorCode.INSUFFICIENT_FUNDS

    def __init__(self) -> None:
        super().__init__("Insufficient funds for this operation.")


class SameAccountTransfer(DomainError):
    code = ErrorCode.SAME_ACCOUNT_TRANSFER

    def __init__(self) -> None:
        super().__init__("Source and destination accounts must be different.")


class InvalidAmount(DomainError):
    code = ErrorCode.INVALID_AMOUNT

    def __init__(self, message: str = "Amount must be a positive whole number of cents.") -> None:
        super().__init__(message)


class InvalidOwnerName(DomainError):
    code = ErrorCode.INVALID_OWNER_NAME

    def __init__(self, message: str = "Owner name can't be blank or too long.") -> None:
        super().__init__(message)
