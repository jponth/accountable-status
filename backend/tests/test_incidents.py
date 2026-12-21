from datetime import datetime, timedelta

from sqlalchemy import insert, select

from status.db import check, incident
from status.incidents import derive_incidents, update_incidents

T0 = datetime(2026, 6, 1, 12, 0)


def _feed(engine, pattern: str, start: int = 0) -> list[datetime]:
    """Record one check a minute from a pattern such as 'uddd' (u = up, d = down), applying the rules after each."""
    stamps = []
    for n, mark in enumerate(pattern, start=start):
        stamp = T0 + timedelta(minutes=n)
        stamps.append(stamp)
        with engine.begin() as conn:
            conn.execute(
                insert(check).values(
                    service_id=1, checked_at=stamp, up=mark == "u", response_ms=100 if mark == "u" else None
                )
            )
        update_incidents(engine, 1)
    return stamps


def _incidents(engine):
    with engine.connect() as conn:
        return conn.execute(select(incident.c.opened_at, incident.c.closed_at).order_by(incident.c.id)).all()


def test_two_failures_open_nothing(engine):
    _feed(engine, "uudd")
    assert _incidents(engine) == []


def test_three_failures_open_one_at_the_first_failure(engine):
    stamps = _feed(engine, "uddd")
    assert [(i.opened_at, i.closed_at) for i in _incidents(engine)] == [(stamps[1], None)]


def test_one_good_check_keeps_it_open(engine):
    _feed(engine, "dddu")
    assert [i.closed_at for i in _incidents(engine)] == [None]


def test_two_good_checks_close_it_at_the_first_good_check(engine):
    stamps = _feed(engine, "dddu")
    stamps += _feed(engine, "u", start=4)
    rows = _incidents(engine)
    assert [(r.opened_at, r.closed_at) for r in rows] == [(stamps[0], stamps[3])]


def test_derive_incidents_applies_the_same_rules_to_a_series():
    series = [(T0 + timedelta(minutes=n), mark == "u") for n, mark in enumerate("uuddduuudu")]
    result = derive_incidents(series)
    assert result == [{"opened_at": T0 + timedelta(minutes=2), "closed_at": T0 + timedelta(minutes=5)}]
