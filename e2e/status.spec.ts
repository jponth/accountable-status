import { expect, test } from "@playwright/test";

// The tests run in order against one app: first load, then Accountable stops, then it comes back.
test.describe.configure({ mode: "serial" });

const control = (action: "up" | "down") => fetch(`http://127.0.0.1:${process.env.E2E_CONTROL_PORT}/${action}`);

test.afterAll(async () => {
  await control("up");
});

test("first load shows Accountable with 90 bars, the chart and past incidents (NFR3, FR3, FR5)", async ({ page }) => {
  await page.goto("/");
  await expect(page.getByRole("heading", { name: "Accountable", exact: true })).toBeVisible();
  await expect(page.getByTestId("service-state")).toHaveText("Up");
  await expect(page.getByTestId("day-bar")).toHaveCount(90);
  await expect(page.getByTestId("response-chart").locator("svg.recharts-surface")).toBeVisible();
  expect(await page.getByTestId("incident-row").count()).toBeGreaterThanOrEqual(3);
  await expect(page.locator('[data-testid="incident-row"][data-open="true"]')).toHaveCount(0);
});

test("three failed checks open an incident (FR4.1)", async ({ page }) => {
  await control("down");
  await expect(async () => {
    await page.goto("/");
    await expect(page.getByTestId("day-bar")).toHaveCount(90); // the data has loaded
    await expect(page.locator('[data-testid="incident-row"][data-open="true"]')).toHaveCount(1, { timeout: 1000 });
  }).toPass({ timeout: 30_000, intervals: [1000] });
  await expect(page.getByTestId("service-state")).toHaveText("Down");
});

test("two good checks close it again (FR4.2)", async ({ page }) => {
  await control("up");
  await expect(async () => {
    await page.goto("/");
    await expect(page.getByTestId("day-bar")).toHaveCount(90); // the data has loaded
    await expect(page.locator('[data-testid="incident-row"][data-open="true"]')).toHaveCount(0, { timeout: 1000 });
  }).toPass({ timeout: 30_000, intervals: [1000] });
  await expect(page.getByTestId("service-state")).toHaveText("Up");
});
