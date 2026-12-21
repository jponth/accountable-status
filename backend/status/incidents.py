"""Incident rules: three failed checks in a row open one, two good checks in a row close it."""

from collections.abc import Iterable
from datetime import datetime

from sqlalchemy import Connection, Engine, insert, select, update

from status.db import check, incident

OPEN_AFTER = 3
CLOSE_AFTER = 2


def decide(is_open: bool, newest_first: list[tuple[datetime, bool]]) -> tuple[str, datetime] | None:
    """Return ("open", time) or ("close", time), or None when nothing changes.
    `newest_first` holds the latest checks as (time, up). The time returned is
    the first check of the run (assumption A3 in the requirements)."""
    if not is_open:
        latest = newest_first[:OPEN_AFTER]
        if len(latest) == OPEN_AFTER and not any(up for _, up in latest):
            return ("open", latest[-1][0])
        return None
    latest = newest_first[:CLOSE_AFTER]
    if len(latest) == CLOSE_AFTER and all(up for _, up in latest):
        return ("close", latest[-1][0])
    return None


def update_incidents(engine: Engine, service_id: int) -> None:
    """Apply the rules after a check has been recorded."""
    with engine.begin() as conn:
        open_id = conn.execute(
            select(incident.c.id).where(incident.c.service_id == service_id, incident.c.closed_at.is_(None))
        ).scalar()
        rows = conn.execute(
            select(check.c.checked_at, check.c.up)
            .where(check.c.service_id == service_id)
            .order_by(check.c.checked_at.desc())
            .limit(OPEN_AFTER)
        ).all()
        decision = decide(open_id is not None, [(r.checked_at, bool(r.up)) for r in rows])
        if decision is None:
            return
        action, when = decision
        if action == "open":
            conn.execute(insert(incident).values(service_id=service_id, opened_at=when))
        else:
            conn.execute(update(incident).where(incident.c.id == open_id).values(closed_at=when))


def derive_incidents(checks_oldest_first: Iterable[tuple[datetime, bool]]) -> list[dict]:
    """Run the same rules over a whole series of checks. Used for the sample history."""
    window: list[tuple[datetime, bool]] = []  # newest first, at most OPEN_AFTER long
    result: list[dict] = []
    current: dict | None = None
    for stamp, up in checks_oldest_first:
        window.insert(0, (stamp, up))
        del window[OPEN_AFTER:]
        decision = decide(current is not None, window)
        if decision is None:
            continue
        action, when = decision
        if action == "open":
            current = {"opened_at": when, "closed_at": None}
            result.append(current)
        elif current is not None:
            current["closed_at"] = when
            current = None
    return result


def insert_incidents(conn: Connection, service_id: int, items: list[dict]) -> None:
    if items:
        conn.execute(insert(incident), [{"service_id": service_id, **item} for item in items])
