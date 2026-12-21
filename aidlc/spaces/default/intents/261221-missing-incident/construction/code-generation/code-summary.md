# Code Summary: incidents open on the first failed check

## What changed

An incident now opens on the first failed check and closes on the first good check. Before, it needed three failed checks in a row to open and two good checks to close. The database showed the cause of the report: the last outage had two failed checks in a row (17:39 and 17:40 UTC on 2026-12-21), the page showed Down, and no incident opened because three were needed.

The two numbers are now settings. `STATUS_OPEN_AFTER` and `STATUS_CLOSE_AFTER` are read from the environment each time the rule runs. When a variable is not set, its value is 1. A value that is not a whole number of at least 1 (`abc`, `0`, `-2`, `1.5`, empty) stops the app at startup with a message naming the variable. Setting `STATUS_OPEN_AFTER=3` and `STATUS_CLOSE_AFTER=2` brings back the old rule.

## Files

| File | Change |
|---|---|
| `backend/status/incidents.py` | The constants `OPEN_AFTER` and `CLOSE_AFTER` are gone. `open_after()` and `close_after()` read the settings. `decide`, `update_incidents` and `derive_incidents` use them. The rule looks back over the larger of the two numbers, so a larger close number is not cut short by a smaller open number. |
| `backend/status/api.py` | Startup calls `open_after()` and `close_after()`, so a wrong value is reported at once. |
| `backend/status/sample.py` | Amber days keep 5 to 9 failed minutes, grouped into 2 or 3 short runs of consecutive minutes, so the sample history shows a handful of short incidents and not about 75 one-minute ones. Single-miss days are still one failed check, which is now a one-minute incident. |
| `backend/tests/conftest.py` | A fixture removes both settings before every test, and the shared seeded database is built without them, so the person's shell cannot change a result. |
| `backend/tests/test_incidents.py` | Reworked for the new defaults and the two settings, including wrong values and the series rule. |
| `backend/tests/test_runner.py` (new) | One test through `check_all` with an address nothing answers on: one call leaves one open incident. |
| `backend/tests/test_api.py` | One startup test: a wrong `STATUS_OPEN_AFTER` stops startup and names the variable. |
| `scripts/test-servers.mjs` | Pins both settings to 1 for the end-to-end run. |
| `e2e/status.spec.ts` | The two incident tests are renamed to "a failed check opens an incident" and "a good check closes it again". |

## Tests

- Regression for the report: one failed check opens an incident at that check's time (`backend/tests/test_incidents.py`). A second regression goes through the real check loop (`backend/tests/test_runner.py`).
- Run on the unchanged code first: 10 passed (incidents, sample, API). After the change: `uv run --no-sync pytest backend/tests -q` gave 33 passed, and `npx playwright test e2e/status.spec.ts` gave 3 passed.
- `npm test` ran page tests (5 passed), backend tests (33 passed) and end-to-end tests (3 passed) and ended with "All tests passed."
- Tests written but not run: none. Every test ran. The sample test needed no change. No coverage floor applies to this scope, so none was set or changed.

## Traceability

This bugfix plan skips Requirements Analysis, so there are no requirement IDs. `traceability.json` uses one ID of its own, `BUG1`, for the person's report ("when the Accountable app was down, it did not open a new incident"), traced to `backend/status/incidents.py`. Its regression tests are in `backend/tests/test_incidents.py` and `backend/tests/test_runner.py`.

## Decisions

- Open on the first failed check: chosen by the person at the start of this stage. Both numbers default to 1 and are settings: requested at plan approval.
- Deviation from the plan: the shared `seeded_engine` fixture in `conftest.py` is also built without the settings. The per-test fixture cannot reach it.

## Left alone, on purpose

- Incidents already in the database are not recomputed, so the 17:39 outage stays without one. A new sample history (`npm run seed`) uses the new rules.
- The service-list query at the top of `check_all` in `backend/status/runner.py` still has no guard around it (finding R-01 from the first build).
- `data/status.db` and its companion files were only read, never changed by this work. The page, the API responses and the database tables are unchanged.
