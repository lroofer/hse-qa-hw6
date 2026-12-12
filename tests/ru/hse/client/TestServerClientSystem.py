import os
from pathlib import Path
import shutil
import socket
import subprocess  # nosec B404
import time
from uuid import uuid4

import pytest

from ru.hse.client.Client import Client
from ClientTestData import SAMPLE_PASSWORD

_SERVER_READY = "Enter stop to stop a server:"
_STARTUP_TIMEOUT = 15
_LOG_TAIL_LINES = 20


def _wait_for_server(process: subprocess.Popen[str], log_path: Path, port: int) -> None:
    deadline = time.monotonic() + _STARTUP_TIMEOUT
    while True:
        status = process.poll()
        log = log_path.read_text(encoding="utf-8", errors="replace")
        if status is not None:
            reason = f"exited with status {status}"
            break
        if _SERVER_READY in log:
            return
        if time.monotonic() >= deadline:
            reason = f"was not ready after {_STARTUP_TIMEOUT} seconds"
            break
        time.sleep(0.1)

    tail = "\n".join(log.splitlines()[-_LOG_TAIL_LINES:]) or "(empty)"
    pytest.fail(f"Java server on port {port} {reason}.\n{log_path.name}:\n{tail}")


@pytest.fixture(scope="module")
def server_url(tmp_path_factory):
    external = os.getenv("SERVER_URL")
    if external:
        yield external
        return

    java = shutil.which("java")
    if java is None:
        pytest.fail("The system tests require Java 17 or newer")
    jar = Path(__file__).resolve().parents[4] / "server" / "HomeTask04Java.jar"
    host = "127.0.0.1"
    with socket.socket() as reservation:
        reservation.bind((host, 0))
        port = reservation.getsockname()[1]
    workdir = tmp_path_factory.mktemp("server")
    log_path = workdir / "server.log"
    with (
        log_path.open("w") as log,
        subprocess.Popen(  # nosec B603
            [java, "-jar", str(jar), str(port)],
            cwd=workdir,
            stdin=subprocess.PIPE,
            stdout=log,
            stderr=subprocess.STDOUT,
            text=True,
        ) as process,
    ):
        try:
            _wait_for_server(process, log_path, port)
            yield f"http://{host}:{port}"
        finally:
            try:
                process.communicate("stop\n", timeout=5)
            except subprocess.TimeoutExpired:
                process.kill()
                process.wait()


@pytest.fixture
def client(server_url):
    return Client(server_url, None)


class TestServerClientSystem:
    def test_client_register_success(self, client):
        login = f"loginRegisterCorrect_{uuid4().hex[:12]}"
        account = client.register(login, SAMPLE_PASSWORD)
        assert account is not None
        assert account.active_session is not None
        assert client.logout(account)

    def test_client_login_success(self, client):
        login = f"loginCorrectForRelogin_{uuid4().hex[:12]}"
        account = client.register(login, SAMPLE_PASSWORD)
        assert account is not None
        assert client.logout(account)

        account = client.login(login, SAMPLE_PASSWORD)
        assert account is not None
        assert account.active_session is not None
        assert client.logout(account)
