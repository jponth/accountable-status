// Helpers shared by the npm scripts.

import { spawn, spawnSync } from "node:child_process";
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

export const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const onWindows = process.platform === "win32";

/** Run a command to the end with its output shown. Exits this script with its code when it fails. */
export function runOrExit(command, args, options = {}) {
  const result = spawnSync(command, args, { cwd: ROOT, stdio: "inherit", shell: onWindows, ...options });
  if (result.error) {
    console.error(`Could not run ${command}: ${result.error.message}`);
    process.exit(1);
  }
  if (result.status !== 0) process.exit(result.status ?? 1);
}

/** Fetch what is missing on the first run: npm packages, Python packages. */
export function setup() {
  if (!fs.existsSync(path.join(ROOT, "node_modules"))) {
    console.log("First run: installing the page's packages.");
    runOrExit("npm", ["install"]);
  }
  if (!fs.existsSync(path.join(ROOT, ".venv"))) {
    console.log("First run: installing the backend's packages.");
    runOrExit("uv", ["sync"]);
  }
}

export function start(command, args, options = {}) {
  return spawn(command, args, { cwd: ROOT, stdio: "inherit", shell: false, ...options });
}

/** Resolve true when every address answers, false when `still` says to stop waiting or time runs out. */
export async function waitUntilReady(addresses, still, timeoutMs) {
  const deadline = Date.now() + timeoutMs;
  while (still() && Date.now() < deadline) {
    const answers = await Promise.all(
      addresses.map((url) =>
        fetch(url, { signal: AbortSignal.timeout(2000) }).then(
          () => true,
          () => false,
        ),
      ),
    );
    if (answers.every(Boolean)) return true;
    await new Promise((resolve) => setTimeout(resolve, 500));
  }
  return false;
}
