# Test Results: incident fix

Run on 2026-12-21, macOS, from the project folder. Nothing was left running.

## Build

- `npm run build --workspace frontend`: success, exit 0, `built in 119ms`. One warning that a chunk is over 500 kB, unchanged from before. The `frontend/dist/` folder it wrote was removed afterwards.

## Tests

| Layer | Command | Total | Passed | Failed | Skipped |
|---|---|---|---|---|---|
| Page (Vitest) | `npm run test --workspace frontend` | 5 | 5 | 0 | 0 |
| Backend (pytest) | `uv run --no-sync pytest backend/tests` (through `npm test`) | 33 | 33 | 0 | 0 |
| End to end (Playwright, Chrome) | `npx playwright test` (through `npm test`) | 3 | 3 | 0 | 0 |

`npm test` exited 0 and printed "All tests passed." The backend run has one warning: starlette's test client warns that using `httpx` with it is deprecated. It is not from this change.

Before the change, on the unchanged tree, the developer ran the incident, sample and API tests: 10 passed. After: the backend suite had grown from 19 to 33 tests (14 more, in `test_incidents.py`, `test_runner.py` and `test_api.py`).

## The fix, in the tests

- One failed check opens an incident at that check's time (`backend/tests/test_incidents.py`): the targeted regression for the report.
- A failed check run through `check_all`, the real check path, leaves one open incident (`backend/tests/test_runner.py`).
- In Chrome, against stub servers with a one-second check interval: stopping the stub opens an incident and the page shows Down; starting it closes the incident and the page shows Up (`e2e/status.spec.ts`).
- `STATUS_OPEN_AFTER=3` and `STATUS_CLOSE_AFTER=2` bring back the old rule, and wrong values are refused with the variable's name (`backend/tests/test_incidents.py`, `backend/tests/test_api.py`).

## Coverage

No coverage floor applies to this scope and the project sets none. None was measured, and no threshold was changed.

## Not run

- The page was not opened by hand and dark mode was not viewed. This change touches no page code.
- The live backend against the real Accountable was not run, so the fix has not been seen against a real stopped Accountable on this machine. The end-to-end run uses stub servers that behave the same way (no answer is a failed check).
- `npm run seed` was not run, so the sample history under the new rules was checked only through the seeded-data test and the end-to-end first-load test, not by looking at the page.
