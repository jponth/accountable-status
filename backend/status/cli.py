"""Command line: `uv run python -m status.cli seed` resets the database to the sample data, after asking."""

import sys
from collections.abc import Callable

from sqlalchemy import Engine

from status.db import ensure_services, init_db, make_engine, utcnow
from status.sample import seed_database

PROMPT = "Reset the database to the sample data? Type yes to continue. "


def confirm_and_seed(engine: Engine, ask: Callable[[str], str] = input) -> bool:
    """Ask first. Only the answer `yes` resets the database. Returns whether it did."""
    try:
        answer = ask(PROMPT)
    except EOFError:
        answer = ""
    if answer.strip() != "yes":
        print("Nothing changed. The database is as it was.")
        return False
    seed_database(engine, utcnow())
    print("The database now holds 90 days of sample data.")
    return True


def main(argv: list[str]) -> int:
    if argv != ["seed"]:
        print("Usage: python -m status.cli seed", file=sys.stderr)
        return 2
    try:
        engine = make_engine()
        init_db(engine)
        ensure_services(engine)
        confirm_and_seed(engine)
    except RuntimeError as exc:
        print(f"Could not reset the database: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
