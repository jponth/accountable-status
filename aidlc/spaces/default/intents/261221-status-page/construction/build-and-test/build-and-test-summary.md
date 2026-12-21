# Build and Test Summary: Accountable Status

Built from `code-generation-plan.md`, tested with the commands in `unit-test-instructions.md`, and described in `code-summary.md` (all in `construction/code-generation/`).

## Status

- Build: success. Tests: 19 backend, 5 frontend and 3 end-to-end all passed.
- Test types: unit tests (pytest, Vitest) and end-to-end tests (Playwright in Chrome). Minimal strategy, so no integration, performance or security instruction files were written.
- Coverage: no floor applies (poc), and none was measured.

## Target Verification Matrix

| Target ID | Source | Expected | Actual | Evidence | Owning Stage | Verdict |
|---|---|---|---|---|---|---|
| T1 (NFR4) | requirements.md NFR4 | `npm test` runs every test and fails if any fails | Exit 0, all layers ran | `test-results.md` | build-and-test | Met |
| T2 (NFR3) | requirements.md NFR3 | First load shows 90 days, chart and incidents | Shown in Chrome | `e2e/status.spec.ts` | build-and-test | Met |
| T3 (NFR2) | requirements.md NFR2 | Page on 5190, backend on 8790 | Defaults match | `frontend/vite.config.ts`, `scripts/dev.mjs` | build-and-test | Met |
| T4 (CI) | Testing Contract | Tests run in CI before merge | Not applicable: the plan runs no CI Pipeline | n/a | n/a | N/A |
| T5 (coverage floor) | Testing Contract | No floor in poc | None set | n/a | n/a | N/A |

## Readiness

- Build-ready: yes.
- Test-ready: yes.
- Deployment-ready: not assessed. This plan has no deployment stage, and the page is meant to run on this computer.

## Known limitations

- Dark mode was not viewed. It follows the browser's color setting.
- Only macOS was run. The Windows and Linux branches of the scripts are untested.
- A from-scratch `npm run dev` (nothing installed yet) and the interactive `npm run seed` were not run.
- Five open review findings from Code Generation remain, listed in `cross-unit-traceability.md`.
- Accountable is started separately. With it stopped the page shows it as down.
