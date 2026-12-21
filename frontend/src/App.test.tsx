import { render, screen, within } from "@testing-library/react";
import { vi } from "vitest";

import App from "./App";
import { DayBars, IncidentList } from "./components";
import type { Day, Incident, StatusResponse } from "./types";

// The recharts container measures its parent, which jsdom cannot do.
class FakeResizeObserver {
  observe() {}
  unobserve() {}
  disconnect() {}
}
vi.stubGlobal("ResizeObserver", FakeResizeObserver);

const days = (colors: Day["color"][]): Day[] =>
  colors.map((color, n) => ({
    date: new Date(Date.UTC(2026, 2, 18 + n)).toISOString().slice(0, 10),
    checks: color === "grey" ? 0 : 1440,
    uptime: color === "grey" ? null : 99.95,
    color,
  }));

const incidents: Incident[] = [
  { id: 2, service_id: 1, service_name: "Accountable", opened_at: "2026-06-10T08:00:00Z", closed_at: null },
  { id: 1, service_id: 1, service_name: "Accountable", opened_at: "2026-06-01T09:00:00Z", closed_at: "2026-06-01T09:40:00Z" },
];

const sample: StatusResponse = {
  generated_at: "2026-06-15T10:00:00Z",
  services: [
    {
      id: 1,
      slug: "accountable",
      name: "Accountable",
      state: "up",
      last_checked_at: "2026-06-15T09:59:00Z",
      days: days(Array.from({ length: 90 }, (_, n) => (n % 3 === 0 ? "amber" : "green"))),
      hours: [{ hour: "2026-06-15T09:00:00Z", response_ms: 120 }],
    },
  ],
  incidents,
};

test("each uptime band gets its own bar color", () => {
  render(<DayBars days={days(["green", "amber", "red", "grey"])} />);
  const bars = screen.getAllByTestId("day-bar");
  expect(bars.map((b) => b.dataset.color)).toEqual(["green", "amber", "red", "grey"]);
  expect(bars.map((b) => b.className)).toEqual(["bar bar-green", "bar bar-amber", "bar bar-red", "bar bar-grey"]);
  expect(bars[1]).toHaveAttribute("title", "19 Mar 2026: 99.95% up");
  expect(bars[3]).toHaveAttribute("title", "21 Mar 2026: no checks");
});

test("the incident list shows an open and a closed incident, newest first", () => {
  render(<IncidentList incidents={incidents} />);
  const rows = screen.getAllByTestId("incident-row");
  expect(rows).toHaveLength(2);
  expect(within(rows[0]).getByText("Open")).toBeInTheDocument();
  expect(within(rows[1]).getByText("Closed")).toBeInTheDocument();
  expect(rows[1]).toHaveTextContent("1 Jun 2026, 09:40 UTC");
});

test("the incident list says so when there are none", () => {
  render(<IncidentList incidents={[]} />);
  expect(screen.getByTestId("no-incidents")).toBeInTheDocument();
});

test("the page renders a service, its 90 bars, its chart and its incidents from a sample response", async () => {
  vi.stubGlobal("fetch", vi.fn().mockResolvedValue({ ok: true, status: 200, json: async () => sample }));
  render(<App />);
  expect(await screen.findByRole("heading", { name: "Accountable" })).toBeInTheDocument();
  expect(screen.getByTestId("service-state")).toHaveTextContent("Up");
  expect(screen.getAllByTestId("day-bar")).toHaveLength(90);
  expect(screen.getByTestId("response-chart")).toBeInTheDocument();
  expect(screen.getAllByTestId("incident-row")).toHaveLength(2);
});

test("the page shows a plain message when the status service does not answer", async () => {
  vi.stubGlobal("fetch", vi.fn().mockResolvedValue({ ok: false, status: 503, json: async () => ({}) }));
  render(<App />);
  expect(await screen.findByTestId("load-error")).toHaveTextContent("The status service returned an error (503).");
});
