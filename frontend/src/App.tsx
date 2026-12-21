import { useEffect, useState } from "react";

import { fetchStatus } from "./api";
import { IncidentList, ServicePanel } from "./components";
import type { StatusResponse } from "./types";

const REFRESH_MS = 30_000;

export default function App() {
  const [status, setStatus] = useState<StatusResponse | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    const controller = new AbortController();
    const load = async () => {
      try {
        setStatus(await fetchStatus(controller.signal));
        setError(null);
      } catch (e) {
        if (e instanceof DOMException && e.name === "AbortError") return;
        setError(e instanceof Error ? e.message : "The status could not be loaded.");
      }
    };
    void load();
    const timer = setInterval(load, REFRESH_MS);
    return () => {
      controller.abort();
      clearInterval(timer);
    };
  }, []);

  return (
    <main className="page">
      <header className="title">
        <h1>Accountable Status</h1>
        <p className="tagline">How the Accountable apps are running</p>
      </header>
      {error ? (
        <p className="panel error" role="alert" data-testid="load-error">
          {error}
        </p>
      ) : null}
      {status === null && !error ? <p className="muted">Loading</p> : null}
      {status?.services.map((service) => <ServicePanel key={service.id} service={service} />)}
      {status ? <IncidentList incidents={status.incidents} /> : null}
      <footer className="muted">Checks run every minute. Days run from midnight to midnight UTC.</footer>
    </main>
  );
}
