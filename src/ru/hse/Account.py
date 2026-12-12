from ru.hse.IAccountDataSource import IAccountDataSource
from ru.hse.OperationResponse import OperationResponse

_STORAGE_ERRORS = (OperationResponse.CONNECTION_ERROR, OperationResponse.NOT_LOGGED)
_SESSION_ERRORS = (*_STORAGE_ERRORS, OperationResponse.INCORRECT_SESSION)


class Account:
    def __init__(self, login: str):
        self.login = login
        self.storage: IAccountDataSource | None = None
        self.active_session: int | None = None

    def get_login(self) -> str:
        return self.login

    def get_active_session(self) -> int | None:
        return self.active_session

    def init_data_storage(self, accounts_data: IAccountDataSource) -> None:
        self.storage = accounts_data

    @staticmethod
    def _balance_result(
        response: OperationResponse,
        empty_codes: tuple[int, ...],
        balance_codes: tuple[int, ...] = (OperationResponse.SUCCEED,),
    ) -> OperationResponse:
        code = response.code
        if code in empty_codes:
            return OperationResponse(code)
        if code == OperationResponse.UNDEFINED_ERROR:
            return response
        if code in balance_codes and isinstance(response.body, float):
            return response
        return OperationResponse(OperationResponse.INCORRECT_RESPONSE, response)

    def withdraw(self, amount: float) -> OperationResponse:
        if self.storage is None:
            return OperationResponse.CONNECTION_ERROR_RESPONSE
        if self.active_session is None:
            return OperationResponse.NOT_LOGGED_RESPONSE
        response = self.storage.withdraw(self.login, self.active_session, amount)
        return self._balance_result(
            response,
            _SESSION_ERRORS,
            (OperationResponse.SUCCEED, OperationResponse.NO_MONEY),
        )

    def deposit(self, amount: float) -> OperationResponse:
        if self.storage is None:
            return OperationResponse.CONNECTION_ERROR_RESPONSE
        if self.active_session is None:
            return OperationResponse.NOT_LOGGED_RESPONSE
        response = self.storage.deposit(self.login, self.active_session, amount)
        return self._balance_result(response, _STORAGE_ERRORS)

    def get_balance(self) -> OperationResponse:
        if self.storage is None:
            return OperationResponse.CONNECTION_ERROR_RESPONSE
        if self.active_session is None:
            return OperationResponse.NOT_LOGGED_RESPONSE
        response = self.storage.get_balance(self.login, self.active_session)
        return self._balance_result(response, _SESSION_ERRORS)
