"""Start both builds as real servers for the duration of the tests."""

import os
import socket
import subprocess
import sys
import time
from pathlib import Path

import pytest
import requests


def _free_port():
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def _start(build, instance, port):
    env = {**os.environ, "GLASSHOUSE_IN_CONTAINER": "1"}
    proc = subprocess.Popen(  # noqa: S603 (fixed argv, our own module)
        [sys.executable, "-m", "glasshouse", "serve", build,
         "--host", "127.0.0.1", "--port", str(port), "--instance", str(instance)],
        cwd=Path(__file__).resolve().parent.parent, env=env,
        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    base = f"http://127.0.0.1:{port}/"
    for _ in range(100):
        try:
            requests.get(base, timeout=1)
            return proc, base
        except requests.RequestException:
            time.sleep(0.1)
    proc.terminate()
    raise RuntimeError(f"{build} server did not start")


@pytest.fixture(scope="session")
def servers(tmp_path_factory):
    instance = tmp_path_factory.mktemp("instance")
    started = {}
    for build in ("breakable", "fixed"):
        proc, base = _start(build, instance, _free_port())
        started[build] = {"proc": proc, "base": base, "db": str(instance / f"{build}.db")}
    yield started
    for s in started.values():
        s["proc"].terminate()
        s["proc"].wait(timeout=5)
