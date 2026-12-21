import pytest
from fastapi.testclient import TestClient

from conftest import FIXED_NOW
from status.api import build_status, create_app


def test_status_response_has_services_bars_chart_and_incidents_newest_first(seeded_engine):
    body = build_status(seeded_engine, FIXED_NOW)
    assert [s["name"] for s in body["services"]] == ["Accountable"]
    accountable = body["services"][0]
    assert accountable["state"] == "up"
    assert len(accountable["days"]) == 90 and len(accountable["hours"]) == 168
    assert set(accountable["days"][0]) == {"date", "checks", "uptime", "color"}
    opened = [i["opened_at"] for i in body["incidents"]]
    assert len(opened) >= 3 and opened == sorted(opened, reverse=True)
    assert all(i["service_name"] == "Accountable" and i["closed_at"] for i in body["incidents"])


def test_a_wrong_incident_setting_stops_startup_and_names_the_variable(engine, monkeypatch):
    monkeypatch.setenv("STATUS_OPEN_AFTER", "abc")
    with pytest.raises(RuntimeError, match="STATUS_OPEN_AFTER"):
        with TestClient(create_app(engine, run_checks=False)):
            pass


def test_endpoint_serves_the_same_shape_and_fills_an_empty_database(engine):
    with TestClient(create_app(engine, run_checks=False)) as client:
        response = client.get("/api/status")
    assert response.status_code == 200
    assert len(response.json()["services"][0]["days"]) == 90
    assert response.json()["services"][0]["state"] == "up"
