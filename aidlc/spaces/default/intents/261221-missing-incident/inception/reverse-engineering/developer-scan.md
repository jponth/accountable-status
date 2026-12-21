## Developer Code Scan Results

### Scan Coverage
- **Analyzed deeply**:
  - `backend/status/` (checker.py, runner.py, incidents.py, db.py, cli.py, main.py, sample.py, stats.py, api.py, __init__.py)
  - `backend/tests/` (conftest.py, test_incidents.py, test_checker.py, test_api.py, test_db.py, test_sample.py, test_stats.py)
  - `scripts/` (dev.mjs, lib.mjs, seed.mjs, test.mjs, test-servers.mjs)
  - `e2e/status.spec.ts`
  - `package.json`, `pyproject.toml`, `playwright.config.ts`, `frontend/package.json`, `frontend/vite.config.ts`
  - `frontend/src/` (App.tsx, api.ts, components.tsx, format.ts, types.ts)
- **Skimmed only**:
  - `frontend/src/App.test.tsx` (test names only)
  - `frontend/src/styles.css`, `frontend/src/main.tsx`, `frontend/src/test-setup.ts`, `frontend/index.html`, `frontend/tsconfig.json`
  - `docs/TECH_STACK.md`, `README.md`, `course/instructions.md` (course text, not opened beyond its size)
  - `uv.lock`, `package-lock.json` (names only, bodies not read)
- **Left out**: `.claude/`, `aidlc/` (AI-DLC install and workspace), `data/`, `node_modules/`, `.venv/`, `dist/`, `test-results/`, `playwright-report/`, `__pycache__/` (ignored or not people-written), and `../accountable` (separate app, not scanned)

### Packages Found
- `status` (backend/status) — Python package — Python 3.12 — FastAPI app, check loop, incident rules, SQLite access
- `accountable-status-frontend` (frontend/) — npm workspace — TypeScript/React — the status page
- `accountable-status` (root) — npm root — Node scripts and Playwright e2e

### Build System
- **Type**: uv (Python, `uv_build` backend, module-root `backend`) plus npm workspaces (Vite for the page); no compiled backend step
- **Config Files**: `pyproject.toml`, `uv.lock`, `package.json`, `package-lock.json`, `frontend/package.json`, `frontend/vite.config.ts`, `frontend/tsconfig.json`, `playwright.config.ts`
- **Build Dependencies**: root workspace -> `frontend`; `npm run dev` -> `scripts/dev.mjs` -> `uv run uvicorn status.main:app` (port 8790) + Vite (port 5190)

### APIs Discovered
- REST/JSON (FastAPI) — `backend/status/api.py` — 1 endpoint: `GET /api/status`
- Outbound HTTP GET checks (httpx) — `backend/status/checker.py` — to the page address and API address of each service

### Frameworks & Libraries
- FastAPI >=0.168.4, uvicorn >=0.58.0 — backend web server
- SQLAlchemy >=2.1.10 (Core) — SQLite access
- httpx >=0.29.0 — outbound checks
- React ^19.3.1, Vite ^8.4.5, recharts ^3.11.3, TypeScript ^7.1.2 — frontend
- pytest >=9.2.0, vitest ^5.1.2, @testing-library/react, jsdom, @playwright/test ^1.66.1 — tests

### Test Coverage
- **Test Directories**: `backend/tests/`, `frontend/src/App.test.tsx`, `e2e/`
- **Test Frameworks**: pytest, Vitest (jsdom), Playwright Test (installed Chrome)
- **Coverage Config**: absent (no coverage tool configured)

### Code Quality Indicators
- **Linting**: none configured (no ruff/eslint/prettier config files; `noqa` comments appear in db.py and conftest.py)
- **CI/CD**: none found
- **Documentation**: root README is two lines; docstrings on most backend functions; `docs/TECH_STACK.md` describes the stack and ports

### Technical Debt Signals
- No linter, formatter or coverage config; no CI (repo-wide)
- Incident logic has no test that runs `check_all` / `run_forever` / the app lifespan loop end to end in pytest (`backend/tests/`); only e2e exercises the live loop
- `backend/status/runner.py:41` catches every exception per service and only logs it

## Handoff Summary
- **Intent-relevant finding**: Live incident opening runs in `backend/status/runner.py` `check_all` (line 33-42): for each service id it calls `run_check` (checker.py:57) then `update_incidents` (incidents.py:29) inside one `try/except Exception` that logs and continues. `update_incidents` reads (a) the service's incident row with `closed_at IS NULL` and (b) the 3 newest check rows by `checked_at DESC`, and `decide` (incidents.py:14) opens when `not is_open` and all 3 are down, closing when open and the 2 newest are both up. Constants: `OPEN_AFTER = 3`, `CLOSE_AFTER = 2`, check interval 60 s (`STATUS_CHECK_INTERVAL` overrides), HTTP timeout 10 s. A check is down only on an `httpx.HTTPError` (no answer/timeout), or when the service has no addresses; any HTTP status counts as up. The loop is started only in the FastAPI lifespan (`api.py:82`) via `uvicorn status.main:app`; `npm run dev` does not start Accountable. Tests: `test_incidents.py` covers open/close via `update_incidents` on hand-fed checks; `test_checker.py` covers up/down classification; e2e (`e2e/status.spec.ts`) covers open and close against stub servers with a 1 s interval. Not covered by pytest: `check_all`, `run_forever`, the lifespan task, and the error path in `check_all`.
- **Risks / follow-up**: Facts to preserve: `checked_at` values come from `utcnow()` computed once per loop pass (`runner.py:47`) and are stored timezone-naive UTC; seeded data uses whole-minute stamps up to the minute before seeding, and seeding runs only on an empty DB (`api.py:78`); the incident `opened_at` is the time of the oldest of the three checks. `../accountable` is addressed at `http://localhost:5173` (page) and `http://localhost:8765/api/meta` (API) by default. No diagnosis has been made.
