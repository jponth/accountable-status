import react from "@vitejs/plugin-react";
import { defineConfig } from "vitest/config";

// Status runs on 5190 (page) and 8790 (backend). The end-to-end tests set other ports.
const webPort = Number(process.env.STATUS_WEB_PORT ?? 5190);
const apiPort = Number(process.env.STATUS_API_PORT ?? 8790);

export default defineConfig({
  plugins: [react()],
  server: {
    host: "127.0.0.1",
    port: webPort,
    strictPort: true,
    cors: false,
    proxy: { "/api": `http://127.0.0.1:${apiPort}` },
  },
  test: {
    environment: "jsdom",
    globals: true,
    include: ["src/**/*.test.{ts,tsx}"],
    setupFiles: ["src/test-setup.ts"],
    restoreMocks: true,
    allowOnly: false,
  },
});
