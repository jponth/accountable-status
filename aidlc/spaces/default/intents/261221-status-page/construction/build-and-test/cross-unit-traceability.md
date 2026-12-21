# Cross-Unit Traceability: Accountable Status

Verdict: pass. There are no Units in this plan (poc scope), so every requirement is built by the single code-generation run. Source: `aidlc engine sensor-traceability --stage build-and-test`, which reports no uncovered ID. Inputs: `code-generation-plan.md`, `unit-test-instructions.md`, `code-summary.md`.

| ID | Owner | Target file | Covered |
|---|---|---|---|
| FR1.1 | code-generation | `backend/status/runner.py` | Yes |
| FR1.2 | code-generation | `backend/status/checker.py` | Yes |
| FR1.3 | code-generation | `backend/tests/test_checker.py` | Yes |
| FR1.4 | code-generation | `backend/status/db.py` | Yes |
| FR1.5 | code-generation | `backend/status/checker.py` | Yes |
| FR2.1 | code-generation | `backend/status/sample.py` | Yes |
| FR2.2 | code-generation | `backend/status/db.py` | Yes |
| FR3.1 | code-generation | `frontend/src/components.tsx` | Yes |
| FR3.2 | code-generation | `backend/tests/test_stats.py` | Yes |
| FR3.3 | code-generation | `backend/status/stats.py` | Yes |
| FR3.4 | code-generation | `frontend/src/App.test.tsx` | Yes |
| FR3.5 | code-generation | `frontend/src/styles.css` | Yes |
| FR4.1 | code-generation | `backend/tests/test_incidents.py` | Yes |
| FR4.2 | code-generation | `backend/status/incidents.py` | Yes |
| FR4.3 | code-generation | `backend/tests/test_api.py` | Yes |
| FR5.1 | code-generation | `backend/status/sample.py` | Yes |
| FR5.2 | code-generation | `backend/tests/test_sample.py` | Yes |
| FR5.3 | code-generation | `backend/status/cli.py` | Yes |
| NFR1 | code-generation | `pyproject.toml` | Yes |
| NFR2 | code-generation | `scripts/dev.mjs` | Yes |
| NFR3 | code-generation | `e2e/status.spec.ts` | Yes |
| NFR4 | code-generation | `scripts/test.mjs` | Yes |
| NFR5 | code-generation | not applicable: tests use a stub Accountable | N/A |

Uncovered elements: none.

Where behavior in a browser was checked: the first-load and incident open and close journeys ran in a real browser engine (Google Chrome, driven by Playwright). The page's unit tests ran in jsdom, a DOM emulator, so they are not browser evidence.

Open findings carried from Code Generation review, not fixed here: the check loop's service query is outside its error handling, some code paths have no tests (the loop's interval check, the 503 path, the seed command), the incident list has no 90-day limit, the page shows Down after one failed check while an incident needs three, and `npm run seed` does not say to stop the backend first.
