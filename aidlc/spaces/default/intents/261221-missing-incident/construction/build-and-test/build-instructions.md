# Build Instructions: incident fix

Inputs: `code-generation-plan.md`, `unit-test-instructions.md` and `code-summary.md` in `construction/code-generation/`.

## Prerequisites

- Node.js 24 or later and npm.
- Python 3.12 and `uv`.
- Google Chrome installed (the end-to-end tests use it).

## Install dependencies

- `npm install` at the repo root (installs the `frontend` workspace too).
- `uv sync` at the repo root (installs the backend and test packages into `.venv`).

## Environment

No variables are required. The two new ones, with their defaults:

- `STATUS_OPEN_AFTER`: failed checks in a row that open an incident. Default 1.
- `STATUS_CLOSE_AFTER`: good checks in a row that close an incident. Default 1.

A value that is not a whole number of at least 1 stops the backend at startup with a message naming the variable. The older ones are unchanged: `STATUS_DB`, `STATUS_CHECK_INTERVAL`, `STATUS_ACCOUNTABLE_PAGE_URL`, `STATUS_ACCOUNTABLE_API_URL`, `STATUS_WEB_PORT`, `STATUS_API_PORT`. There are no secrets.

## Build

- Type check and bundle the page: `npm run build --workspace frontend`. It writes `frontend/dist/`, which is not part of the project. This change touches no page code, so the build only confirms nothing broke.
- The backend has no build step.

## Verify the build

- The build command exits 0 and prints `built in`.
- `uv run --no-sync pytest backend/tests -q` passes (it also proves the backend imports and starts).

## Troubleshooting

- The build warns that a chunk is larger than 500 kB. This is a warning only (the charting library is the bulk of it) and is unchanged.
- The backend stops at startup saying `STATUS_OPEN_AFTER must be a whole number of at least 1`: fix or remove the variable.
- Sample data that was seeded before this change keeps its old incidents. Run `npm run seed` to rebuild it under the new rules; it asks before replacing anything.
- A seed run with `STATUS_OPEN_AFTER` or `STATUS_CLOSE_AFTER` set gives a different sample history from the one the tests expect.
