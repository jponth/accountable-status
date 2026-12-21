import { CartesianGrid, Line, LineChart, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";

import { describeUptime, formatDay, formatTime } from "./format";
import type { Day, HourPoint, Incident, ServiceStatus } from "./types";

export function DayBars({ days }: { days: Day[] }) {
  return (
    <div className="bars" data-testid="day-bars" role="img" aria-label="Uptime for each of the last 90 days">
      {days.map((day) => (
        <div
          key={day.date}
          className={`bar bar-${day.color}`}
          data-testid="day-bar"
          data-color={day.color}
          title={`${formatDay(day.date)}: ${describeUptime(day.uptime)}`}
        />
      ))}
    </div>
  );
}

const hourTick = new Intl.DateTimeFormat("en-GB", { day: "numeric", month: "short", timeZone: "UTC" });

export function ResponseChart({ hours }: { hours: HourPoint[] }) {
  const data = hours.map((point) => ({ hour: point.hour, ms: point.response_ms }));
  return (
    <div className="chart" data-testid="response-chart">
      <ResponsiveContainer width="100%" height={200}>
        <LineChart data={data} margin={{ top: 8, right: 8, bottom: 0, left: 0 }}>
          <CartesianGrid vertical={false} stroke="var(--grid)" />
          <XAxis
            dataKey="hour"
            tickFormatter={(value: string) => hourTick.format(new Date(value))}
            interval={23}
            tick={{ fill: "var(--muted)", fontSize: 12 }}
            axisLine={false}
            tickLine={false}
          />
          <YAxis
            unit=" ms"
            width={64}
            tick={{ fill: "var(--muted)", fontSize: 12, fontFamily: "var(--mono)" }}
            axisLine={false}
            tickLine={false}
          />
          <Tooltip
            labelFormatter={(value) => formatTime(String(value))}
            formatter={(value) => [`${value} ms`, "Response time"]}
            contentStyle={{ background: "var(--panel)", border: "none", borderRadius: 8 }}
          />
          <Line type="monotone" dataKey="ms" stroke="var(--line)" strokeWidth={2} dot={false} connectNulls={false} isAnimationActive={false} />
        </LineChart>
      </ResponsiveContainer>
    </div>
  );
}

const STATE_LABEL = { up: "Up", down: "Down", unknown: "No data yet" } as const;

export function ServicePanel({ service }: { service: ServiceStatus }) {
  return (
    <section className="panel" data-testid="service-panel" aria-label={service.name}>
      <header className="panel-head">
        <h2>{service.name}</h2>
        <span className={`state state-${service.state}`} data-testid="service-state">
          <span className="dot" />
          {STATE_LABEL[service.state]}
        </span>
      </header>
      <h3>Last 90 days</h3>
      <DayBars days={service.days} />
      <div className="legend">
        <span>90 days ago</span>
        <span>Today</span>
      </div>
      <h3>Response time, last 7 days</h3>
      <ResponseChart hours={service.hours} />
    </section>
  );
}

export function IncidentList({ incidents }: { incidents: Incident[] }) {
  return (
    <section className="panel" aria-label="Incidents">
      <h2>Incidents</h2>
      {incidents.length === 0 ? (
        <p className="muted" data-testid="no-incidents">
          No incidents in the last 90 days.
        </p>
      ) : (
        <ul className="incidents" data-testid="incident-list">
          {incidents.map((incident) => (
            <li key={incident.id} data-testid="incident-row" data-open={incident.closed_at === null}>
              <span className="incident-service">{incident.service_name}</span>
              <span className="incident-times">
                Opened <span className="mono">{formatTime(incident.opened_at)}</span>
                {incident.closed_at ? (
                  <>
                    , closed <span className="mono">{formatTime(incident.closed_at)}</span>
                  </>
                ) : null}
              </span>
              <span className={`badge ${incident.closed_at ? "badge-closed" : "badge-open"}`}>
                {incident.closed_at ? "Closed" : "Open"}
              </span>
            </li>
          ))}
        </ul>
      )}
    </section>
  );
}
