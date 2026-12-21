from datetime import datetime, timedelta

import pytest
from sqlalchemy import insert, select

from status.db import check, incident
from status.incidents import close_after, derive_incidents, open_after, update_incidents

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


def test_one_failed_check_opens_an_incident_at_that_check(engine):
    stamps = _feed(engine, "ud")
    assert [(i.opened_at, i.closed_at) for i in _incidents(engine)] == [(stamps[1], None)]


def test_a_run_of_failures_opens_one_incident_at_the_first_failure(engine):
    stamps = _feed(engine, "uddd")
    assert [(i.opened_at, i.closed_at) for i in _incidents(engine)] == [(stamps[1], None)]


def test_one_good_check_closes_the_incident_at_that_check(engine):
    stamps = _feed(engine, "ddu")
    assert [(i.opened_at, i.closed_at) for i in _incidents(engine)] == [(stamps[0], stamps[2])]


def test_open_after_three_needs_three_failures(engine, monkeypatch):
    monkeypatch.setenv("STATUS_OPEN_AFTER", "3")
    stamps = _feed(engine, "udd")
    assert _incidents(engine) == []
    stamps += _feed(engine, "d", start=3)
    assert [(i.opened_at, i.closed_at) for i in _incidents(engine)] == [(stamps[1], None)]


def test_close_after_two_needs_two_good_checks(engine, monkeypatch):
    monkeypatch.setenv("STATUS_CLOSE_AFTER", "2")
    stamps = _feed(engine, "ddu")
    assert [i.closed_at for i in _incidents(engine)] == [None]
    stamps += _feed(engine, "u", start=3)
    assert [(i.opened_at, i.closed_at) for i in _incidents(engine)] == [(stamps[0], stamps[2])]


@pytest.mark.parametrize("name, read", [("STATUS_OPEN_AFTER", open_after), ("STATUS_CLOSE_AFTER", close_after)])
@pytest.mark.parametrize("bad", ["abc", "0", "-2", "1.5", ""])
def test_a_wrong_setting_raises_an_error_naming_the_variable(monkeypatch, name, read, bad):
    monkeypatch.setenv(name, bad)
    with pytest.raises(RuntimeError, match=name):
        read()


def test_settings_default_to_one_and_read_the_environment(monkeypatch):
    assert (open_after(), close_after()) == (1, 1)
    monkeypatch.setenv("STATUS_OPEN_AFTER", "4")
    monkeypatch.setenv("STATUS_CLOSE_AFTER", "5")
    assert (open_after(), close_after()) == (4, 5)


def test_derive_incidents_applies_the_same_rules_to_a_series():
    series = [(T0 + timedelta(minutes=n), mark == "u") for n, mark in enumerate("uuddduuudu")]
    result = derive_incidents(series)
    assert result == [
        {"opened_at": T0 + timedelta(minutes=2), "closed_at": T0 + timedelta(minutes=5)},
        {"opened_at": T0 + timedelta(minutes=8), "closed_at": T0 + timedelta(minutes=9)},
    ]
