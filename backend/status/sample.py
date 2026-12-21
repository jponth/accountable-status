"""90 days of sample history for Accountable: one check a minute, with a fixed random seed."""

import math
import random
from datetime import datetime, timedelta

from sqlalchemy import Engine, delete, insert, select

from status.db import check, incident, service
from status.incidents import derive_incidents, insert_incidents

DAYS = 90
SEED = 20260101
CHUNK = 5000

# Day numbers count from the oldest day (0) to today (89). Today stays green.
RED_DAYS = {14, 38, 61, 84}
AMBER_DAYS = {5, 9, 22, 27, 45, 52, 66, 73, 79, 87}
SINGLE_MISS_DAYS = {2, 18, 33, 49, 70}  # one failed check: still green, shown as a one-minute incident


def _down_minutes(day_index: int, rng: random.Random) -> set[int]:
    """Minutes of the day (0 to 1439) that failed on this day."""
    if day_index in RED_DAYS:
        length = rng.randint(30, 95)
        start = rng.randint(60, 1440 - length - 60)
        return set(range(start, start + length))
    if day_index in AMBER_DAYS:
        # 5 to 9 failed minutes in 2 or 3 short runs, each in a slot of its own, so each run is one short incident.
        total = rng.randint(5, 9)
        runs = rng.randint(2, 3)
        slot = 1440 // runs
        minutes: set[int] = set()
        for n in range(runs):
            length = total // runs + (1 if n < total % runs else 0)
            start = n * slot + rng.randint(0, slot - length - 2)
            minutes.update(range(start, start + length))
        return minutes
    if day_index in SINGLE_MISS_DAYS:
        return {rng.randint(0, 1439)}
    return set()


def _response_ms(moment: datetime, rng: random.Random) -> int:
    """Slower in office hours, quicker at night, with some noise."""
    hour = moment.hour + moment.minute / 60
    busy = max(0.0, math.sin((hour - 6) / 24 * 2 * math.pi))
    return max(35, round(90 + 130 * busy + rng.gauss(0, 14)))


def generate_checks(now: datetime) -> list[dict]:
    """Checks from midnight 89 days ago up to the minute before `now`, oldest first."""
    rng = random.Random(SEED)
    now_minute = now.replace(second=0, microsecond=0)
    first_day = datetime.combine(now.date() - timedelta(days=DAYS - 1), datetime.min.time())
    rows: list[dict] = []
    for day_index in range(DAYS):
        day_start = first_day + timedelta(days=day_index)
        down = _down_minutes(day_index, rng)
        for minute in range(1440):
            moment = day_start + timedelta(minutes=minute)
            if moment >= now_minute:
                break
            is_down = minute in down
            rows.append(
                {
                    "checked_at": moment,
                    "up": not is_down,
                    "response_ms": None if is_down else _response_ms(moment, rng),
                }
            )
    return rows


def seed_database(engine: Engine, now: datetime) -> None:
    """Replace every check and incident with the sample history. Services are kept."""
    with engine.begin() as conn:
        service_id = conn.execute(select(service.c.id).where(service.c.slug == "accountable")).scalar()
        if service_id is None:
            raise RuntimeError("Accountable is missing from the services list, so there is nothing to seed")
        rows = generate_checks(now)
        conn.execute(delete(incident))
        conn.execute(delete(check))
        for start in range(0, len(rows), CHUNK):
            conn.execute(insert(check), [{"service_id": service_id, **r} for r in rows[start : start + CHUNK]])
        insert_incidents(conn, service_id, derive_incidents((r["checked_at"], r["up"]) for r in rows))
