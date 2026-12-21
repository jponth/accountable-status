# Requirements Analysis Questions

## Q1. [Product owner] What counts as Accountable being "up" on a check?

Why it matters: it decides what gets recorded every minute and when the bars turn red. Accountable's API answers with an unauthorized error (401) when nobody is signed in, and that still means it is up.

- A. Any answer at all counts as up, including 401. No answer or a timeout counts as down
- B. Any answer except a server error (500 and above) counts as up. No answer, a timeout or a server error counts as down
- C. Only a successful answer (200 to 299) counts as up
- D. Not yet defined
- X. Other (please specify)

[Answer]: C. Only a successful answer (200 to 299) counts as up. Changed by Q6: any answer, including 401, now counts as up.

## Q2. [Product owner] Which of Accountable's addresses does each check call?

Why it matters: Accountable has a page (http://localhost:5173) and an API (http://localhost:8765/api/meta), and one service gets one set of bars.

- A. Both: Accountable is up only if both answer, and the response time is the slower of the two
- B. Only the API address
- C. Only the page address
- D. Not yet defined
- X. Other (please specify)

[Answer]: A. Both: Accountable is up only if both answer, and the response time is the slower of the two

## Q3. [Operations] How many checks in a row decide that an incident opens and closes?

Why it matters: one dropped check could be a blip, and it sets how quickly the incident list reacts.

- A. One failed check opens an incident, and one good check closes it
- B. Two failed checks in a row open it, and one good check closes it
- C. Three failed checks in a row open it, and two good checks in a row close it
- D. Not yet defined
- X. Other (please specify)

[Answer]: C. Three failed checks in a row open it, and two good checks in a row close it

## Q4. [Designer] How are the daily bars colored by uptime?

Why it matters: it makes "colored by uptime" a checkable rule instead of a matter of taste. Uptime for a day is the share of that day's checks that came back up.

- A. Green at 99.5% or more, amber from 95% up to 99.5%, red below 95%, grey for a day with no checks
- B. Green at 99.9% or more, amber from 99% up to 99.9%, red below 99%, grey for a day with no checks
- C. Not yet defined
- X. Other (please specify)

[Answer]: B. Green at 99.9% or more, amber from 99% up to 99.9%, red below 99%, grey for a day with no checks

## Q5. [Designer] What period does the response-time chart show?

Why it matters: it decides how much history the chart loads and how it reads next to the 90 bars.

- A. The last 24 hours, one point per minute
- B. The last 7 days, one point per hour
- C. All 90 days, one point per day
- D. The person viewing chooses from those three
- E. Not yet defined
- X. Other (please specify)

[Answer]: B. The last 7 days, one point per hour

## Q6. [Product owner] Q1 and Q2 clash: how should the API's 401 answer count?

Why it matters: you chose that only a 200 to 299 answer counts as up (Q1) and that both the page and the API must answer (Q2). Accountable's API address answers 401 when nobody is signed in, so under both rules Accountable would always show as down.

- A. Change Q1: any answer counts as up (including 401), and no answer or a timeout is down
- B. Change Q1: any answer except a server error (500 and above) counts as up
- C. Keep Q1 as it is, but let the API's 401 count as up (only the API address gets this exception)
- D. Keep Q1 and Q2 exactly as they are, so the API always counts as down (not useful for a real status page)
- X. Other (please specify)

[Answer]: A. Change Q1: any answer counts as up (including 401), and no answer or a timeout is down

## Consolidated Summary Confirmation

Does this all look correct before I generate the artifact?

- Looks correct
- Request changes

[Answer]: Looks correct
