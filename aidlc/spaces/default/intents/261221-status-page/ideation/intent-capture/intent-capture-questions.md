# Intent Capture Questions

## Sources

- [desc] Initial description: "Build Accountable Status, a status page for the Accountable suite of apps. Every minute it checks each service's address and records whether it responded and how fast. The page shows each service with a row of 90 daily bars colored by uptime, a chart of response times and a list of incidents, which open when a service stops responding and close when it comes back. Start with one service, Accountable, running locally from ../accountable, beside this repo. Read its code there; don't copy it or change it. Fill a new database with 90 days of sample history so the page looks complete on the first run. Make the page look polished, following the brand skill. Use the tech stack in docs/TECH_STACK.md, which includes how to start and stop Accountable."
- [scope] Workflow-selected scope: `poc`.

## Q1. [Product owner] Who is the page for?

Why it matters: the audience decides how much detail the page shows and whether it needs sign-in.

- A. The people who run the Accountable apps, checking whether everything is healthy
- B. The customers who use the Accountable apps, checking whether a problem is on our side
- C. Both operators and customers, on one page
- D. Not yet defined
- X. Other (please specify)

[Answer]: C. Both operators and customers, on one page

## Q2. [Product owner] What does success look like for this first version?

Why it matters: it tells us what to check before calling the first version done.

- A. Someone opens the page on the first run and sees Accountable with 90 days of bars, a response-time chart and incidents, and it looks polished
- B. As in A, and it also keeps recording live checks every minute, with incidents opening and closing by themselves when Accountable is stopped and started
- C. Not yet defined
- X. Other (please specify)

[Answer]: A. Someone opens the page on the first run and sees Accountable with 90 days of bars, a response-time chart and incidents, and it looks polished

## Q3. [Product owner] What should this first version leave out? (select all that apply)

Why it matters: it keeps the first build small. Nothing is left out unless you pick it here.

- A. Sending alerts (email, chat, text) when a service goes down
- B. Sign-in, user accounts and editing services from the page
- C. Anything beyond the one service, Accountable (other services are added later)
- D. None: nothing is out of this first version
- X. Other (please specify)

[Answer]: D. None: nothing is out of this first version

## Q4. [Product owner] Who decides what goes in and what comes first?

Why it matters: it names who approves the plan and any later changes to it.

- A. You alone
- B. You, with input from others (say who in Other)
- C. Not yet defined
- X. Other (please specify)

[Answer]: A. You alone

## Consolidated Summary Confirmation

Does this all look correct before I generate the artifact?

- Looks correct
- Request changes

[Answer]: Looks correct
