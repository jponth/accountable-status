# Unit Test Instructions: open an incident on the first failed check, thresholds set by environment variables

Strategy: Minimal, bugfix floor (one targeted regression), test-after. Runner: pytest for the backend and Playwright for end to end. Both already exist, so no setup is needed beyond `npm install` and `uv sync`, which the project's own scripts do.

## Commands (run from the project folder as written)

Incident rules, check loop, sample history and startup, backend only:

```
uv run --no-sync pytest backend/tests/test_incidents.py backend/tests/test_runner.py backend/tests/test_sample.py backend/tests/test_api.py
```

The incident end-to-end tests, in Chrome against stub servers (they start their own servers on their own ports and their own database in `test-results/`, not `data/status.db`):

```
npx playwright test e2e/status.spec.ts
```

Existing suite, kept green (page tests, backend tests, end to end):

```
npm test
```

## What is tested

| Test | Level | Proves |
|---|---|---|
| one failed check opens an incident, default settings (new) | unit, `update_incidents` | the reported bug: one failed check opens an incident at that check's time |
| a run of failures opens one incident at the first failure (reworked) | unit | repeated failures do not open more than one |
| one good check closes it, default settings (new) | unit | the new default close rule |
| `STATUS_OPEN_AFTER=3` needs three failures (new) | unit | the open number is read from the environment |
| `STATUS_CLOSE_AFTER=2` needs two good checks (reworked) | unit | the close number is read from the environment |
| wrong values raise an error naming the variable (new) | unit | `abc`, `0`, `-2`, `1.5` are refused for both variables |
| series rule gives the same result as the live rule (reworked) | unit, `derive_incidents` | sample history and live checks use the same rule |
| a failed check run through `check_all` opens an incident (new) | integration | the real path: check recorded, then rule applied |
| a wrong setting stops startup (new, if the startup code can run in a test) | integration | a typo is reported at once, not inside every check |
| sample history keeps 90 bars, all colors, closed incidents (existing) | unit | regrouped sample failures still give green, amber and red days |
| a failed check opens an incident, a good check closes it (renamed) | end to end | the page shows an open incident and Down after a stopped Accountable, then clears |

## Coverage targets

No coverage floor is set for this scope or by the project, and none is added or changed. Counts: about 10 changed or new tests, inside the Minimal range.

## Mocking and test data

- Tests never call the real Accountable. The integration test points the service at a local port nothing listens on (a failed connection is a down check), and end to end uses the existing stub servers in `scripts/test-servers.mjs`.
- Each backend test gets its own database from the `engine` fixture in `backend/tests/conftest.py`; the seeded database comes from `seeded_engine` with a fixed clock (`FIXED_NOW`) and fixed random seed, so sample data is repeatable.
- A fixture in `conftest.py` removes `STATUS_OPEN_AFTER` and `STATUS_CLOSE_AFTER` before every test; tests that need a value set it with `monkeypatch`.
