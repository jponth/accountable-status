"""Database tables and set-up. SQLAlchemy Core with a SQLite file."""

import logging
import os
from datetime import UTC, datetime
from pathlib import Path

from sqlalchemy import (
    Boolean,
    Column,
    DateTime,
    Engine,
    ForeignKey,
    Index,
    Integer,
    MetaData,
    String,
    Table,
    create_engine,
    event,
    func,
    insert,
    select,
)
from sqlalchemy.exc import SQLAlchemyError

log = logging.getLogger("status.db")

DEFAULT_DB_PATH = Path("data") / "status.db"

ACCOUNTABLE_PAGE_URL = "http://localhost:5173"
ACCOUNTABLE_API_URL = "http://localhost:8765/api/meta"

metadata = MetaData()

service = Table(
    "service",
    metadata,
    Column("id", Integer, primary_key=True),
    Column("slug", String, nullable=False, unique=True),
    Column("name", String, nullable=False),
)

service_address = Table(
    "service_address",
    metadata,
    Column("id", Integer, primary_key=True),
    Column("service_id", Integer, ForeignKey("service.id"), nullable=False),
    Column("label", String, nullable=False),  # "page" or "api"
    Column("url", String, nullable=False),
)

check = Table(
    "check",
    metadata,
    Column("id", Integer, primary_key=True),
    Column("service_id", Integer, ForeignKey("service.id"), nullable=False),
    Column("checked_at", DateTime, nullable=False),  # UTC, no zone stored
    Column("up", Boolean, nullable=False),
    Column("response_ms", Integer, nullable=True),  # empty for a down check
    Index("ix_check_service_time", "service_id", "checked_at"),
)

incident = Table(
    "incident",
    metadata,
    Column("id", Integer, primary_key=True),
    Column("service_id", Integer, ForeignKey("service.id"), nullable=False),
    Column("opened_at", DateTime, nullable=False),
    Column("closed_at", DateTime, nullable=True),  # empty while open
)


def utcnow() -> datetime:
    """The current time in UTC, without a zone, the way the database stores it."""
    return datetime.now(UTC).replace(tzinfo=None)


def db_path() -> Path:
    return Path(os.environ.get("STATUS_DB", str(DEFAULT_DB_PATH)))


def make_engine(path: str | Path | None = None) -> Engine:
    """Open the SQLite file, creating its folder when it is missing."""
    target = Path(path) if path is not None else db_path()
    try:
        target.parent.mkdir(parents=True, exist_ok=True)
    except OSError as exc:
        raise RuntimeError(f"Cannot create the folder for the database at {target}: {exc}") from exc
    engine = create_engine(f"sqlite:///{target}")

    @event.listens_for(engine, "connect")
    def _pragmas(dbapi_connection, _record):  # noqa: ANN001
        cursor = dbapi_connection.cursor()
        cursor.execute("PRAGMA journal_mode=WAL")
        cursor.execute("PRAGMA busy_timeout=5000")
        cursor.close()

    return engine


def init_db(engine: Engine) -> None:
    """Create the tables on first start. Existing tables are left alone."""
    try:
        metadata.create_all(engine)
    except SQLAlchemyError as exc:
        raise RuntimeError(f"Cannot set up the database: {exc}") from exc


def ensure_services(engine: Engine) -> None:
    """Make sure Accountable is in the services list. Addresses can be set with
    STATUS_ACCOUNTABLE_PAGE_URL and STATUS_ACCOUNTABLE_API_URL (the tests use this)."""
    page_url = os.environ.get("STATUS_ACCOUNTABLE_PAGE_URL", ACCOUNTABLE_PAGE_URL)
    api_url = os.environ.get("STATUS_ACCOUNTABLE_API_URL", ACCOUNTABLE_API_URL)
    with engine.begin() as conn:
        existing = conn.execute(select(service.c.id).where(service.c.slug == "accountable")).scalar()
        if existing is not None:
            return
        service_id = conn.execute(insert(service).values(slug="accountable", name="Accountable")).inserted_primary_key[0]
        conn.execute(
            insert(service_address),
            [
                {"service_id": service_id, "label": "page", "url": page_url},
                {"service_id": service_id, "label": "api", "url": api_url},
            ],
        )


def has_checks(engine: Engine) -> bool:
    with engine.connect() as conn:
        return (conn.execute(select(func.count()).select_from(check)).scalar() or 0) > 0
