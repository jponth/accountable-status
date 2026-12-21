# Build and Test Summary: incident fix

Built from `code-generation-plan.md`, tested with the commands in `unit-test-instructions.md`, and described in `code-summary.md` (all in `construction/code-generation/`).

## Status

- Build: success. Tests: 5 page, 33 backend and 3 end-to-end all passed.
- Test types: unit tests (pytest, Vitest), one integration test through the check loop (pytest) and end-to-end tests (Playwright in Chrome). Minimal strategy, so no extra integration, performance or security instruction files were written.
- Coverage: no floor applies (bugfix scope, Minimal strategy), and none was measured.

## Target Verification Matrix

| Target ID | Source | Expected | Actual | Evidence | Owning Stage | Verdict |
|---|---|---|---|---|---|---|
| T1 (BUG1) | person's report; Code Generation Background | One failed check opens an incident | Opens at that check's time, with the default settings | `backend/tests/test_incidents.py`, `backend/tests/test_runner.py`, `e2e/status.spec.ts` (a failed check opens an incident), `test-results.md` | build-and-test | Met |
| T2 | Testing Contract (bugfix floor) | A targeted regression exists and the existing suite stays green | Regression added; 5 page, 33 backend, 3 end-to-end passed | `test-results.md` | build-and-test | Met |
| T3 | person's request at plan approval | Both numbers read from `STATUS_OPEN_AFTER` and `STATUS_CLOSE_AFTER`, default 1, wrong value refused | Behaves as asked in the tests | `backend/tests/test_incidents.py`, `backend/tests/test_api.py` | build-and-test | Met |
| T4 (CI) | Testing Contract | Tests run in CI before merge | Not applicable: the plan runs no CI Pipeline | n/a | n/a | N/A |
| T5 (coverage floor) | Testing Contract | No floor in bugfix | None set | n/a | n/a | N/A |

The browser check in T1 ran in a real browser (Chrome driven by Playwright), against stub servers and not the real Accountable.

## Readiness

- Build-ready: yes.
- Test-ready: yes.
- Deployment-ready: not assessed. This plan has no deployment stage, and the app runs on this computer. To use the fix, restart the backend (`npm run dev`).

## Known limitations

- The live app was not run against a real stopped Accountable. The end-to-end tests use stub servers.
- The 17:39 UTC outage on 2026-12-21 stays without an incident, and sample data seeded earlier keeps its old incidents until `npm run seed` is run again (it asks first).
- Closing now needs one good check by default, so a single good check in the middle of an outage closes the incident and the next failed check opens a new one. Set `STATUS_CLOSE_AFTER=2` to avoid that.
- Three minor review findings from Code Generation remain open (R-01 to R-03, listed in `cross-unit-traceability.md`), and the unguarded service-list query in the check loop is unchanged.
