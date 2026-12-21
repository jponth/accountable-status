# Test Results: Accountable Status

Run on 2026-12-21 on macOS from the repo root. Commands come from `unit-test-instructions.md` and `build-instructions.md`.

## Build

| Command | Exit | Result |
|---|---|---|
| `npm run build --workspace frontend` | 0 | Type check and bundle succeeded. One warning: a chunk over 500 kB. `frontend/dist` was removed afterwards. |

## Tests

| Command | Exit | Total | Passed | Failed | Skipped |
|---|---|---|---|---|---|
| `uv run pytest backend/tests` | 0 | 19 | 19 | 0 | 0 |
| `npm run test --workspace frontend` | 0 | 5 | 5 | 0 | 0 |
| `npm test` (pytest, Vitest, then Playwright) | 0 | 3 end-to-end tests ran after the 24 unit tests | 3 | 0 | 0 |

The end-to-end tests ran in the installed Google Chrome, a real browser engine, on test ports with a stub Accountable and a database of their own. The pytest and Vitest tests ran in Node (Vitest in jsdom), so they are unit evidence and not browser evidence.

## Failures

None.

## Coverage

No coverage floor applies to this scope (poc), and no threshold is set in the test configuration. No coverage figure was produced.

## Target Verification Matrix

| Target ID | Source | Expected | Actual | Evidence | Owning Stage | Verdict |
|---|---|---|---|---|---|---|
| T1 (NFR4) | requirements.md NFR4 | `npm test` runs every test and exits non-zero on any failure | Exit 0, all three layers ran | `npm test` output "All tests passed." | build-and-test | Met |
| T2 (NFR3) | requirements.md NFR3 | First load of a seeded database shows 90 days, the chart and incidents | Shown in the first end-to-end test | `e2e/status.spec.ts` in Chrome, passed | build-and-test | Met |
| T3 (NFR2) | requirements.md NFR2 | Page on 5190, backend on 8790 | Defaults are 5190 and 8790 | `frontend/vite.config.ts`, `scripts/dev.mjs`; developer also saw `/api/status` answer through 5190 | build-and-test | Met |
| T4 (CI) | Testing Contract "run the selected tests in CI before merge" | n/a | n/a | The plan runs no CI Pipeline | n/a | N/A |
| T5 (coverage floor) | Testing Contract, poc scope | No floor | No floor set | `unit-test-instructions.md` | n/a | N/A |

## Loop-Back Log

None.
