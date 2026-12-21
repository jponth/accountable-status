"""Background loop: check every service once a minute."""

import asyncio
import logging
import os
from datetime import datetime

from sqlalchemy import Engine, select

from status.checker import run_check
from status.db import service, utcnow
from status.incidents import update_incidents

log = logging.getLogger("status.runner")

DEFAULT_INTERVAL_SECONDS = 60.0


def interval_seconds() -> float:
    """Seconds between checks: 60. STATUS_CHECK_INTERVAL changes it (the end-to-end tests use this)."""
    raw = os.environ.get("STATUS_CHECK_INTERVAL")
    if raw is None:
        return DEFAULT_INTERVAL_SECONDS
    try:
        value = float(raw)
    except ValueError as exc:
        raise RuntimeError(f"STATUS_CHECK_INTERVAL must be a number of seconds, got {raw!r}") from exc
    if value <= 0:
        raise RuntimeError("STATUS_CHECK_INTERVAL must be above zero")
    return value


def check_all(engine: Engine, now: datetime) -> None:
    """Check every service once and apply the incident rules. One service failing never stops the others."""
    with engine.connect() as conn:
        service_ids = [row.id for row in conn.execute(select(service.c.id))]
    for service_id in service_ids:
        try:
            run_check(engine, service_id, now)
            update_incidents(engine, service_id)
        except Exception:
            log.exception("Check of service %s failed to run", service_id)


async def run_forever(engine: Engine, interval: float) -> None:
    while True:
        await asyncio.to_thread(check_all, engine, utcnow())
        await asyncio.sleep(interval)
