const dateTime = new Intl.DateTimeFormat("en-GB", {
  day: "numeric",
  month: "short",
  year: "numeric",
  hour: "2-digit",
  minute: "2-digit",
  timeZone: "UTC",
});

/** "21 Dec 2026, 14:05 UTC" from an ISO time. */
export function formatTime(iso: string): string {
  return `${dateTime.format(new Date(iso))} UTC`;
}

const dayLabel = new Intl.DateTimeFormat("en-GB", { day: "numeric", month: "short", year: "numeric", timeZone: "UTC" });

export function formatDay(isoDate: string): string {
  return dayLabel.format(new Date(`${isoDate}T00:00:00Z`));
}

export function describeUptime(uptime: number | null): string {
  return uptime === null ? "no checks" : `${uptime.toFixed(2)}% up`;
}
