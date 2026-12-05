"""The single map from error code to HTTP status, plus the handlers that use it.

Adding an ErrorCode without a status here fails tests/unit/test_http_errors.py, so a new
business error can't silently become a 500 or be missing from the OpenAPI schema.
"""

from collections import defaultdict
from typing import Any

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from app.domain.errors import DomainError, ErrorCode
from app.interfaces.http.schemas import ErrorDetail, ErrorResponse, FieldError

HTTP_STATUS: dict[ErrorCode, int] = {
    ErrorCode.VALIDATION_ERROR: 422,
    ErrorCode.ACCOUNT_NOT_FOUND: 404,
    ErrorCode.INSUFFICIENT_FUNDS: 409,
    ErrorCode.SAME_ACCOUNT_TRANSFER: 422,
    ErrorCode.INVALID_AMOUNT: 422,
    ErrorCode.INVALID_OWNER_NAME: 422,
    ErrorCode.IDEMPOTENCY_KEY_REUSED: 422,
    ErrorCode.WRITE_LIMIT_REACHED: 429,
}


def error_body(
    code: ErrorCode, message: str, fields: list[FieldError] | None = None
) -> dict[str, Any]:
    detail = ErrorDetail(code=code, message=message, fields=fields)
    return ErrorResponse(error=detail).model_dump(mode="json", exclude_none=True)


def responses(*codes: ErrorCode) -> dict[int | str, dict[str, Any]]:
    """OpenAPI `responses` for a route, grouped by status, built from HTTP_STATUS.

    Every route with parameters can fail validation, so validation_error is always listed.
    """
    by_status: dict[int, list[str]] = defaultdict(list)
    for code in (ErrorCode.VALIDATION_ERROR, *codes):
        by_status[HTTP_STATUS[code]].append(code.value)
    return {
        status: {"model": ErrorResponse, "description": "Error codes: " + ", ".join(names)}
        for status, names in sorted(by_status.items())
    }


def register_error_handlers(api: FastAPI) -> None:
    @api.exception_handler(DomainError)
    def handle_domain_error(_: Request, error: DomainError) -> JSONResponse:
        return JSONResponse(
            status_code=HTTP_STATUS[error.code], content=error_body(error.code, error.message)
        )

    @api.exception_handler(RequestValidationError)
    def handle_validation_error(_: Request, error: RequestValidationError) -> JSONResponse:
        fields = [
            FieldError(field=".".join(str(part) for part in item["loc"]), message=item["msg"])
            for item in error.errors()
        ]
        body = error_body(ErrorCode.VALIDATION_ERROR, "Some fields are not valid.", fields)
        return JSONResponse(status_code=HTTP_STATUS[ErrorCode.VALIDATION_ERROR], content=body)
