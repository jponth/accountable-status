# Code Generation Plan: Accountable Status

## Summary

- Builds: a status page that checks Accountable every minute, with 90 daily bars, a 7-day response-time chart, an incident list and 90 days of sample history
- Touches: new `package.json`, `pyproject.toml`, `scripts/`, `backend/status/`, `backend/tests/`, `frontend/`, `e2e/` and `data/` at the repo root; nothing in `../accountable` and none of the existing `README.md`, `docs/` or `course/` files
- Tests: about 15 unit tests (pytest and Vitest) and 3 end-to-end tests (Playwright), one per requirement plus a happy-path test per component

## Inputs

- Requirements: `inception/requirements-analysis/requirements.md` (FR1 to FR5, NFR1 to NFR5), tech stack `docs/TECH_STACK.md`, brand skill.
- Accountable is read at `../accountable` only: its page is http://localhost:5173 and its API is http://localhost:8765/api/meta. Nothing is copied from it or changed.
- No Units: this is one build with one plan (poc scope).
- Testing: test-after, Minimal strategy. Each layer is built, then its tests are written and run.

## Decisions made while planning

These settle the open gaps the reviewers raised. They are the developer's call and show up here so you can change them.

- A day runs midnight to midnight UTC. Today's bar counts the checks so far and so may show a partial day. (FR3.1, FR3.2)
- A down check stores no response time. The hourly chart value is the average response time of that hour's up checks, and an hour with no up checks is a gap in the line. (FR1.4, FR3.3)
- A missed minute (backend stopped) is no data and not down. Seeded and live checks share one series. (FR1.1, FR5.1)
- A check times out after 10 seconds. (FR1.3, assumption A1)
- A 500 from Accountable counts as up, because any answer counts as up (Q6). The page shows only up or down.
- `npm run dev` starts the status page and its backend only. Accountable is started separately; with it stopped, live checks record down.
- `npm run seed` asks "Reset the database to the sample data? Type yes to continue." and anything other than `yes` leaves the database as it is.

## Steps

- [x] Step 1: Project structure and configuration skeleton
  - Root `package.json` (npm workspace `frontend`, scripts `dev`, `test`, `seed`), `pyproject.toml` and `uv.lock` (package `status` in `backend/status`), `.gitignore` additions for `data/`, `node_modules/`, `.venv/`, `playwright-report/`, `test-results/`. (NFR1, NFR2)
- [x] Step 2: Test runners and the exact test commands
  - Vitest config in `frontend/vite.config.ts`, pytest config in `pyproject.toml`, `playwright.config.ts` with the installed Google Chrome and a webServer that starts the app on test ports with its own database and a stub Accountable. Commands are recorded in `unit-test-instructions.md`. (NFR4)
- [x] Step 3: Data model and database - implement
  - SQLAlchemy Core tables in `backend/status/db.py`:
    - `service`: `id` (key), `slug`, `name`. Holds the services list so a later service needs no code change. (FR2.1, FR2.2)
    - `service_address`: `id` (key), `service_id`, `label` (page or api), `url`. The two addresses one check calls. (FR1.2)
    - `check`: `id` (key), `service_id`, `checked_at` (UTC), `up` (true or false), `response_ms` (empty for a down check); index on (`service_id`, `checked_at`) so day and hour totals stay quick over 130,000 rows. (FR1.4)
    - `incident`: `id` (key), `service_id`, `opened_at`, `closed_at` (empty while open). (FR4.1 to FR4.3)
  - Create the tables on first start in a SQLite file at `data/status.db`, path set by `STATUS_DB`. (NFR1)
- [x] Step 4: Data model and database - write and run its tests
  - One pytest test that the tables are created and a check row round-trips.
- [x] Step 5: Data access and business logic - implement
  - `backend/status/checker.py`: one check calls every address of a service with a 10-second timeout, any HTTP answer is up, the response time is the slower address, and a check never writes to Accountable. (FR1.1 to FR1.5)
  - `backend/status/incidents.py`: after each check, open an incident on three failed checks in a row (opened_at is the first of the three) and close it on two good checks in a row (closed_at is the first of the two). (FR4.1, FR4.2)
  - `backend/status/stats.py`: 90 daily uptime values in UTC with the green, amber, red and grey rule; hourly average response times for 7 days. (FR3.1 to FR3.3)
  - `backend/status/runner.py`: a background loop that runs all services every 60 seconds. (FR1.1)
- [x] Step 6: Business logic - write and run its tests
  - pytest for the check result with a stub server: up on any answer incl. 401, down on no answer, slower address wins.
  - pytest for the incident rule: 2 failures open nothing, 3 open one, 1 good check keeps it open, 2 close it.
  - pytest for day colors at 99.9, 99 and below, and grey for no checks; and hourly averages with a gap.
- [x] Step 7: Sample history - implement
  - `backend/status/sample.py`: 90 days of one check per minute for Accountable with a fixed random seed, days in green, amber and red, a few outages that produce closed incidents, plus response times that vary by hour. Run on first start into an empty database, and by `npm run seed` after the yes prompt via `backend/status/cli.py`. (FR5.1 to FR5.3)
- [x] Step 8: Sample history - write and run its tests
  - pytest: seeding fills 90 days, includes all three colors and at least three closed incidents; the prompt refuses anything but `yes`.
- [x] Step 9: API - implement
  - `backend/status/api.py` and `main.py` (FastAPI): `GET /api/status` (services with current state, 90 daily bars, 7-day hourly response times, incidents newest first, FR3.1 to FR3.4, FR4.3). Starts the check loop on startup. Port 8790, bound to 127.0.0.1. (NFR2)
- [x] Step 10: API - write and run its tests
  - pytest with the FastAPI test client: shape of `/api/status` for the seeded database.
- [x] Step 11: Page - implement
  - React, Vite and recharts in `frontend/` on port 5190, `/api` proxied to 8790. The brand skill's fonts (Instrument Sans, Instrument Serif, JetBrains Mono through `@fontsource` packages), colors, light and dark surfaces, rounded panels with no outline, no one-edge borders and no gradient fills. One panel per service with name, current state, 90 bars (each with a hover title giving date and uptime) and the 7-day chart; an incident list below. Plain business English labels. `data-testid` on the bars, chart and incident rows. (FR3.1 to FR3.5, NFR2)
- [x] Step 12: Page - write and run its tests
  - Vitest: bar color for each uptime band, the incident list shows open and closed incidents, and the page renders a service from a sample response.
- [x] Step 13: Environment and build configuration
  - `scripts/dev.mjs` (installs what is missing on first run, starts backend and frontend together, prints the address), `scripts/seed.mjs`, `scripts/test.mjs` (Vitest, pytest, then Playwright; fails if any fails). (NFR3, NFR4)
- [x] Step 14: End-to-end tests
  - `e2e/status.spec.ts` (Playwright, installed Google Chrome): first load of a seeded database shows Accountable with 90 bars, the chart and incidents; with the stub Accountable stopped for three checks an incident opens and closes after two good ones. The tests start the app themselves on their own ports and database. (NFR3, FR4)
- [ ] Step 15: Documentation and traceability
  - `code-summary.md` (how to run, what was built, tests not run), a short run section for the person in `code-summary.md` and not in `README.md`, and `traceability.json` mapping each FR and NFR to its file.

## Traceability to requirements

| Requirement | Plan steps |
|---|---|
| FR1.1 to FR1.5 | 5, 6 |
| FR2.1, FR2.2 | 3, 7 |
| FR3.1 to FR3.4 | 5, 9, 11 |
| FR3.5 | 11 |
| FR4.1 to FR4.3 | 5, 6, 14 |
| FR5.1 to FR5.3 | 7, 8 |
| NFR1 | 1, 3 |
| NFR2 | 1, 9, 11 |
| NFR3 | 13, 14 |
| NFR4 | 2, 13 |
| NFR5 | 14 |

## Testing Contract

```json
{
  "version": 1,
  "methodology": "test-after",
  "source": "org",
  "ordering": "implement each applicable testable layer, then write and run that layer's tests.",
  "scope": "poc",
  "test_strategy": "minimal",
  "project_type": "greenfield",
  "applicable_notes": [
    {
      "layer": "org",
      "text": "We treat tests as a first-class deliverable in every Bolt. The specific\nmethodology (TDD, BDD, ATDD, or classic test-after) is affirmed at\npractices-discovery and recorded in `team.md` under this heading with explicit\n`Methodology` and `Ordering` fields; Code Generation resolves those fields\nindependently from coverage, tooling, and scope notes.\n\nWhen no posture has been affirmed, our default per scope is:\n- **Methodology**: test-after\n- **Ordering**: implement each applicable testable layer, then write and run\n  that layer's tests.\n- `mvp`, `enterprise`, `feature`, `infra` add an 80% line-coverage\n  floor and CI execution before merge.\n- `bugfix`, `security-patch` add a targeted regression for the specific\n  bug/vulnerability and require the existing suite to remain green.\n- `express` uses the Minimal strategy: requirement-driven unit tests (one per\n  requirement, with a happy-path floor per component); existing tests remain\n  green.\n- `poc`, `refactor`, `workshop`, `classic` add no extra new-test floor and require the\n  existing suite to remain green.\n\nThe active `Test Strategy` still applies in every scope and determines test\nvolume/types. Scope floors are additive; they never reduce or replace the\nselected strategy.\n\nBuild and Test verifies defined coverage floors and affirmed quality targets;\nthey may not be weakened to make a step pass.\n\nAffirm a stricter posture in `team.md` if the team commits to one."
    }
  ],
  "obligations": {
    "strategy": "minimal",
    "strategy_volume": [
      "One verifiable test per requirement at the narrowest effective level.",
      "At least one happy-path unit test per component.",
      "Unit tests are the default; a bugfix/security scope floor may require an integration or E2E regression when that is the narrowest level that reproduces the defect."
    ],
    "scope_floor": [
      "Keep the existing test suite green.",
      "This scope adds no extra new-test floor beyond the selected test strategy."
    ],
    "combination_rule": "Apply every selected-strategy obligation and every scope-floor obligation; neither replaces the other, and a targeted scope regression may add the narrowest necessary test type beyond the strategy default."
  },
  "plan_profile": {
    "methodology": "test-after",
    "runner_step": "Bootstrap the minimal test runner/configuration and record the exact unit-scoped command.",
    "runner_ready_before_first_test": true,
    "testable_layers": [
      "Data model / database behavior",
      "Repository / data access",
      "Business logic",
      "API / endpoint",
      "Frontend behavior"
    ],
    "steps": [
      "Project structure and production configuration skeleton.",
      "Bootstrap the minimal test runner/configuration and record the exact unit-scoped command.",
      "Data model / database behavior - implement.",
      "Data model / database behavior - write and run its tests after implementation.",
      "Repository / data access - implement.",
      "Repository / data access - write and run its tests after implementation.",
      "Business logic - implement.",
      "Business logic - write and run its tests after implementation.",
      "API / endpoint - implement.",
      "API / endpoint - write and run its tests after implementation.",
      "Frontend behavior - implement.",
      "Frontend behavior - write and run its tests after implementation.",
      "Environment/build configuration.",
      "Documentation and traceability."
    ]
  },
  "input_sha256": "sha256:97bdefa0b0dfb6681c9f98e73e805644f4626c8f85c567117b7e777775aad8b5",
  "contract_sha256": "sha256:5b658c44eb383d5747fa81753fb83939c48af9b94d9994160fbfa50ef3dd5240"
}
```
