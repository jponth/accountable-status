"""Incident rules: one failed check opens an incident, one good check closes it.
STATUS_OPEN_AFTER and STATUS_CLOSE_AFTER change those numbers."""

import os
from collections.abc import Iterable
from datetime import datetime

from sqlalchemy import Connection, Engine, insert, select, update

from status.db import check, incident


def _count_setting(name: str) -> int:
    """A whole number of at least 1 from the environment variable `name`, or 1 when it is not set."""
    raw = os.environ.get(name)
    if raw is None:
        return 1
    try:
        value = int(raw)
    except ValueError as exc:
        raise RuntimeError(f"{name} must be a whole number of at least 1, got {raw!r}") from exc
    if value < 1:
        raise RuntimeError(f"{name} must be a whole number of at least 1, got {raw!r}")
    return value


def open_after() -> int:
    """Failed checks in a row that open an incident: 1. STATUS_OPEN_AFTER changes it."""
    return _count_setting("STATUS_OPEN_AFTER")


def close_after() -> int:
    """Good checks in a row that close an incident: 1. STATUS_CLOSE_AFTER changes it."""
    return _count_setting("STATUS_CLOSE_AFTER")


def decide(is_open: bool, newest_first: list[tuple[datetime, bool]]) -> tuple[str, datetime] | None:
    """Return ("open", time) or ("close", time), or None when nothing changes.
    `newest_first` holds the latest checks as (time, up). The time returned is
    the first check of the run (assumption A3 in the requirements)."""
    if not is_open:
        needed = open_after()
        latest = newest_first[:needed]
        if len(latest) == needed and not any(up for _, up in latest):
            return ("open", latest[-1][0])
        return None
    needed = close_after()
    latest = newest_first[:needed]
    if len(latest) == needed and all(up for _, up in latest):
        return ("close", latest[-1][0])
    return None


def update_incidents(engine: Engine, service_id: int) -> None:
    """Apply the rules after a check has been recorded."""
    window_size = max(open_after(), close_after())
    with engine.begin() as conn:
        open_id = conn.execute(
            select(incident.c.id).where(incident.c.service_id == service_id, incident.c.closed_at.is_(None))
        ).scalar()
        rows = conn.execute(
            select(check.c.checked_at, check.c.up)
            .where(check.c.service_id == service_id)
            .order_by(check.c.checked_at.desc())
            .limit(window_size)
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
    window_size = max(open_after(), close_after())
    window: list[tuple[datetime, bool]] = []  # newest first, at most window_size long
    result: list[dict] = []
    current: dict | None = None
    for stamp, up in checks_oldest_first:
        window.insert(0, (stamp, up))
        del window[window_size:]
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
