"""The JSON API the page reads."""

import asyncio
import logging
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from datetime import datetime

from fastapi import FastAPI, HTTPException
from sqlalchemy import Engine, select
from sqlalchemy.exc import SQLAlchemyError

from status.db import check, ensure_services, has_checks, incident, init_db, make_engine, service, utcnow
from status.incidents import close_after, open_after
from status.runner import interval_seconds, run_forever
from status.sample import seed_database
from status.stats import daily_bars, hourly_response_times

log = logging.getLogger("status.api")


def _iso(value: datetime | None) -> str | None:
    return value.strftime("%Y-%m-%dT%H:%M:%SZ") if value is not None else None


def build_status(engine: Engine, now: datetime) -> dict:
    """Everything the page shows, in one response."""
    with engine.connect() as conn:
        services = conn.execute(select(service).order_by(service.c.id)).all()
        incidents = conn.execute(
            select(incident, service.c.name.label("service_name"))
            .join(service, service.c.id == incident.c.service_id)
            .order_by(incident.c.opened_at.desc(), incident.c.id.desc())
        ).all()
        latest = {
            s.id: conn.execute(
                select(check.c.checked_at, check.c.up)
                .where(check.c.service_id == s.id)
                .order_by(check.c.checked_at.desc())
                .limit(1)
            ).first()
            for s in services
        }
    return {
        "generated_at": _iso(now),
        "services": [
            {
                "id": s.id,
                "slug": s.slug,
                "name": s.name,
                "state": "unknown" if latest[s.id] is None else ("up" if latest[s.id].up else "down"),
                "last_checked_at": _iso(latest[s.id].checked_at) if latest[s.id] else None,
                "days": daily_bars(engine, s.id, now),
                "hours": hourly_response_times(engine, s.id, now),
            }
            for s in services
        ],
        "incidents": [
            {
                "id": i.id,
                "service_id": i.service_id,
                "service_name": i.service_name,
                "opened_at": _iso(i.opened_at),
                "closed_at": _iso(i.closed_at),
            }
            for i in incidents
        ],
    }


def create_app(engine: Engine | None = None, run_checks: bool = True) -> FastAPI:
    """Build the app. Tests pass their own engine and turn the check loop off."""

    @asynccontextmanager
    async def lifespan(app: FastAPI) -> AsyncIterator[None]:
        open_after()  # a wrong STATUS_OPEN_AFTER or STATUS_CLOSE_AFTER stops the app here
        close_after()
        db = engine or make_engine()
        init_db(db)
        ensure_services(db)
        if not has_checks(db):
            log.info("Empty database: filling it with 90 days of sample history")
            seed_database(db, utcnow())
        app.state.engine = db
        task = asyncio.create_task(run_forever(db, interval_seconds())) if run_checks else None
        try:
            yield
        finally:
            if task is not None:
                task.cancel()

    app = FastAPI(title="Accountable Status", lifespan=lifespan)

    @app.get("/api/status")
    def get_status() -> dict:
        try:
            return build_status(app.state.engine, utcnow())
        except SQLAlchemyError as exc:
            log.exception("Reading the status data failed")
            raise HTTPException(status_code=503, detail="The status data could not be read") from exc

    return app
