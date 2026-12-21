# Code Quality Assessment

## Tests (what they do and do not cover)
Not executed in this scan; read only.
- `backend/tests/test_incidents.py`: feeds checks one a minute through direct inserts, calling `update_incidents` after each: two failures open nothing; three open one at the first failure; one good check keeps open; two good checks close at the first good check; `derive_incidents` over a series.
- `backend/tests/test_checker.py`: any HTTP status is up; one unreachable address makes the check down; timeout down; response time is the slower address; `run_check` records a row. Uses stub HTTP servers on 127.0.0.1.
- `backend/tests/test_api.py`: response shape from seeded data; endpoint fills an empty database (created with `run_checks=False`).
- `backend/tests/test_db.py`, `test_sample.py`, `test_stats.py`: tables and round trip, seeding and prompt, color bands, hourly gaps.
- `frontend/src/App.test.tsx`: bar colors, incident list rendering, error message.
- `e2e/status.spec.ts`: with a 1 s interval and stub Accountable, "down" (stub stops listening) opens one incident and "up" closes it; database in `test-results/e2e-db`.
- Not covered by pytest: `check_all`, `run_forever`, `interval_seconds`, the FastAPI lifespan loop (always off in tests), `update_incidents` when `run_check` records a down result through a real failing address, behavior with several services, the `except Exception` path in `check_all`, and the no-addresses branch of `run_check`.

## Linting, CI, docs
- No linter/formatter/type-check config files for Python or TypeScript beyond `tsc --noEmit` in the frontend build script; no coverage config; no CI pipeline files.
- Root README is two lines; backend modules have docstrings; `docs/TECH_STACK.md` gives conventions.

## Technical Debt Signals
- Broad `except Exception` in `backend/status/runner.py:41` (logged, not surfaced beyond logs).
- Seeding and the loop share one SQLite file with no migration tooling (`metadata.create_all` only).
- Service addresses are written once at first start (`ensure_services` returns early if the service exists).
