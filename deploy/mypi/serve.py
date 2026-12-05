"""Serve the loopback API and public HTTPS in the same container."""

import http.client
import os
from pathlib import Path
import pwd
import signal
import socket
import ssl
import subprocess
import sys
import threading


def prepare_caddy_state(user: pwd.struct_passwd) -> None:
    for directory in (Path("/data"), Path("/config")):
        ownership = directory.stat()
        if (ownership.st_uid, ownership.st_gid) == (user.pw_uid, user.pw_gid):
            continue

        for current, _, files in os.walk(directory, topdown=False):
            for name in files:
                os.chown(Path(current) / name, user.pw_uid, user.pw_gid, follow_symlinks=False)
            os.chown(current, user.pw_uid, user.pw_gid, follow_symlinks=False)


def check_health() -> bool:
    hostname = os.environ["PROXY_HOSTNAME"]
    context = ssl.create_default_context()
    try:
        with socket.create_connection(("127.0.0.1", 7009), timeout=3) as connection:
            with context.wrap_socket(connection, server_hostname=hostname) as tls:
                request = f"GET /health HTTP/1.1\r\nHost: {hostname}:7009\r\nConnection: close\r\n\r\n"
                tls.sendall(request.encode("ascii"))
                response = http.client.HTTPResponse(tls)
                response.begin()
                return response.status == 200
    except (OSError, http.client.HTTPException):
        return False


def serve() -> int:
    caddy_user = pwd.getpwnam("caddy")
    prepare_caddy_state(caddy_user)
    api_environment = {name: value for name, value in os.environ.items() if not name.startswith("AWS_")}
    caddy_environment = {name: value for name, value in os.environ.items() if name.startswith("AWS_")}
    caddy_environment.update(
        PROXY_HOSTNAME=os.environ["PROXY_HOSTNAME"],
        HOME="/data",
        XDG_CONFIG_HOME="/config",
        XDG_DATA_HOME="/data",
    )

    stopping = threading.Event()

    def stop(_signum: int, _frame: object) -> None:
        stopping.set()

    signal.signal(signal.SIGTERM, stop)
    signal.signal(signal.SIGINT, stop)

    processes = []
    try:
        api = subprocess.Popen(
            [
                sys.executable, "entrypoint.py", "uvicorn", "app:app",
                "--host", "127.0.0.1", "--port", "8787", "--proxy-headers",
                "--timeout-graceful-shutdown", "900",
            ],
            env=api_environment,
        )
        processes.append(("API", api, 900))
        caddy = subprocess.Popen(
            ["/usr/bin/caddy", "run", "--config", "/etc/caddy/Caddyfile", "--adapter", "caddyfile"],
            env=caddy_environment,
            user=caddy_user.pw_uid,
            group=caddy_user.pw_gid,
            extra_groups=[],
        )
        processes.append(("Caddy", caddy, 10))

        while not stopping.wait(0.25):
            for name, process, _ in processes:
                status = process.poll()
                if status is not None:
                    print(f"{name} exited with status {status}. Stopping the container.", file=sys.stderr)
                    return 1
        return 0
    finally:
        for _, process, _ in reversed(processes):
            if process.poll() is None:
                process.terminate()
        for _, process, timeout in processes:
            try:
                process.wait(timeout=timeout)
            except subprocess.TimeoutExpired:
                process.kill()
                process.wait()


if __name__ == "__main__":
    if sys.argv[1:] == ["health"]:
        raise SystemExit(0 if check_health() else 1)
    if sys.argv[1:] == ["serve"]:
        raise SystemExit(serve())
    raise SystemExit("Expected serve or health")
