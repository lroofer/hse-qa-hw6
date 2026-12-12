import os
import shutil
import subprocess  # nosec B404

import requests

from ru.hse.IAccountDataSource import IAccountDataSource
from ru.hse.IAuthorizationSource import IAuthorizationSource
from ru.hse.OperationResponse import OperationResponse

_REQUEST_TIMEOUT = 5


class ApiClient(IAccountDataSource, IAuthorizationSource):
    def __init__(self, url: str):
        self.connection_uri = url.rstrip("/")

    def _post(self, path: str, **fields: str | int | float) -> OperationResponse:
        try:
            response = requests.post(
                self.connection_uri + path, json=fields, timeout=_REQUEST_TIMEOUT
            )
            response.raise_for_status()
            return OperationResponse.from_string(response.text)
        except requests.ConnectionError as error:
            return OperationResponse(OperationResponse.CONNECTION_ERROR, str(error))
        except requests.RequestException as error:
            return OperationResponse(OperationResponse.UNDEFINED_ERROR, str(error))

    def withdraw(self, login: str, session: int, balance: float) -> OperationResponse:
        return self._post(
            "/account/withdraw", login=login, session=session, amount=balance
        )

    def deposit(
        self,
        login: str,
        session: int,
        balance: float | None = None,
        *,
        amount: float | None = None,
    ) -> OperationResponse:
        if balance is not None and amount is not None:
            raise TypeError("Pass the deposit amount once")
        value = balance if balance is not None else amount
        if value is None:
            raise TypeError("Missing deposit amount")
        return self._post(
            "/account/deposit", login=login, session=session, amount=value
        )

    def get_balance(self, login: str, session: int) -> OperationResponse:
        return self._post("/account/balance", login=login, session=session)

    def register(self, login: str, password: str) -> OperationResponse:
        return self._post("/register", login=login, password=password)

    def login(self, login: str, password: str) -> OperationResponse:
        return self._post("/login", login=login, password=password)

    def logout(self, login: str, active_session: int) -> OperationResponse:
        return self._post("/account/logout", login=login, session=active_session)

    def ping(self, host: str, retry_count: int) -> bool:
        if not host or host.startswith("-") or retry_count < 1:
            return False
        ping_path = shutil.which("ping", path=os.defpath + os.pathsep + "/sbin")
        if ping_path is None:
            return False
        count_option = "-n" if os.name == "nt" else "-c"
        command = [ping_path, count_option, "1", host]
        return any(self._ping_once(command) for _ in range(retry_count))

    @staticmethod
    def _ping_once(command: list[str]) -> bool:
        try:
            result = subprocess.run(  # nosec B603
                command, timeout=3, capture_output=True
            )
        except (OSError, subprocess.TimeoutExpired):
            return False
        return result.returncode == 0
