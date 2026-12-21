# Dependencies

## External
- Python runtime: fastapi, httpx, sqlalchemy, uvicorn; dev: pytest, httpx (`pyproject.toml`, locked in `uv.lock`).
- Page: react, react-dom, recharts, fontsource packages; dev: vite, @vitejs/plugin-react, typescript, vitest, jsdom, Testing Library (`frontend/package.json`, workspace of root `package.json`).
- Root dev: @playwright/test, @types/node.
- External service at runtime: Accountable at `http://localhost:5173` and `http://localhost:8765/api/meta` (default addresses, stored in `service_address` on first start only).
- Browser for e2e: installed Google Chrome (`playwright.config.ts`).

## Internal (Python imports)
```
main -> api -> {db, runner, sample, stats}
runner -> {checker, db, incidents}
checker -> db
incidents -> db
sample -> {db, incidents}
stats -> db
cli -> {db, sample}
```
Frontend: `main.tsx` -> `App` -> {`api`, `components`} -> {`format`, `types`}.
Security advisories were not checked (no network/scan run).
