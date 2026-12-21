export type DayColor = "green" | "amber" | "red" | "grey";

export interface Day {
  date: string;
  checks: number;
  uptime: number | null;
  color: DayColor;
}

export interface HourPoint {
  hour: string;
  response_ms: number | null;
}

export interface ServiceStatus {
  id: number;
  slug: string;
  name: string;
  state: "up" | "down" | "unknown";
  last_checked_at: string | null;
  days: Day[];
  hours: HourPoint[];
}

export interface Incident {
  id: number;
  service_id: number;
  service_name: string;
  opened_at: string;
  closed_at: string | null;
}

export interface StatusResponse {
  generated_at: string;
  services: ServiceStatus[];
  incidents: Incident[];
}
