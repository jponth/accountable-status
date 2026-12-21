# API Documentation

## Inbound: backend (127.0.0.1:8790; proxied by the page server at 5190)
### GET /api/status
Defined in `backend/status/api.py` (`get_status`, `build_status`). Returns one JSON object, no parameters, no auth.
- `generated_at`: ISO time (`...Z`)
- `services[]`: `id`, `slug`, `name`, `state` (`up` | `down` | `unknown`, from the single newest check by `checked_at`), `last_checked_at`, `days[]` (90 entries: `date`, `checks`, `uptime` %, `color`), `hours[]` (168 entries: `hour`, `response_ms` or null)
- `incidents[]`: every incident row, newest `opened_at` first: `id`, `service_id`, `service_name`, `opened_at`, `closed_at` (null while open)
- Error: 503 `{"detail": "The status data could not be read"}` on a `SQLAlchemyError`.
No other routes. TypeScript mirror: `frontend/src/types.ts`.

## Outbound: checks of Accountable
`backend/status/checker.py` issues `GET` (no redirects, 10 s timeout) to each `service_address` row. Defaults (`backend/status/db.py`): page `http://localhost:5173`, API `http://localhost:8765/api/meta` (overridable via `STATUS_ACCOUNTABLE_PAGE_URL` / `STATUS_ACCOUNTABLE_API_URL`). The API answers 401 when nobody is signed in and that counts as up (`docs/TECH_STACK.md`).

## Command line and test control
- `python -m status.cli seed` (via `npm run seed`): prompts; only `yes` resets data to the sample history.
- E2E control server (`scripts/test-servers.mjs`): `GET /up`, `GET /down` on the control port start/stop the stub Accountable.

## Internal function contracts (incident path)
- `run_check(engine, service_id, now, timeout) -> CheckResult(up, response_ms)`; inserts a check row.
- `update_incidents(engine, service_id) -> None`; one transaction.
- `decide(is_open, newest_first) -> ("open"|"close", time) | None`.
- `check_all(engine, now)`; `run_forever(engine, interval)`.
