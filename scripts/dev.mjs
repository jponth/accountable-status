// npm run dev: fetch what is missing, start the backend and the page together, then print the address.
// Accountable itself is not started here. With it stopped, checks record it as down.

import path from "node:path";

import { ROOT, setup, start, waitUntilReady } from "./lib.mjs";

const webPort = Number(process.env.STATUS_WEB_PORT ?? 5190);
const apiPort = Number(process.env.STATUS_API_PORT ?? 8790);
const READY_TIMEOUT_MS = 90_000;

setup();

const env = { ...process.env, STATUS_WEB_PORT: String(webPort), STATUS_API_PORT: String(apiPort) };
const vite = path.join(ROOT, "node_modules", "vite", "bin", "vite.js");

const backend = start(
  "uv",
  ["run", "--no-sync", "uvicorn", "status.main:app", "--host", "127.0.0.1", "--port", String(apiPort), "--log-level", "warning"],
  { env },
);
const frontend = start(process.execPath, [vite, path.join(ROOT, "frontend"), "--logLevel", "warn"], { env });

let running = true;
function stopAll(code) {
  running = false;
  backend.kill("SIGTERM");
  frontend.kill("SIGTERM");
  process.exitCode = code;
}
for (const child of [backend, frontend]) {
  child.on("error", (error) => {
    console.error(`Could not start a server: ${error.message}`);
    stopAll(1);
  });
  child.on("exit", (code) => {
    if (running) {
      console.error("A server stopped, so Accountable Status is stopping too.");
      stopAll(code || 1);
    }
  });
}
for (const signal of ["SIGINT", "SIGTERM"]) {
  process.on(signal, () => stopAll(0));
}

const addresses = [`http://127.0.0.1:${apiPort}/api/status`, `http://127.0.0.1:${webPort}/`];
if (await waitUntilReady(addresses, () => running, READY_TIMEOUT_MS)) {
  console.log(`\nAccountable Status is running at http://localhost:${webPort}`);
  console.log("Keep this window open while you use it. Press Ctrl+C to stop.\n");
} else if (running) {
  console.error("Accountable Status did not start in time.");
  stopAll(1);
}
