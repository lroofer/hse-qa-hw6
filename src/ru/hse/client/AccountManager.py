from collections import deque
from collections.abc import Callable
from threading import Lock

from ru.hse.Account import Account
from ru.hse.IAccountDataSource import IAccountDataSource
from ru.hse.IAuthorizationSource import IAuthorizationSource
from ru.hse.OperationException import OperationException
from ru.hse.OperationResponse import OperationResponse

_COMMON_ERRORS = {OperationResponse.CONNECTION_ERROR, OperationResponse.UNDEFINED_ERROR}
_LOGIN_ERRORS = _COMMON_ERRORS | {
    OperationResponse.NO_USER_INCORRECT_PASSWORD,
    OperationResponse.ALREADY_LOGGED,
}


class AccountManager:
    server_auth_data: IAuthorizationSource
    server_accounts_data: IAccountDataSource

    def __init__(
        self, serv: IAuthorizationSource, server_accounts_data: IAccountDataSource
    ):
        self.exceptions_list: deque[OperationException] = deque()
        self.accounts_lock = Lock()
        self.exceptions_lock = Lock()
        self.active_accounts: dict[str, Account] = {}
        self.init(serv, server_accounts_data)

    @staticmethod
    def get_encoded_password(password: str | None = None) -> str | None:
        return f"encoded_{password}" if password else None

    def init(self, auth_source: IAuthorizationSource, data_source: IAccountDataSource):
        if hasattr(self, "server_auth_data"):
            raise OperationException(OperationResponse.ALREADY_INITIATED_RESPONSE)
        if auth_source is None or data_source is None:
            raise OperationException(OperationResponse.NULL_ARGUMENT_EXCEPTION)
        self.server_auth_data = auth_source
        self.server_accounts_data = data_source

    def register(self, login: str, password: str) -> Account | None:
        return self._open_account(login, password, self.call_register, registering=True)

    def login(self, login: str, password: str) -> Account | None:
        return self._open_account(login, password, self.call_login, registering=False)

    @staticmethod
    def _duplicate(active: Account, registering: bool) -> OperationResponse:
        if registering:
            return OperationResponse.ALREADY_INITIATED_RESPONSE
        return OperationResponse(
            OperationResponse.ALREADY_LOGGED, active.active_session
        )

    def _open_account(
        self,
        login: str,
        password: str,
        request: Callable[[str, str], OperationResponse],
        *,
        registering: bool,
    ) -> Account | None:
        encoded = self.get_encoded_password(password)
        if not login or encoded is None:
            self.register_exception(
                OperationException(OperationResponse.NULL_ARGUMENT_EXCEPTION)
            )
            return None

        with self.accounts_lock:
            active = self.active_accounts.get(login)
            if active is not None:
                error = self._duplicate(active, registering)
                self.register_exception(OperationException(error))
                return None
            response = request(login, encoded)
            if response.code == OperationResponse.SUCCEED and isinstance(
                response.body, Account
            ):
                self.active_accounts[login] = response.body
                return response.body
            if response.code == OperationResponse.ALREADY_INITIATED:
                response = OperationResponse(
                    OperationResponse.INCORRECT_RESPONSE, response
                )
            self.register_exception(OperationException(response))
            return None

    def call_register(self, login: str, password: str) -> OperationResponse:
        response = self.server_auth_data.register(login, password)
        return self._account_response(
            login, response, _COMMON_ERRORS | {OperationResponse.ALREADY_INITIATED}
        )

    def call_login(self, login: str, password: str) -> OperationResponse:
        return self._account_response(
            login, self.server_auth_data.login(login, password), _LOGIN_ERRORS
        )

    def _account_response(
        self, login: str, response: OperationResponse, accepted_errors: set[int]
    ) -> OperationResponse:
        if response.code in accepted_errors:
            return response
        if response.code == OperationResponse.SUCCEED and type(response.body) is int:
            account = Account(login)
            account.active_session = response.body
            account.init_data_storage(self.server_accounts_data)
            return OperationResponse(OperationResponse.SUCCEED, account)
        return OperationResponse(OperationResponse.INCORRECT_RESPONSE, response)

    def call_logout(self, account: Account) -> OperationResponse:
        session = account.get_active_session()
        if session is None:
            return OperationResponse.NOT_LOGGED_RESPONSE
        response = self.server_auth_data.logout(account.get_login(), session)
        if response.code in _COMMON_ERRORS | {
            OperationResponse.SUCCEED,
            OperationResponse.NOT_LOGGED,
            OperationResponse.INCORRECT_SESSION,
        }:
            return response
        return OperationResponse(OperationResponse.INCORRECT_RESPONSE, response)

    def logout(self, account: Account | None) -> bool:
        if account is None or not account.get_login():
            self.register_exception(
                OperationException(OperationResponse.NULL_ARGUMENT_EXCEPTION)
            )
            return False
        with self.accounts_lock:
            login = account.get_login()
            active = self.active_accounts.get(login)
            if active is None:
                self.register_exception(
                    OperationException(OperationResponse.NOT_LOGGED_RESPONSE)
                )
                return False
            response = self.call_logout(active)
            if response.code == OperationResponse.SUCCEED:
                del self.active_accounts[login]
                return True
            self.register_exception(OperationException(response))
            return False

    def register_exception(self, exception: OperationException) -> None:
        with self.exceptions_lock:
            self.exceptions_list.append(exception)

    def get_exceptions(self) -> list[OperationException]:
        with self.exceptions_lock:
            return list(self.exceptions_list)
