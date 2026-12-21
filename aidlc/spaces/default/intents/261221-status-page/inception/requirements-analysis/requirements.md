# Requirements: Accountable Status

## Intent Analysis

Accountable Status is a status page for the Accountable suite of apps, for operators and customers on one page. It checks each service every minute, records whether it answered and how fast, and shows the result as daily bars, a response-time chart and an incident list. It starts with one service, Accountable, running locally from `../accountable`. The first run must look complete, so a new database is filled with 90 days of sample history. Source: `ideation/intent-capture/intent-statement.md` (the intent statement), and the answers Q1 to Q6 in `requirements-analysis-questions.md`.

## Functional Requirements

### FR1. Checking services

- **FR1.1** Every minute, the system checks each service and records the result.
- **FR1.2** A check of Accountable calls both of its addresses, the page (http://localhost:5173) and the API (http://localhost:8765/api/meta). (Q2)
- **FR1.3** A check counts as up when every address it calls answers with any HTTP answer, including 401. It counts as down when any address gives no answer or times out. (Q1, Q6)
- **FR1.4** Each check records the time it ran, whether it was up or down, and its response time in milliseconds. For Accountable the response time is the slower of the two addresses. (Q2)
- **FR1.5** Checking only reads from a service. It never changes Accountable or any file in `../accountable`.

### FR2. Services

- **FR2.1** The first version watches one service, Accountable.
- **FR2.2** The list of services lives in the database and not in the page's code, so a later service is added without changing the page.

### FR3. The status page

- **FR3.1** For each service the page shows a row of 90 daily bars, one for each of the last 90 days.
- **FR3.2** A day's uptime is the share of that day's checks that were up. Its bar is green at 99.9% or more, amber from 99% up to 99.9%, red below 99%, and grey when the day has no checks. (Q4)
- **FR3.3** The page shows a response-time chart for each service covering the last 7 days, with one point per hour. (Q5)
- **FR3.4** The page shows a list of incidents with, for each, its service, when it opened and, when closed, when it closed.
- **FR3.5** The page follows the brand skill for fonts, colors and tone, and looks polished.

### FR4. Incidents

- **FR4.1** An incident opens for a service after three failed checks in a row. (Q3)
- **FR4.2** An open incident closes after two good checks in a row. (Q3)
- **FR4.3** The incident list shows open incidents and closed ones, newest first.

### FR5. Sample history

- **FR5.1** A new database is filled with 90 days of sample history for Accountable, with a check every minute, so the page looks complete on the first run.
- **FR5.2** The sample history includes days in each of green, amber and red, and several closed incidents, so every part of the page has something to show.
- **FR5.3** `npm run seed` resets the database to the sample data, after asking.

## Non-Functional Requirements

- **NFR1** The code uses the tech stack in `docs/TECH_STACK.md`: React and Vite in `frontend/`, FastAPI and Python 3.12 in `backend/`, SQLAlchemy Core with a SQLite file.
- **NFR2** The page runs on port 5190 and its backend on port 8790, so it never clashes with Accountable on 5173 and 8765.
- **NFR3** `npm run dev` on a machine with a fresh checkout starts the page and its backend with no manual steps, and the page shows Accountable's 90 days, chart and incidents on first load.
- **NFR4** `npm test` runs every test (Vitest, pytest and Playwright) and fails if any test fails.
- **NFR5** Starting and stopping Accountable for tests uses its own background task, and only a process this project started is ever stopped.

## Constraints

- Accountable's code is read from `../accountable`. It is never copied into this repo or changed.
- The checks run on this computer against Accountable running locally.

## Assumptions

- **A1 (assumption)** A check times out after 10 seconds without an answer. The description names no timeout.
- **A2 (assumption)** The page is open to everyone with its address and needs no sign-in, and operators and customers see the same content, because Q1 chose one page for both and no sign-in was asked for.
- **A3 (assumption)** An incident's opening time is the time of the first of its three failed checks, and its closing time is the time of the first of its two good checks.
- **A4 (assumption)** "Polished" is judged by your sign-off on the first-run page against the brand skill, because the description gives no measurable bar.

## Out of Scope

Nothing is excluded by name (Q3 chose that nothing is left out). The description does not ask for alerts or sign-in, so this version builds neither: see the open questions.

## Open Questions

- Should the page later send an alert (email, chat or text) when an incident opens? The description does not ask for one, and none is built.
- Should a later version put the page behind a sign-in? None is built, per assumption A2.
- Which further services should follow Accountable, and at which addresses?
