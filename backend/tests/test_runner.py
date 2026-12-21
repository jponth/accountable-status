import socket
from datetime import datetime

from sqlalchemy import select, update

from status.db import incident, service_address
from status.runner import check_all


def _unused_local_port() -> int:
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        return sock.getsockname()[1]


def test_one_failed_check_through_check_all_opens_an_incident(engine):
    """The real path: a check is recorded, then the rule is applied. Nothing answers on the address."""
    address = f"http://127.0.0.1:{_unused_local_port()}/"
    with engine.begin() as conn:
        conn.execute(update(service_address).values(url=address))
    now = datetime(2026, 6, 1, 12, 0)
    check_all(engine, now)
    with engine.connect() as conn:
        rows = conn.execute(select(incident.c.opened_at, incident.c.closed_at)).all()
    assert [(r.opened_at, r.closed_at) for r in rows] == [(now, None)]
