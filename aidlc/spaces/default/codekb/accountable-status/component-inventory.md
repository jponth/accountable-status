# Component Inventory

## Backend
### checker
`backend/status/checker.py`. Probes addresses, records a check. Depends on httpx, `status.db`.

### runner
`backend/status/runner.py`. Interval from env (default 60 s), `check_all` per service with exception isolation, `run_forever` loop. Depends on checker, incidents, db.

### incidents
`backend/status/incidents.py`. `decide` rules, `update_incidents` (live), `derive_incidents` and `insert_incidents` (sample). Thresholds 3 open / 2 close. Depends on db.

### db
`backend/status/db.py`. Tables `service`, `service_address`, `check`, `incident`; engine with WAL and 5 s busy timeout; `init_db`, `ensure_services`, `has_checks`, `utcnow`. Table columns: check(`id`, `service_id`, `checked_at`, `up`, `response_ms`) indexed on (`service_id`, `checked_at`); incident(`id`, `service_id`, `opened_at`, `closed_at`).

### api
`backend/status/api.py`. FastAPI app factory, lifespan (init, ensure service, seed if no checks, start loop), `/api/status`. Depends on db, runner, sample, stats.

### stats
`backend/status/stats.py`. Daily bars and hourly response averages (SQLite `strftime` grouping).

### sample
`backend/status/sample.py`. Deterministic 90-day history (seed 20260101), calls `derive_incidents`.

### cli
`backend/status/cli.py`. Seed command with confirmation prompt.

### main
`backend/status/main.py`. Configures logging, builds `app`.

## Frontend
### App
`frontend/src/App.tsx`. Loads `/api/status` on mount and every 30 s, shows error or loading.

### components
`frontend/src/components.tsx`. `DayBars`, `ResponseChart` (recharts), `ServicePanel`, `IncidentList`.

### api-client and format
`frontend/src/api.ts` (`fetchStatus`), `frontend/src/format.ts` (UTC time formatting), `frontend/src/types.ts`.

## Tooling
### scripts
`scripts/dev.mjs`, `seed.mjs`, `test.mjs`, `lib.mjs`, `test-servers.mjs` (stub Accountable + test backend + page on test ports 18173, 18765, 18999, 18790, 15190).

### e2e
`e2e/status.spec.ts`. Serial: first load, down opens an incident, up closes it.
