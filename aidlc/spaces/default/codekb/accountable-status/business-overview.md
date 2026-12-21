# Business Overview

## Purpose
Accountable Status is a status page for the Accountable CRM (a separate app in `../accountable`, not scanned). It checks Accountable once a minute, records each result, derives incidents from runs of failed checks, and shows the current state, 90 days of daily uptime bars, a 7-day response-time chart and a list of incidents. Source of the description: `docs/TECH_STACK.md`, `backend/status/`.

## Key Functionality
- Check: GET the Accountable page (`http://localhost:5173`) and API (`http://localhost:8765/api/meta`) every 60 s; any HTTP answer is up, no answer or timeout is down (details in `api-documentation.md`, `architecture.md`).
- Incidents: three failed checks in a row open one; two good checks in a row close it (`backend/status/incidents.py`).
- Display: state badge, 90 day bars colored by uptime band, hourly response chart, incident list (open and closed), refreshed every 30 s in the browser.
- Sample data: an empty database is filled with 90 days of generated history; `npm run seed` resets to it after a prompt.

## Domain Terms
- Service: a watched app (one row, slug `accountable`).
- Check: one recorded probe result (time, up/down, response time).
- Incident: a period between an open and a close derived from checks; open while `closed_at` is empty.
- Day color: green >= 99.9% up, amber >= 99%, red below, grey with no checks.

## Intent Context
Active intent: when Accountable was down, no new incident opened (reported as a bug). This scan records how incidents are opened and closed; see `architecture.md` (Incident flow) and `code-quality-assessment.md` (test coverage). No diagnosis is made here.
