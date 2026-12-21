# Cross-Unit Traceability: incident fix

Verdict: pass. Source: `aidlc engine sensor-traceability --stage build-and-test`.

This plan skips Requirements Analysis, so the only traced ID is `BUG1`, the person's report ("when the Accountable app was down, it did not open a new incident"). There is one piece of work and no Units.

| ID | Covered | Built in | Tests |
|---|---|---|---|
| BUG1 | Yes | `backend/status/incidents.py` (Code Generation) | `backend/tests/test_incidents.py`, `backend/tests/test_runner.py`, `e2e/status.spec.ts` |

Uncovered elements: none.

## Open findings from the Code Generation review

Approved as accepted risk at that gate. All minor.

- R-01: the two settings are checked at startup but read again on every check, so a changed environment during a run would make every check fail and log an error. A process environment does not normally change while it runs.
- R-02: no test runs a setting above 1 through `check_all`. The incident tests cover that rule directly.
- R-03: the sample history assumes the default settings, and this is not written in the README or the seed instructions.

## Not part of this fix

- The service-list query at the top of `check_all` (`backend/status/runner.py`) is outside its error handling, so if it fails the check loop ends silently (finding R-01 from the first build).
