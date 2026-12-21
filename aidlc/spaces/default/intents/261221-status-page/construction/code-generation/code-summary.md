# Code Summary: Accountable Status

## Files created or modified

- Root: `package.json`, `package-lock.json`, `pyproject.toml`, `uv.lock`, `playwright.config.ts`; `.gitignore` gained `data/`, `node_modules/`, `dist/`, `.venv/`, `__pycache__/`, `playwright-report/`, `test-results/`.
- Backend (`backend/status/`): `db.py`, `checker.py`, `incidents.py`, `stats.py`, `runner.py`, `sample.py`, `cli.py`, `api.py`, `main.py`.
- Backend tests (`backend/tests/`): database, checker, incidents, stats, sample, API.
- Frontend (`frontend/`): React, Vite and recharts; `src/App.tsx`, `components.tsx`, `api.ts`, `format.ts`, `styles.css`, `App.test.tsx`.
- Scripts (`scripts/`): `dev.mjs`, `seed.mjs`, `test.mjs`, `test-servers.mjs`, `lib.mjs`.
- End to end: `e2e/status.spec.ts`.
- Nothing in `../accountable` was changed (its git status is clean). `README.md` and `docs/` are untouched.

## How to run

- `npm run dev` installs what is missing, starts the backend (port 8790) and the page (port 5190), and prints the address. The first start fills `data/status.db` with about 130,000 sample checks, which takes a few seconds.
- Accountable is started separately (`npm run dev` in `../accountable`, as a background task). With it stopped, live checks record down.
- `npm run seed` asks for `yes` and then resets the database to the sample data.
- `npm test` runs pytest, Vitest and Playwright, and fails if any of them fails.
- Optional settings, with the plan's defaults when unset: `STATUS_CHECK_INTERVAL` (seconds, 60), `STATUS_ACCOUNTABLE_PAGE_URL`, `STATUS_ACCOUNTABLE_API_URL`, `STATUS_WEB_PORT` (5190), `STATUS_API_PORT` (8790), `STATUS_DB`.

## Key implementation decisions

- Days run midnight to midnight UTC. A down check stores no response time, and the chart averages an hour's up checks (an hour with none is a gap).
- The API sends each day's colour already worked out, so the 99.9 and 99 rule lives only in `backend/status/stats.py`.
- The page refreshes `/api/status` every 30 seconds.
- A bug where every day showed red (a SQLAlchemy boolean sum) was found and fixed in `stats.py`, and the sample test covers it.

## Test results

- `uv run pytest backend/tests`: 19 passed.
- `npm run test --workspace frontend`: 5 passed.
- `npx playwright test`: 3 passed, in Google Chrome, on test ports with a stub Accountable and a database of its own.
- `npm test`: all three ran and passed.
- Frontend type check and build passed (`frontend/dist` removed afterwards).

## Not executed or not verified

- Dark mode was not viewed (it follows `prefers-color-scheme`).
- Windows and Linux paths in the scripts were not run; only macOS was.
- A fresh-checkout `npm run dev` was not run from nothing, since `node_modules` and `.venv` already existed.
- The interactive `npm run seed` script was not run; its prompt logic is unit-tested.

## Deviations from the plan

- Added optional environment settings (listed above) for the check interval, addresses and ports, so tests can point at a stub.
- Plan step 15 (this file and `traceability.json`) was completed by the workflow, not the developer.
