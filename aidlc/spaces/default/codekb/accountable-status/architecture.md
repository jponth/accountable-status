# Architecture

## Architecture Analysis

### System Overview
Two local processes started by `npm run dev` (`scripts/dev.mjs`): a FastAPI backend on 127.0.0.1:8790 (`uvicorn status.main:app`) and a Vite dev server on 5190 that proxies `/api` to the backend. The backend owns a SQLite file (default `data/status.db`, env `STATUS_DB`) and runs an in-process background loop. Accountable is not started by this app; with it stopped, checks record it as down (`scripts/dev.mjs` header comment).

### Architectural Style
Modular monolith: one Python package plus a single-page React app. The check loop is an asyncio task inside the web process (started in the FastAPI lifespan, `backend/status/api.py:82`), with blocking work moved to a thread (`asyncio.to_thread`, `runner.py:47`).

### Component Relationships
```mermaid
flowchart LR
  Browser[React page] -->|GET /api/status every 30s| Vite[Vite proxy 5190]
  Vite --> API[FastAPI api.py 8790]
  API --> Stats[stats.py]
  API --> DB[(SQLite status.db)]
  Lifespan[api.py lifespan] --> Loop[runner.run_forever]
  Loop --> Checker[checker.run_check]
  Loop --> Inc[incidents.update_incidents]
  Checker -->|GET page + API| Acc[Accountable 5173 / 8765]
  Checker --> DB
  Inc --> DB
  Stats --> DB
```
<!-- Text fallback: the browser polls the Vite proxy, which forwards to FastAPI; FastAPI reads SQLite via stats.py. The FastAPI lifespan starts runner.run_forever, which calls checker.run_check (HTTP GETs to Accountable, inserts a check row) and then incidents.update_incidents (reads checks and incidents, inserts or updates an incident row). -->

### Data Flow
1. `run_forever` loops: `check_all(engine, utcnow())` then sleeps `interval` (60 s default).
2. `check_all` selects all service ids; per id, inside a try/except that logs and continues: `run_check` -> `update_incidents`.
3. `run_check` reads the service's addresses, calls `check_addresses`, inserts one `check` row with `checked_at = now`.
4. `update_incidents` reads state and applies `decide` (below), inserting or updating one `incident` row in one transaction.
5. `GET /api/status` builds services, 90 daily bars, 168 hourly points and all incidents from the tables.

### Incident rules (facts)
- Thresholds: `OPEN_AFTER = 3`, `CLOSE_AFTER = 2` (`incidents.py:10-11`).
- State read: the service's open incident (`closed_at IS NULL`, any) and the 3 newest `check` rows by `checked_at DESC` (`incidents.py:31-41`).
- Open: no open incident and exactly 3 newest checks all down; `opened_at` = time of the oldest of those 3. Close: an open incident and the 2 newest checks both up; `closed_at` = time of the older of those 2.
- Down means: an `httpx.HTTPError` from any address (stops at the first failing address), or the service having no address rows. Any HTTP status counts as up. Timeout 10 s, redirects not followed (`checker.py`).
- The same `decide` is reused by `derive_incidents` for the sample history.

### Key Design Decisions
- Incidents are stored rows derived after every check, not computed at read time (`api.py` just reads them).
- Times are stored as naive UTC `DateTime`; API formats them with a `Z` suffix.
- Sample seeding runs when the database has no checks (`has_checks`), at app start.
- A per-service failure in the loop is logged and swallowed so other services continue.

### Improvement Opportunities
Recorded as observations only: no pytest drives `check_all`/`run_forever`; no lint/CI config (see `code-quality-assessment.md`).

## Interaction Diagrams

### One check cycle
```mermaid
sequenceDiagram
  participant L as run_forever
  participant C as check_all
  participant K as run_check
  participant A as Accountable
  participant D as SQLite
  participant I as update_incidents
  L->>C: utcnow() via to_thread
  C->>D: select service ids
  C->>K: service_id, now
  K->>D: select addresses
  K->>A: GET page, GET api
  K->>D: insert check
  C->>I: service_id
  I->>D: select open incident, 3 newest checks
  I->>D: insert or update incident (if decide returns)
  L->>L: sleep interval
```
<!-- Text fallback: run_forever calls check_all in a thread; check_all lists services, and for each runs run_check (read addresses, GET each, insert check) then update_incidents (read open incident and 3 newest checks, insert/close an incident when the rule fires); then the loop sleeps. -->

### Page load
```mermaid
sequenceDiagram
  participant B as Browser
  participant P as Vite proxy
  participant F as FastAPI
  participant D as SQLite
  B->>P: GET /api/status
  P->>F: forward
  F->>D: services, incidents, latest check, bars, hours
  F-->>B: JSON status
```
<!-- Text fallback: the browser requests /api/status through the Vite proxy; FastAPI reads services, incidents, latest checks and aggregates from SQLite and returns JSON. -->
