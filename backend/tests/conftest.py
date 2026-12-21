"""Shared test set-up: a database of its own per test and a stub Accountable. No test calls the real one."""

import threading
import time
from datetime import datetime
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import pytest

from status.db import ensure_services, init_db, make_engine
from status.sample import seed_database

FIXED_NOW = datetime(2026, 6, 15, 14, 30, 0)


class StubServer:
    """A tiny HTTP server that answers every GET with the given status after an optional delay."""

    def __init__(self, status: int = 200, delay: float = 0.0):
        stub = self

        class Handler(BaseHTTPRequestHandler):
            def do_GET(self):  # noqa: N802
                time.sleep(stub.delay)
                self.send_response(stub.status)
                self.send_header("Content-Length", "0")
                self.end_headers()

            def log_message(self, *args):
                pass

        self.status = status
        self.delay = delay
        self._server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        self.url = f"http://127.0.0.1:{self._server.server_address[1]}/"
        self._thread = threading.Thread(target=self._server.serve_forever, daemon=True)
        self._thread.start()

    def stop(self) -> None:
        self._server.shutdown()
        self._server.server_close()


@pytest.fixture(autouse=True)
def clean_incident_settings(monkeypatch):
    """Remove the incident settings first, so the person's own shell cannot change a result."""
    monkeypatch.delenv("STATUS_OPEN_AFTER", raising=False)
    monkeypatch.delenv("STATUS_CLOSE_AFTER", raising=False)


@pytest.fixture
def stub_factory():
    servers: list[StubServer] = []

    def make(status: int = 200, delay: float = 0.0) -> StubServer:
        server = StubServer(status, delay)
        servers.append(server)
        return server

    yield make
    for server in servers:
        server.stop()


@pytest.fixture
def engine(tmp_path):
    """A fresh database with the tables and the Accountable service, in a temporary folder."""
    db = make_engine(tmp_path / "test.db")
    init_db(db)
    ensure_services(db)
    yield db
    db.dispose()


@pytest.fixture(scope="session")
def seeded_engine(tmp_path_factory):
    """A database holding the sample history, built once for the tests that read it."""
    db = make_engine(tmp_path_factory.mktemp("seeded") / "seeded.db")
    init_db(db)
    ensure_services(db)
    # Built once for the whole session, so the function-level clean-up fixture does not cover it.
    with pytest.MonkeyPatch.context() as patch:
        patch.delenv("STATUS_OPEN_AFTER", raising=False)
        patch.delenv("STATUS_CLOSE_AFTER", raising=False)
        seed_database(db, FIXED_NOW)
    yield db
    db.dispose()
