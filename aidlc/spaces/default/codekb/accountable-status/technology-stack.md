# Technology Stack

| Area | Technology | Version (manifest) |
|---|---|---|
| Backend language | Python | >=3.12,<3.13 |
| Python tooling | uv, `uv_build` | `uv_build>=0.9,<0.10` |
| Web framework | FastAPI, uvicorn | >=0.168.4, >=0.58.0 |
| Data access | SQLAlchemy Core, SQLite (WAL) | >=2.1.10 |
| HTTP client | httpx | >=0.29.0 |
| Frontend | TypeScript, React, Vite | ^7.1.2, ^19.3.1, ^8.4.5 |
| Charts | recharts | ^3.11.3 |
| Fonts | fontsource Instrument Sans, JetBrains Mono, Instrument Serif | ^5.3.1 |
| Runtime | Node | >=24 (`package.json` engines) |
| Tests | pytest, Vitest + Testing Library + jsdom, Playwright (installed Chrome) | >=9.2.0, ^5.1.2, ^1.66.1 |

Ports: page 5190, backend 8790 (Accountable: 5173, 8765, referenced only). Brand fonts/colors per the `brand` skill. Source: `pyproject.toml`, `package.json`, `frontend/package.json`, `docs/TECH_STACK.md`. Dependency use is in `dependencies.md`.
