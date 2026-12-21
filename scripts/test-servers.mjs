// Started by Playwright. Runs a stub Accountable, the status backend on its own database,
// and the page, all on test ports (never 5173, 8765, 5190 or 8790). Prints READY when all answer.
// Stops only the processes it started.

import fs from "node:fs";
import http from "node:http";
import path from "node:path";

import { ROOT, start, waitUntilReady } from "./lib.mjs";

const ports = {
  stubPage: Number(process.env.E2E_STUB_PAGE_PORT),
  stubApi: Number(process.env.E2E_STUB_API_PORT),
  control: Number(process.env.E2E_CONTROL_PORT),
  api: Number(process.env.E2E_API_PORT),
  web: Number(process.env.E2E_WEB_PORT),
};
for (const [name, value] of Object.entries(ports)) {
  if (!Number.isInteger(value) || value <= 0) {
    console.error(`The end-to-end test port ${name} is not set. Run the tests through playwright.config.ts.`);
    process.exit(1);
  }
}

// A database of its own, inside the project and never data/status.db.
const dbDir = path.join(ROOT, "test-results", "e2e-db");
fs.rmSync(dbDir, { recursive: true, force: true });
fs.mkdirSync(dbDir, { recursive: true });

// The stub Accountable. "Down" means it stops listening, so a check gets no answer at all.
// The API address answers 401, like the real one with nobody signed in.
function makeStub(port, status) {
  const server = http.createServer((_req, res) => {
    res.writeHead(status, { "Content-Length": "0" });
    res.end();
  });
  return {
    up: () => new Promise((resolve, reject) => {
      server.once("error", reject);
      server.listen(port, "127.0.0.1", resolve);
    }),
    down: () => new Promise((resolve) => {
      if (!server.listening) return resolve();
      server.close(() => resolve());
      server.closeAllConnections();
    }),
  };
}
const stubs = [makeStub(ports.stubPage, 200), makeStub(ports.stubApi, 401)];
await Promise.all(stubs.map((s) => s.up()));

const control = http.createServer(async (req, res) => {
  try {
    if (req.url === "/up") await Promise.all(stubs.map((s) => s.up().catch(() => {})));
    else if (req.url === "/down") await Promise.all(stubs.map((s) => s.down()));
    else {
      res.writeHead(404).end();
      return;
    }
    res.writeHead(200).end("ok");
  } catch (error) {
    res.writeHead(500).end(String(error));
  }
});
await new Promise((resolve) => control.listen(ports.control, "127.0.0.1", resolve));

const env = {
  ...process.env,
  STATUS_DB: path.join(dbDir, "status.db"),
  STATUS_CHECK_INTERVAL: "1",
  STATUS_OPEN_AFTER: "1",
  STATUS_CLOSE_AFTER: "1",
  STATUS_ACCOUNTABLE_PAGE_URL: `http://127.0.0.1:${ports.stubPage}/`,
  STATUS_ACCOUNTABLE_API_URL: `http://127.0.0.1:${ports.stubApi}/api/meta`,
  STATUS_WEB_PORT: String(ports.web),
  STATUS_API_PORT: String(ports.api),
};
const vite = path.join(ROOT, "node_modules", "vite", "bin", "vite.js");
const children = [
  start(
    "uv",
    ["run", "--no-sync", "uvicorn", "status.main:app", "--host", "127.0.0.1", "--port", String(ports.api), "--log-level", "warning"],
    { env },
  ),
  start(process.execPath, [vite, path.join(ROOT, "frontend"), "--logLevel", "warn"], { env }),
];

let stopping = false;
async function stopAll(code) {
  if (stopping) return;
  stopping = true;
  for (const child of children) child.kill("SIGTERM");
  await Promise.all(stubs.map((s) => s.down()));
  control.close();
  process.exit(code);
}
for (const child of children) {
  child.on("exit", (code) => {
    if (!stopping) {
      console.error("A test server stopped early.");
      void stopAll(code || 1);
    }
  });
}
for (const signal of ["SIGINT", "SIGTERM"]) process.on(signal, () => void stopAll(0));

// First start fills 130,000 sample checks, so allow time.
const ready = await waitUntilReady(
  [`http://127.0.0.1:${ports.api}/api/status`, `http://127.0.0.1:${ports.web}/`],
  () => !stopping,
  120_000,
);
if (ready) console.log("READY");
else {
  console.error("The test servers did not start in time.");
  await stopAll(1);
}
