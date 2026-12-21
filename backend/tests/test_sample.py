from sqlalchemy import func, select

from conftest import FIXED_NOW
from status.cli import PROMPT, confirm_and_seed
from status.db import check, incident
from status.stats import daily_bars


def test_seeding_fills_90_days_with_every_color_and_closed_incidents(seeded_engine):
    bars = daily_bars(seeded_engine, 1, FIXED_NOW)
    colors = {b["color"] for b in bars}
    assert len(bars) == 90
    assert {"green", "amber", "red"} <= colors
    assert bars[0]["checks"] == 1440  # a full oldest day: one check a minute
    with seeded_engine.connect() as conn:
        closed = conn.execute(select(func.count()).select_from(incident).where(incident.c.closed_at.is_not(None))).scalar()
        open_ = conn.execute(select(func.count()).select_from(incident).where(incident.c.closed_at.is_(None))).scalar()
    assert closed >= 3 and open_ == 0


def test_the_prompt_refuses_anything_but_yes(engine):
    for answer in ("y", "Yes please", "no", ""):
        assert confirm_and_seed(engine, ask=lambda _p, a=answer: a) is False
    with engine.connect() as conn:
        assert conn.execute(select(func.count()).select_from(check)).scalar() == 0


def test_yes_resets_to_the_sample_data(engine):
    asked = []
    assert confirm_and_seed(engine, ask=lambda p: (asked.append(p), "yes")[1]) is True
    assert asked == [PROMPT]
    with engine.connect() as conn:
        assert conn.execute(select(func.count()).select_from(check)).scalar() > 100_000
