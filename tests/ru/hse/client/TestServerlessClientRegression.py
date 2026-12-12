from unittest.mock import Mock, create_autospec, patch

import pytest

from ru.hse.Account import Account
from ru.hse.IAccountDataSource import IAccountDataSource
from ru.hse.IAuthorizationSource import IAuthorizationSource
from ru.hse.OperationResponse import OperationResponse
from ru.hse.client.AccountManager import AccountManager
from ru.hse.client.ApiClient import ApiClient
from ClientTestData import SAMPLE_PASSWORD


@pytest.mark.parametrize(
    ("value", "payload"),
    [
        (
            -42,
            "rO0ABXNyAA5qYXZhLmxhbmcuTG9uZzuL5JDMjyPfAgABSgAFdmFsdWV4cgAQamF2"
            "YS5sYW5nLk51bWJlcoaslR0LlOCLAgAAeHD/////////1g==",
        ),
        (
            12.5,
            "rO0ABXNyABBqYXZhLmxhbmcuRG91YmxlgLPCSilr+wQCAAFEAAV2YWx1ZXhyABBq"
            "YXZhLmxhbmcuTnVtYmVyhqyVHQuU4IsCAAB4cEApAAAAAAAA",
        ),
    ],
)
def test_java_number_in_both_directions(value, payload):
    wire = f"0|2|{payload}"
    assert OperationResponse.from_string(wire).body == value
    response = OperationResponse(OperationResponse.SUCCEED, value)
    assert response.to_result_string() == wire


def test_nested_message_with_separator():
    response = OperationResponse.from_string("4|3|5|1|left|right")
    assert str(response) == "INCORRECT RESPONCE[UNDEFINED ERROR[left|right]]"
    assert response.to_result_string() == "4|3|5|1|left|right"


def test_malformed_number():
    response = OperationResponse.from_string("0|2|bad")
    assert response.code == OperationResponse.UNDEFINED_ERROR


def test_invalid_code_keeps_original_message():
    wire = "unknown|1|details"
    response = OperationResponse.from_string(wire)
    assert response.code == OperationResponse.UNDEFINED_ERROR
    assert response.body == wire


def test_withdraw_no_money_without_balance():
    login = "user"
    session = 1
    amount = 100.0
    source = create_autospec(IAccountDataSource)
    original = OperationResponse(OperationResponse.NO_MONEY)
    source.withdraw.return_value = original
    account = Account(login)
    account.init_data_storage(source)
    account.active_session = session

    response = account.withdraw(amount)

    source.withdraw.assert_called_once_with(login, session, amount)
    assert response.code == OperationResponse.INCORRECT_RESPONSE
    assert response.body is original


@pytest.mark.parametrize("keyword", ["balance", "amount"])
def test_deposit_accepts_interface_and_client_keywords(keyword):
    with patch("ru.hse.client.ApiClient.requests.post") as post:
        post.return_value = Mock(text="0")
        client = ApiClient("http://localhost")
        result = client.deposit("user", 0, **{keyword: 25.0})
    assert result.code == OperationResponse.SUCCEED
    post.assert_called_once_with(
        "http://localhost/account/deposit",
        json={"login": "user", "session": 0, "amount": 25.0},
        timeout=5,
    )


def test_session_zero_can_be_closed():
    auth = create_autospec(IAuthorizationSource)
    auth.register.return_value = OperationResponse(OperationResponse.SUCCEED, 0)
    auth.logout.return_value = OperationResponse.SUCCEED_RESPONSE
    manager = AccountManager(auth, create_autospec(IAccountDataSource))
    account = manager.register("user", SAMPLE_PASSWORD)
    assert account is not None
    assert account.active_session == 0
    assert manager.logout(account)
    auth.logout.assert_called_once_with("user", 0)
