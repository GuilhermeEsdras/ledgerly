"""Domain errors and the single JSON shape the API uses for them.

Services raise these; the handler in app.main turns them into
{"error": {"code": "...", "message": "..."}} with the right status code, so the front end
can branch on a stable `code` instead of parsing messages.
"""


class AppError(Exception):
    status_code = 400
    code = "bad_request"

    def __init__(self, message: str) -> None:
        super().__init__(message)
        self.message = message


class AccountNotFound(AppError):
    status_code = 404
    code = "account_not_found"

    def __init__(self) -> None:
        super().__init__("Account not found.")


class InsufficientFunds(AppError):
    status_code = 409
    code = "insufficient_funds"

    def __init__(self) -> None:
        super().__init__("Insufficient funds for this operation.")


class SameAccountTransfer(AppError):
    status_code = 422
    code = "same_account_transfer"

    def __init__(self) -> None:
        super().__init__("Source and destination accounts must be different.")


class IdempotencyKeyReused(AppError):
    status_code = 422
    code = "idempotency_key_reused"

    def __init__(self) -> None:
        super().__init__("This Idempotency-Key was already used for a different request.")
