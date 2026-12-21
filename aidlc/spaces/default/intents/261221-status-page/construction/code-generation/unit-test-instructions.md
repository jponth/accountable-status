# Unit Test Instructions: Accountable Status

Strategy: Minimal, test-after. About 15 unit tests, plus 3 end-to-end tests.

## Test framework setup

- Backend: pytest, configured in `pyproject.toml` (`testpaths = ["backend/tests"]`). Installed with `uv sync`.
- Frontend: Vitest with jsdom and Testing Library, configured in `frontend/vite.config.ts`.
- End to end: Playwright Test in `e2e/` with the installed Google Chrome (`channel: "chrome"`).

## Commands (run from the repo root)

- Backend unit tests: `uv run pytest backend/tests`
- Frontend unit tests: `npm run test --workspace frontend`
- End-to-end tests: `npx playwright test`
- Everything: `npm test`

## Expected coverage

No coverage floor applies to this scope (poc). No threshold is set in the test configuration, so there is none to lower.

## Mocking and stubbing

- Checks call a small stub HTTP server started inside the test, with a page address and an API address, so no test calls the real Accountable. The stub answers 200, 401, 500 or nothing as the test needs.
- The clock is passed into the check, incident and statistics functions, so no test waits for a real minute.
- Frontend tests use a fixed `/api/status` sample response and do not call a server.

## Test data

- Every backend test makes its own SQLite database in a temporary folder. No test touches `data/status.db`.
- End-to-end tests set `STATUS_DB` to their own file and use their own ports, apart from 5190 and 8790.
