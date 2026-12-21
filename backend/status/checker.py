"""One check of a service. It only reads from the service (GET requests)."""

import logging
import time
from dataclasses import dataclass
from datetime import datetime

import httpx
from sqlalchemy import Engine, insert, select

from status.db import check, service_address

log = logging.getLogger("status.checker")

TIMEOUT_SECONDS = 10.0


@dataclass(frozen=True)
class CheckResult:
    up: bool
    response_ms: int | None  # None for a down check


def check_addresses(urls: list[str], timeout: float = TIMEOUT_SECONDS) -> CheckResult:
    """Call every address. Any HTTP answer, including 401 or 500, counts as up for that address.
    No answer or a timeout makes the whole check down. The response time is the slower address."""
    slowest = 0
    with httpx.Client(timeout=timeout, follow_redirects=False) as client:
        for url in urls:
            started = time.perf_counter()
            try:
                client.get(url)
            except httpx.HTTPError as exc:
                log.info("No answer from %s: %s", url, exc.__class__.__name__)
                return CheckResult(up=False, response_ms=None)
            slowest = max(slowest, round((time.perf_counter() - started) * 1000))
    return CheckResult(up=True, response_ms=slowest)


def addresses_for(engine: Engine, service_id: int) -> list[str]:
    with engine.connect() as conn:
        rows = conn.execute(
            select(service_address.c.url).where(service_address.c.service_id == service_id).order_by(service_address.c.id)
        )
        return [row.url for row in rows]


def record_check(engine: Engine, service_id: int, result: CheckResult, checked_at: datetime) -> None:
    with engine.begin() as conn:
        conn.execute(
            insert(check).values(
                service_id=service_id, checked_at=checked_at, up=result.up, response_ms=result.response_ms
            )
        )


def run_check(engine: Engine, service_id: int, now: datetime, timeout: float = TIMEOUT_SECONDS) -> CheckResult:
    """Check one service and record the result at `now`."""
    urls = addresses_for(engine, service_id)
    if not urls:
        result = CheckResult(up=False, response_ms=None)
        log.error("Service %s has no addresses to check", service_id)
    else:
        result = check_addresses(urls, timeout)
    record_check(engine, service_id, result, now)
    return result
