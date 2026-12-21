from datetime import datetime, timedelta

from sqlalchemy import insert

from status.db import check
from status.stats import daily_bars, day_color, hourly_response_times

NOW = datetime(2026, 6, 15, 14, 30)


def test_day_colors_at_each_boundary():
    assert day_color(1000, 1000) == "green"
    assert day_color(999, 1000) == "green"  # 99.9% exactly
    assert day_color(998, 1000) == "amber"
    assert day_color(990, 1000) == "amber"  # 99% exactly
    assert day_color(989, 1000) == "red"
    assert day_color(0, 0) == "grey"


def test_daily_bars_cover_90_days_oldest_first_with_grey_for_empty_days(engine):
    with engine.begin() as conn:
        conn.execute(
            insert(check),
            [
                {"service_id": 1, "checked_at": NOW - timedelta(minutes=m), "up": m != 3, "response_ms": 100 if m != 3 else None}
                for m in range(1, 11)
            ],
        )
    bars = daily_bars(engine, 1, NOW)
    assert len(bars) == 90
    assert bars[-1]["date"] == "2026-06-15" and bars[0]["date"] == "2026-03-18"
    assert bars[-1]["color"] == "red"  # 9 of 10 up
    assert bars[0]["color"] == "grey" and bars[0]["uptime"] is None


def test_hourly_averages_use_up_checks_only_and_leave_a_gap_for_a_silent_hour(engine):
    hour_a = NOW.replace(minute=0) - timedelta(hours=2)
    rows = [
        {"service_id": 1, "checked_at": hour_a + timedelta(minutes=1), "up": True, "response_ms": 100},
        {"service_id": 1, "checked_at": hour_a + timedelta(minutes=2), "up": True, "response_ms": 200},
        {"service_id": 1, "checked_at": hour_a + timedelta(minutes=3), "up": False, "response_ms": None},
        # The next hour has only a down check, so it must be a gap.
        {"service_id": 1, "checked_at": hour_a + timedelta(hours=1, minutes=1), "up": False, "response_ms": None},
    ]
    with engine.begin() as conn:
        conn.execute(insert(check), rows)
    points = hourly_response_times(engine, 1, NOW)
    assert len(points) == 168
    by_hour = {p["hour"]: p["response_ms"] for p in points}
    assert by_hour[hour_a.strftime("%Y-%m-%dT%H:00:00Z")] == 150
    assert by_hour[(hour_a + timedelta(hours=1)).strftime("%Y-%m-%dT%H:00:00Z")] is None
