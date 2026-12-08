import time
from datetime import datetime
from pathlib import Path
import paramiko
import pytest
from .client import client as start_client, SERVER_IP

USERNAME = "panow_io32"
KEY_FILE = Path.home() / ".ssh" / "lab7"


def pytest_addoption(parser):
    parser.addoption("--case", default="normal",
                     choices=["normal", "limited", "wrong_port"])


def is_port_listening(ssh):
    _, output, _ = ssh.exec_command("ss -H -ltn 'sport = :5201'", timeout=5)
    return bool(output.read().strip())


@pytest.fixture(scope="function")
def server():
    ssh = paramiko.SSHClient()
    ssh.load_system_host_keys(str(Path.home() / ".ssh" / "known_hosts"))
    try:
        ssh.connect(SERVER_IP, username=USERNAME, key_filename=str(KEY_FILE),
                    look_for_keys=False, allow_agent=False, timeout=5, auth_timeout=5)
        print("SSH connection established")
        assert not is_port_listening(ssh), "Port 5201 is already in use"
        _, output, error = ssh.exec_command(f"timeout -k 2s 25s iperf3 -s -1 -B {SERVER_IP} -p 5201")
        try:
            for _ in range(10):
                if is_port_listening(ssh):
                    break
                if output.channel.exit_status_ready():
                    pytest.fail(error.read().decode() or "Server exited")
                time.sleep(0.2)
            else:
                pytest.fail("iperf3 server did not start")
            print("iperf3 server started")
            yield 5201
        finally:
            # The remote timeout also stops the server in wrong_port.
            output.channel.recv_exit_status()
    finally:
        ssh.close()
        print("SSH connection closed")


@pytest.fixture(scope="function")
def client(server, request):
    case = request.config.getoption("--case")
    port = 5202 if case == "wrong_port" else server
    rate = "10M" if case == "limited" else None
    output, error = start_client(SERVER_IP, port, rate)
    with open("results.log", "a", encoding="utf-8") as log:
        log.write(f"\n--- {datetime.now():%d.%m.%Y %H:%M:%S} ---\n")
        log.write(f"Test case: {case}\n")
        log.write(f"Output:\n{output.strip() or 'No output'}\n")
        log.write(f"Errors:\n{error.strip() or 'No errors'}\n")
    return output, error
