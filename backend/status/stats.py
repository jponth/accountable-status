"""Numbers for the page: 90 daily bars and a 7-day hourly response-time series. All times are UTC."""

from datetime import datetime, timedelta

from sqlalchemy import Engine, case, func, select

from status.db import check

DAYS = 90
CHART_HOURS = 7 * 24


def day_color(up_checks: int, total_checks: int) -> str:
    """green at 99.9% or more, amber from 99% up to 99.9%, red below 99%, grey with no checks."""
    if total_checks == 0:
        return "grey"
    if up_checks * 1000 >= total_checks * 999:
        return "green"
    if up_checks * 100 >= total_checks * 99:
        return "amber"
    return "red"


def daily_bars(engine: Engine, service_id: int, now: datetime) -> list[dict]:
    """One entry for each of the last 90 days, oldest first, today last (a partial day so far)."""
    today = now.date()
    first = today - timedelta(days=DAYS - 1)
    start = datetime.combine(first, datetime.min.time())
    day = func.strftime("%Y-%m-%d", check.c.checked_at)
    with engine.connect() as conn:
        rows = conn.execute(
            select(day.label("day"), func.count().label("total"), func.sum(case((check.c.up.is_(True), 1), else_=0)).label("ups"))
            .where(check.c.service_id == service_id, check.c.checked_at >= start)
            .group_by(day)
        ).all()
    found = {r.day: (int(r.ups or 0), int(r.total)) for r in rows}
    bars = []
    for offset in range(DAYS):
        current = (first + timedelta(days=offset)).isoformat()
        ups, total = found.get(current, (0, 0))
        bars.append(
            {
                "date": current,
                "checks": total,
                "uptime": round(ups / total * 100, 3) if total else None,
                "color": day_color(ups, total),
            }
        )
    return bars


def hourly_response_times(engine: Engine, service_id: int, now: datetime) -> list[dict]:
    """One point for each of the last 7 days of hours. The value is the average response time of
    that hour's up checks, and None (a gap in the line) when the hour has no up checks."""
    current_hour = now.replace(minute=0, second=0, microsecond=0)
    first = current_hour - timedelta(hours=CHART_HOURS - 1)
    hour = func.strftime("%Y-%m-%d %H", check.c.checked_at)
    with engine.connect() as conn:
        rows = conn.execute(
            select(hour.label("hour"), func.avg(check.c.response_ms).label("avg_ms"))
            .where(
                check.c.service_id == service_id,
                check.c.checked_at >= first,
                check.c.up.is_(True),
                check.c.response_ms.is_not(None),
            )
            .group_by(hour)
        ).all()
    found = {r.hour: r.avg_ms for r in rows}
    points = []
    for offset in range(CHART_HOURS):
        stamp = first + timedelta(hours=offset)
        value = found.get(stamp.strftime("%Y-%m-%d %H"))
        points.append({"hour": stamp.strftime("%Y-%m-%dT%H:00:00Z"), "response_ms": round(value) if value is not None else None})
    return points
