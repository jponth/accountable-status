# Code Generation Plan: open an incident on the first failed check, thresholds set by environment variables

## Summary

- Builds: an incident opens on the first failed check and closes on the first good check by default, and both numbers can be set with the environment variables `STATUS_OPEN_AFTER` and `STATUS_CLOSE_AFTER`
- Touches: `backend/status/incidents.py`, `backend/status/api.py` (startup check), `backend/status/sample.py`, `backend/tests/conftest.py`, `backend/tests/test_incidents.py`, `backend/tests/test_runner.py` (new), `scripts/test-servers.mjs`, `e2e/status.spec.ts`
- Tests: about 9 changed or new backend tests and 1 renamed end-to-end test, plus the existing suite kept green

## Background

The request: "when the Accountable app was down, it did not open a new incident."

What the database shows (read only, nothing changed): the last outage had two failed checks in a row (17:39 and 17:40 UTC on 2026-12-21). The page showed Down after the first one. The rule in `backend/status/incidents.py` (`OPEN_AFTER = 3`) needs three failed checks in a row, so no incident opened.

What the person decided:
- Open an incident on the first failed check (answer to the question at the start of this stage).
- `OPEN_AFTER` and `CLOSE_AFTER` stop being constants in the code. If the environment variables are set they are used, otherwise both default to 1 (change requested at plan approval). So by default an incident also closes on the first good check, where before it needed two.

The incident's start time stays the time of the first failed check, and its end time the time of the check that closes it, as before.

Out of scope, on purpose:
- Incidents already in the database are not recomputed, so the 17:39 outage stays without one.
- The unguarded service-list query in `check_all` (`backend/status/runner.py`, finding R-01 from the first build) is left alone.
- The page, the API responses and the database tables do not change.

## Steps

- [x] **Step 1: Verify the existing test runner and record the commands.** Backend: `uv run --no-sync pytest backend/tests/test_incidents.py backend/tests/test_runner.py backend/tests/test_sample.py backend/tests/test_api.py`. End to end: `npx playwright test e2e/status.spec.ts`. Both are in `unit-test-instructions.md`. No new configuration is needed.
- [x] **Step 2: Business logic, implement the settings.** In `backend/status/incidents.py` remove the constants `OPEN_AFTER = 3` and `CLOSE_AFTER = 2`. Add `open_after()` and `close_after()` in the style of `interval_seconds()` in `backend/status/runner.py`: read `STATUS_OPEN_AFTER` or `STATUS_CLOSE_AFTER` each time, return 1 when the variable is not set, return the whole number when it is, and raise `RuntimeError` naming the variable when it is not a whole number of at least 1 (for example `abc`, `0`, `-2`, `1.5`, empty). `decide`, `update_incidents` and `derive_incidents` call the two functions instead of the constants. Update the module docstring and comments ("one failed check opens an incident, one good check closes it; STATUS_OPEN_AFTER and STATUS_CLOSE_AFTER change the numbers"). Fixes the reported bug.
- [x] **Step 3: Business logic, check a wrong value at startup.** In `backend/status/api.py` the lifespan already reads the check interval when the app starts, so a wrong value stops the app with a clear message. Call `open_after()` and `close_after()` at the same place, so a wrong `STATUS_OPEN_AFTER` or `STATUS_CLOSE_AFTER` stops the app at startup too, instead of failing quietly inside every check.
- [x] **Step 4: Business logic, write and run tests.** Edit `backend/tests/test_incidents.py`:
  - one failed check opens an incident at that check's time, with the default settings ("ud" pattern). This is the targeted regression for the bug.
  - a run of failures ("uddd") opens exactly one incident, at the first failure.
  - one good check closes the open incident at that check, with the default settings ("ddu").
  - with `STATUS_OPEN_AFTER=3`, two failures open nothing and the third opens it at the first failure. This keeps the old behavior reachable.
  - with `STATUS_CLOSE_AFTER=2`, one good check keeps it open and two close it at the first good check. This replaces the two tests that assumed the old numbers.
  - a wrong value (`abc`, `0`, `-2`, `1.5`) for either variable raises `RuntimeError` that names the variable.
  - `test_derive_incidents_applies_the_same_rules_to_a_series` expects the new default results for the series "uuddduuudu".
  Set the variables with pytest's `monkeypatch`. In `backend/tests/conftest.py` add a fixture that applies to every test and removes both variables first, so the person's own shell settings cannot change a result. Run the incident tests.
- [x] **Step 5: Check loop, add one integration regression.** The failure happens on the real path (a failed check recorded, then the rule applied), which no test covers. Add `backend/tests/test_runner.py` with one test that calls `check_all(engine, now)` once against an address nothing answers on and asserts one open incident exists after that single call. It uses the `engine` fixture from `backend/tests/conftest.py`, replaces the service's address with an unused local port, and needs no network. Run it.
- [x] **Step 6: Startup check test.** If the existing API tests can start the app with its startup code, add one test that a wrong `STATUS_OPEN_AFTER` stops startup with a message naming the variable. If they cannot without starting the check loop, test `open_after()` directly in Step 4 only and say so in the code summary.
- [x] **Step 7: Data model and sample data, implement.** In `backend/status/sample.py`, amber days (`AMBER_DAYS`) currently hold 5 to 9 isolated one-minute failures, and `SINGLE_MISS_DAYS` hold one. With the new defaults every isolated failure would be an incident, flooding the list with about 75 one-minute entries. Keep each amber day's total of 5 to 9 failed minutes, but group them into 2 or 3 short runs (a run is consecutive minutes), so the day stays amber and the sample shows a handful of short incidents. Update the comment that says isolated failures never open an incident. Single-miss days stay one failed check, which now shows as a one-minute incident, as the new rule intends. No table or column changes.
- [x] **Step 8: Data model and sample data, run tests.** Run `backend/tests/test_sample.py`. It asserts 90 bars, all three colors and at least 3 closed incidents with none open; adjust only if the new grouping makes an assertion wrong, and never loosen it to pass.
- [x] **Step 9: Frontend behavior and end to end, update.** In `e2e/status.spec.ts` rename `three failed checks open an incident (FR4.1)` to `a failed check opens an incident` and `two good checks close it again (FR4.2)` to `a good check closes it again`, and adjust their wording. In `scripts/test-servers.mjs` pin `STATUS_OPEN_AFTER` and `STATUS_CLOSE_AFTER` to 1 next to the existing `STATUS_CHECK_INTERVAL`, so the end-to-end run does not depend on the person's shell. Check that the first test (`incident-row` count at least 3) still holds with the new sample data. No page code changes.
- [x] **Step 10: Run everything.** Run `npm test` (page tests, backend tests, end to end tests). All must pass, with the existing suite green.
- [x] **Step 11: Documentation and traceability.** `code-summary.md` records the change, the two new environment variables with their defaults and what a wrong value does, the tests run, and the out-of-scope items above. `traceability.json` is produced by the traceability tool. No README or docs change: neither mentions the incident numbers or the other `STATUS_` settings.

## Test plan (Minimal strategy, bugfix floor, test-after)

- 1 targeted regression at the narrowest level that reproduces the bug (Step 4, one failed check opens an incident).
- 1 integration regression through `check_all` (Step 5), because the real path was never tested.
- 5 more incident tests for the close rule, the two settings, wrong values and the series rule (Step 4), 1 startup test (Step 6, if it can run), 1 renamed pair of end-to-end tests (Step 9).
- The existing backend, page and end-to-end suites stay green (Step 10). No coverage floor applies to this scope, so none is set or changed.

## Testing Contract

```json
{
  "version": 1,
  "methodology": "test-after",
  "source": "org",
  "ordering": "implement each applicable testable layer, then write and run that layer's tests.",
  "scope": "bugfix",
  "test_strategy": "minimal",
  "project_type": "brownfield",
  "applicable_notes": [
    {
      "layer": "org",
      "text": "We treat tests as a first-class deliverable in every Bolt. The specific\nmethodology (TDD, BDD, ATDD, or classic test-after) is affirmed at\npractices-discovery and recorded in `team.md` under this heading with explicit\n`Methodology` and `Ordering` fields; Code Generation resolves those fields\nindependently from coverage, tooling, and scope notes.\n\nWhen no posture has been affirmed, our default per scope is:\n- **Methodology**: test-after\n- **Ordering**: implement each applicable testable layer, then write and run\n  that layer's tests.\n- `mvp`, `enterprise`, `feature`, `infra` add an 80% line-coverage\n  floor and CI execution before merge.\n- `bugfix`, `security-patch` add a targeted regression for the specific\n  bug/vulnerability and require the existing suite to remain green.\n- `express` uses the Minimal strategy: requirement-driven unit tests (one per\n  requirement, with a happy-path floor per component); existing tests remain\n  green.\n- `poc`, `refactor`, `workshop`, `classic` add no extra new-test floor and require the\n  existing suite to remain green.\n\nThe active `Test Strategy` still applies in every scope and determines test\nvolume/types. Scope floors are additive; they never reduce or replace the\nselected strategy.\n\nBuild and Test verifies defined coverage floors and affirmed quality targets;\nthey may not be weakened to make a step pass.\n\nAffirm a stricter posture in `team.md` if the team commits to one."
    }
  ],
  "obligations": {
    "strategy": "minimal",
    "strategy_volume": [
      "One verifiable test per requirement at the narrowest effective level.",
      "At least one happy-path unit test per component.",
      "Unit tests are the default; a bugfix/security scope floor may require an integration or E2E regression when that is the narrowest level that reproduces the defect."
    ],
    "scope_floor": [
      "Include a targeted regression for the bug or vulnerability.",
      "Keep the existing test suite green."
    ],
    "combination_rule": "Apply every selected-strategy obligation and every scope-floor obligation; neither replaces the other, and a targeted scope regression may add the narrowest necessary test type beyond the strategy default."
  },
  "plan_profile": {
    "methodology": "test-after",
    "runner_step": "Verify the existing test runner/configuration and record the exact unit-scoped command.",
    "runner_ready_before_first_test": true,
    "testable_layers": [
      "Data model / database behavior",
      "Repository / data access",
      "Business logic",
      "API / endpoint",
      "Frontend behavior"
    ],
    "steps": [
      "Project structure and production configuration skeleton.",
      "Verify the existing test runner/configuration and record the exact unit-scoped command.",
      "Data model / database behavior - implement.",
      "Data model / database behavior - write and run its tests after implementation.",
      "Repository / data access - implement.",
      "Repository / data access - write and run its tests after implementation.",
      "Business logic - implement.",
      "Business logic - write and run its tests after implementation.",
      "API / endpoint - implement.",
      "API / endpoint - write and run its tests after implementation.",
      "Frontend behavior - implement.",
      "Frontend behavior - write and run its tests after implementation.",
      "Environment/build configuration.",
      "Documentation and traceability."
    ]
  },
  "input_sha256": "sha256:1a2acef8d1bf61e7b2941866d3aff9e24b4426a1a0fca2de857e95e676753b6a",
  "contract_sha256": "sha256:8f12f074fd574e7586cf3515ac7ab8995a5e02dbd3d9a466e5849fab3dd56743"
}
```
