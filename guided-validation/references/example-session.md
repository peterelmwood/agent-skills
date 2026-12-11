# Example session

A full run, shortened only where a step repeats a pattern already shown. The project is a small web shop at `C:\Users\dana\src\shop` on Windows; the session's shell is PowerShell, VS Code is installed, and a structured question tool is available.

## The source

The user says: "Take me through the manual checks for the export feature."

`C:\Users\dana\src\shop\specs\012-order-export\tasks.md` ends with:

```markdown
- [X] T018 Implement CSV writer (FR-009, FR-011)
- [X] T019 Implement invoice PDF template (FR-012)
- [ ] T020 Run `npm run test:export` and confirm 0 failures (SC-001)
- [ ] T021 Manual: verify FR-010 and SC-003 in the browser
- [ ] T022 Manual: verify FR-012 invoice layout
- [ ] T023 Manual: verify FR-014
- [ ] T024 Run `npm run lint` (SC-005)
```

None of T021–T023 can be acted on as written. The agent reads `spec.md` and finds:

- FR-010: the Export button is disabled, with a tooltip, when the filtered order list is empty.
- SC-003: exporting 500 orders shows a progress indicator and finishes within 10 seconds.
- FR-012: the invoice PDF shows the shop logo undistorted, top left, and the totals box does not split across pages.
- FR-014: the "export ready" email reaches the signed-in user's inbox with a working download link.

## The split

| Task | Who | Why |
|---|---|---|
| T020 run export tests | agent | a command with a countable result |
| T021 button state, progress indicator | human | what the page looks like and how it behaves on screen |
| T022 invoice layout | human (agent prepares) | the agent generates the PDF; judging the layout needs eyes |
| T023 email arrives | human | their inbox, their account |
| T024 lint | agent | a command; nothing depends on it |

The agent runs T020 (the human steps are pointless if export is broken), starts the dev server, seeds 500 sample orders, and generates one invoice. It leaves T024 for later.

## Overview message

> I've read the export spec. Four checks need you, about 10 minutes in total:
>
> 1. Export button is disabled when there are no orders to export
> 2. Exporting 500 orders shows progress and finishes quickly
> 3. Invoice PDF layout looks right
> 4. "Export ready" email arrives with a working link
>
> **Have ready:** a browser, and access to the inbox for `dana@example.com`.
>
> **Already done by me:** ran the export tests (T020: 42 passed, 0 failed), started the dev server at `http://localhost:5173`, loaded 500 sample orders, and generated a sample invoice.
> **Left for later:** the lint run (T024). It doesn't need you.
>
> I'll note each result under its task in `C:\Users\dana\src\shop\specs\012-order-export\tasks.md`.
>
> **Step 1 of 4 — Export button is disabled when there are no orders to export**
>
> **What this checks:** If the filters leave no orders in the list, the Export button must be greyed out and explain why, so nobody downloads an empty file and thinks export is broken. (traces to FR-010)
>
> **Before you start:** The dev server is running (I started it). You're signed in to the shop admin as `dana@example.com`.
>
> **Do this:**
> 1. Open the orders page. In this dialog, type:
>    `! Start-Process "http://localhost:5173/admin/orders?status=refunded&year=1999"`
>    (Or paste `http://localhost:5173/admin/orders?status=refunded&year=1999` into your browser.)
> 2. The filter in that link matches no orders, so the list should be empty.
> 3. Hover the mouse over the **Export** button, top right of the list.
>
> **You should see:** The button is grey and doesn't react to a click. A tooltip appears on hover.

Structured question: **"What does the Export button do when you hover and click?"**

- Grey, tooltip appears, click does nothing
- Grey, but no tooltip
- Looks normal and can be clicked
- Couldn't do it / skip

("Other" is added by the tool and covers anything else.)

The person picks the first option. The agent adds a note under T021 and moves on.

## A step that reads a value back

> **Step 2 of 4 — Exporting 500 orders shows progress and finishes quickly**
>
> **What this checks:** A large export must show that it's working and must not leave people waiting: 500 orders should finish in 10 seconds or less. (traces to SC-003)
>
> **Before you start:** Same browser tab. I loaded exactly 500 sample orders.
>
> **Do this:**
> 1. Go to `http://localhost:5173/admin/orders` (no filters). The list header should say "500 orders".
> 2. Have a stopwatch or the clock's seconds in view.
> 3. Click **Export**, and watch until the download appears in the browser.
>
> **You should see:** A progress bar or percentage while it runs, then a file called `orders-export.csv` in the browser's downloads.

The time is a value, so the expected number is not offered as an option to agree with. Two questions:

- **"What did you see while the export was running?"** — A progress bar or percentage / A spinner with no progress / Nothing changed until the download appeared / Couldn't do it / skip
- "Roughly how many seconds from the click to the download appearing?" (free text)

The person answers "A spinner with no progress" and "about 6".

## Handling the unexpected result

SC-003 asks for a progress indicator; a bare spinner may or may not count. The agent doesn't decide silently and doesn't start reading the frontend code. One follow-up:

**"Did the spinner show anything that changed as it went, such as a count or a percentage?"** — No, it just spun / Yes, a number counted up / Not sure

Answer: "No, it just spun." The agent records it and asks:

**"That's different from the spec, which asks for a progress indicator. I've recorded it. Carry on with the remaining two checks?"** — Carry on / Stop here

The person carries on. Nothing later depends on this step, so nothing is marked blocked.

## A file the person has to look at

> **Step 3 of 4 — Invoice PDF layout looks right**
>
> **What this checks:** The invoice customers receive must show the shop logo in the top left without being stretched or squashed, and the totals box (subtotal, tax, total) must stay together on one page. (traces to FR-012)
>
> **Before you start:** Nothing. I generated a 3-page sample invoice for order 1042.
>
> **Do this:**
> 1. Open the PDF. In this dialog, type:
>    `! Invoke-Item "C:\Users\dana\src\shop\out\invoices\invoice-1042.pdf"`
>    (Or open `C:\Users\dana\src\shop\out\invoices\invoice-1042.pdf` from your PDF viewer.)
> 2. Look at the logo on page 1.
> 3. Scroll to the end and find the box with Subtotal, Tax and Total.
>
> **You should see:** A round logo that is a true circle, top left of page 1. The totals box is complete on a single page, with all three lines together.
>
> **If you get stuck:** If the command opens nothing, tell me what it printed; the file is at the path above either way.

Two questions, both closed: the logo's shape (A true circle, top left / Stretched or squashed / Missing or somewhere else / Couldn't do it / skip) and the totals box (All three lines on one page / Split across two pages / Couldn't find it / Couldn't do it / skip). Both come back as expected.

## A skipped step

Step 4 needs the inbox for `dana@example.com`. The person chooses "Couldn't do it / skip" and says the mail server isn't set up on this machine. The agent records **skipped** with that reason and doesn't press.

## What was written to `tasks.md`

Only the lines for answered steps changed. T021 stays unticked because one of its two checks failed. T024 is untouched.

```markdown
- [X] T020 Run `npm run test:export` and confirm 0 failures (SC-001)
  - Validation 2026-03-02 (agent): pass — 42 passed, 0 failed
- [ ] T021 Manual: verify FR-010 and SC-003 in the browser
  - Validation 2026-03-02: FR-010 pass — Export button grey with tooltip, click does nothing
  - Validation 2026-03-02: SC-003 fail — finished in about 6 s (limit 10 s), but only a spinner was shown, no progress bar or percentage
- [X] T022 Manual: verify FR-012 invoice layout
  - Validation 2026-03-02: pass — logo a true circle top left; totals box whole on page 3
- [ ] T023 Manual: verify FR-014
  - Validation 2026-03-02: skipped — no mail server on this machine
- [ ] T024 Run `npm run lint` (SC-005)
```

## Closing message

> Your part is done. Four checks: 2 passed, 1 failed, 1 skipped.
>
> | # | Check | Result | What you saw |
> |---|---|---|---|
> | 1 | Export button disabled with no orders | pass | Grey, tooltip, click does nothing |
> | 2 | 500-order export shows progress, finishes quickly | **fail** | About 6 seconds, but a plain spinner |
> | 3 | Invoice PDF layout | pass | Round logo top left; totals together on page 3 |
> | 4 | "Export ready" email arrives | skipped | No mail server on this machine |
>
> **Failed:** the spec asks for a progress indicator during a large export. The export was fast enough (about 6 s against a 10 s limit) but showed only a spinner that didn't change.
>
> **Not verified:** the "export ready" email. It still needs a run on a machine with mail set up.
>
> **Still open on my side:** the lint run (T024). It doesn't need you.
>
> Results are under each task in `C:\Users\dana\src\shop\specs\012-order-export\tasks.md`.

Then one question: **"What next?"** — Run the lint check now / Write up the progress-indicator failure as a bug / Nothing for now

## The same question without a question tool

In a harness with no structured question tool, step 1's question would read:

> What does the Export button do when you hover and click?
> A. Grey, tooltip appears, click does nothing
> B. Grey, but no tooltip
> C. Looks normal and can be clicked
> D. Something else
> E. I couldn't do this step, or I want to skip it

A reply of "a", "A.", or "grey with tooltip" all count as A.
