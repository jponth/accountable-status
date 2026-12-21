from datetime import datetime

from sqlalchemy import inspect, insert, select

from status.db import check, service, service_address


def test_tables_are_created_and_a_check_round_trips(engine):
    assert {"service", "service_address", "check", "incident"} <= set(inspect(engine).get_table_names())
    with engine.begin() as conn:
        service_id = conn.execute(select(service.c.id).where(service.c.slug == "accountable")).scalar()
        conn.execute(insert(check).values(service_id=service_id, checked_at=datetime(2026, 1, 2, 3, 4), up=True, response_ms=120))
        row = conn.execute(select(check)).one()
        addresses = conn.execute(select(service_address.c.label)).scalars().all()
    assert (row.service_id, row.checked_at, row.up, row.response_ms) == (service_id, datetime(2026, 1, 2, 3, 4), True, 120)
    assert addresses == ["page", "api"]
