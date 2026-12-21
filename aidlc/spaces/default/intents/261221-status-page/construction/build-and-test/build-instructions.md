# Build Instructions: Accountable Status

Inputs: `code-generation-plan.md`, `unit-test-instructions.md` and `code-summary.md` in `construction/code-generation/`.

## Prerequisites

- Node.js 24 or later (26 is the current LTS) and npm.
- Python 3.12 and `uv`.
- Google Chrome installed (the end-to-end tests use it).

## Install dependencies

- `npm install` at the repo root (installs the `frontend` workspace too).
- `uv sync` at the repo root (installs the backend and test packages into `.venv`).
- `npm run dev` also installs whatever is missing on the first run.

## Environment

No variables are required. Optional ones, with their defaults: `STATUS_DB` (`data/status.db`), `STATUS_CHECK_INTERVAL` (60 seconds), `STATUS_ACCOUNTABLE_PAGE_URL` (http://localhost:5173), `STATUS_ACCOUNTABLE_API_URL` (http://localhost:8765/api/meta), `STATUS_WEB_PORT` (5190), `STATUS_API_PORT` (8790). There are no secrets.

## Build

- Type check and bundle the page: `npm run build --workspace frontend`. It writes `frontend/dist/`, which is git-ignored.
- The backend has no build step.

## Verify the build

- The build command exits 0 and prints `built in`.
- `npm run dev` prints the page address. With Accountable stopped the page shows Accountable as down, and that is expected.

## Troubleshooting

- A port is in use: `npm run dev` fails on 5190 or 8790. Stop whatever holds it, or set `STATUS_WEB_PORT` and `STATUS_API_PORT`.
- The page shows Down for Accountable: start Accountable separately (`npm run dev` in `../accountable`).
- The first start takes a few seconds while the 90 days of sample history are written.
- The build warns that a chunk is larger than 500 kB. This is a warning only (the charting library is the bulk of it).
