import { defineConfig } from "@playwright/test";

// Test ports. None of them is 5173, 8765, 5190 or 8790.
const ports = {
  E2E_STUB_PAGE_PORT: "18173",
  E2E_STUB_API_PORT: "18765",
  E2E_CONTROL_PORT: "18999",
  E2E_API_PORT: "18790",
  E2E_WEB_PORT: "15190",
};
// Set here so the test files, which run in worker processes, see the same values.
Object.assign(process.env, ports);

export default defineConfig({
  testDir: "e2e",
  testMatch: "*.spec.ts",
  workers: 1,
  fullyParallel: false,
  forbidOnly: true,
  retries: 0,
  timeout: 60_000,
  reporter: [["list"]],
  outputDir: "test-results/playwright",
  use: {
    // The installed Google Chrome.
    channel: "chrome",
    baseURL: `http://127.0.0.1:${ports.E2E_WEB_PORT}`,
    viewport: { width: 1280, height: 900 },
    launchOptions: { args: ["--disable-gpu"] },
    screenshot: "only-on-failure",
  },
  webServer: {
    command: "node scripts/test-servers.mjs",
    wait: { stdout: /READY/ },
    reuseExistingServer: false,
    timeout: 150_000,
  },
});
