from app.domain.errors import ErrorCode
from app.interfaces.http.errors import HTTP_STATUS, responses


def test_every_error_code_has_an_http_status() -> None:
    assert set(HTTP_STATUS) == set(ErrorCode)


def test_responses_group_codes_by_status_and_always_list_validation() -> None:
    documented = responses(ErrorCode.ACCOUNT_NOT_FOUND, ErrorCode.SAME_ACCOUNT_TRANSFER)

    assert set(documented) == {404, 422}
    assert "validation_error" in documented[422]["description"]
    assert "same_account_transfer" in documented[422]["description"]
