import socket
from datetime import datetime

from sqlalchemy import select

from status.checker import check_addresses, run_check
from status.db import check, service_address


def _closed_port_url() -> str:
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return f"http://127.0.0.1:{s.getsockname()[1]}/"


def test_any_answer_counts_as_up_including_401_and_500(stub_factory):
    for status in (200, 401, 500):
        result = check_addresses([stub_factory(status).url, stub_factory(status).url])
        assert result.up is True
        assert result.response_ms is not None


def test_no_answer_from_one_address_makes_the_check_down(stub_factory):
    result = check_addresses([stub_factory(200).url, _closed_port_url()])
    assert result.up is False
    assert result.response_ms is None


def test_a_timeout_makes_the_check_down(stub_factory):
    result = check_addresses([stub_factory(200, delay=1.0).url], timeout=0.2)
    assert result.up is False


def test_response_time_is_the_slower_address(stub_factory):
    result = check_addresses([stub_factory(200).url, stub_factory(200, delay=0.3).url])
    assert result.up is True
    assert result.response_ms >= 300


def test_run_check_records_the_result_for_the_service(engine, stub_factory):
    page, api = stub_factory(200), stub_factory(401)
    with engine.begin() as conn:
        conn.execute(service_address.update().where(service_address.c.label == "page").values(url=page.url))
        conn.execute(service_address.update().where(service_address.c.label == "api").values(url=api.url))
    when = datetime(2026, 6, 1, 12, 0)
    run_check(engine, 1, when)
    with engine.connect() as conn:
        row = conn.execute(select(check)).one()
    assert row.checked_at == when and row.up is True and row.response_ms is not None
