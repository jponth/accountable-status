# Code Structure

## Layout
```
backend/status/   Python package (module-root `backend`, module-name `status`)
backend/tests/    pytest suite
frontend/         React + Vite page (npm workspace); src/ holds the code
scripts/          Node scripts behind npm run dev / test / seed; e2e server launcher
e2e/              Playwright spec
docs/             TECH_STACK.md
course/           course instructions (not code)
package.json, pyproject.toml, playwright.config.ts   root configs
```

## File Classification
| File | Role |
|---|---|
| `backend/status/db.py` | tables, engine, init, service seeding, `utcnow` |
| `backend/status/checker.py` | HTTP check, record check |
| `backend/status/runner.py` | interval, `check_all`, `run_forever` loop |
| `backend/status/incidents.py` | open/close rules, derive, insert |
| `backend/status/api.py` | FastAPI app, lifespan, `/api/status` |
| `backend/status/main.py` | uvicorn entry (`app = create_app()`) |
| `backend/status/cli.py` | `python -m status.cli seed` |
| `backend/status/sample.py` | 90-day sample history |
| `backend/status/stats.py` | daily bars, hourly series |
| `backend/tests/*.py` | tests (see `code-quality-assessment.md`) |
| `frontend/src/{App,components}.tsx, api.ts, format.ts, types.ts, main.tsx` | UI, fetch, formatting, types |
| `scripts/{dev,seed,test,lib,test-servers}.mjs` | npm command implementations |

## Patterns
- SQLAlchemy Core tables as module-level objects; functions take an `Engine` argument (no classes, no ORM).
- Functions take `now` / engine as parameters for testability; `create_app(engine, run_checks)` lets tests inject both.
- Environment variables used: `STATUS_DB`, `STATUS_CHECK_INTERVAL`, `STATUS_ACCOUNTABLE_PAGE_URL`, `STATUS_ACCOUNTABLE_API_URL`, `STATUS_WEB_PORT`, `STATUS_API_PORT`.
- Errors: `RuntimeError` for set-up failures; per-service `except Exception` + `log.exception` in `check_all`; 503 for read failures in the API.

Components are listed in `component-inventory.md`; endpoints in `api-documentation.md`.
