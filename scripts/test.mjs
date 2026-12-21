// npm test: Vitest, pytest, then Playwright. Fails if any of them fails.

import { spawnSync } from "node:child_process";

import { ROOT, setup } from "./lib.mjs";

setup();

const onWindows = process.platform === "win32";
const steps = [
  ["Page tests (Vitest)", "npm", ["run", "test", "--workspace", "frontend"]],
  ["Backend tests (pytest)", "uv", ["run", "--no-sync", "pytest", "backend/tests"]],
  ["End-to-end tests (Playwright)", "npx", ["playwright", "test"]],
];

const failed = [];
for (const [name, command, args] of steps) {
  console.log(`\n== ${name}`);
  const result = spawnSync(command, args, { cwd: ROOT, stdio: "inherit", shell: onWindows });
  if (result.error) {
    console.error(`Could not run ${command}: ${result.error.message}`);
    failed.push(name);
  } else if (result.status !== 0) {
    failed.push(name);
  }
}

if (failed.length > 0) {
  console.error(`\nFailed: ${failed.join(", ")}`);
  process.exit(1);
}
console.log("\nAll tests passed.");
