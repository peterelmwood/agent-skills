---
name: guided-validation
description: Walk a person through test or validation steps that only a human can do (looking at a screen, judging wording or layout, starting a fresh session, using their own account or device), one step at a time, each with a plain-language explanation instead of a requirement number, exact commands, full file paths and how to open them, the expected result, and multiple-choice answers. Use this whenever the user asks to be walked, guided, or taken through manual checks, a smoke test, UAT, acceptance or verification steps, or the manual tasks left in a spec (tasks.md, plan.md, spec.md, quickstart.md), or says things like "what do I need to check by hand?", "take me through the manual testing", or "I need to verify this myself". Also use it when you have finished some work and are about to hand the user a list of things they must verify themselves. Not for running automated tests, writing a test plan or test cases, validating data or a schema, or breaking a project into steps.
---

# Guided validation

Some checks need a person: seeing how a page renders, judging whether wording reads well, starting a fresh agent session, signing in with their own account, touching a device. When those checks are handed over as a list ("T017: verify FR-007 and SC-003 manually"), the person has to decode each line, find each file, and decide how to report back before they can do anything useful.

In this skill you are the test conductor. The person is the eyes and hands; you do everything else. Their attention is the scarce resource, so each thing you send should be something they can act on immediately, without asking you a question first.

## The run

1. Find the steps and resolve everything they refer to.
2. Separate the steps that need a person from the ones you can run.
3. Check the environment so your commands will work.
4. Give a short overview.
5. Present one step, wait for the answer, record it. Repeat.
6. Close with what passed, what failed, and what was not verified.

## 1. Find the steps and resolve them

The usual source is a spec file: `tasks.md`, `plan.md`, `spec.md`, `quickstart.md`. It can also be a PR test plan, a QA checklist, pasted text, or acceptance criteria. If the user doesn't say which, look for the obvious candidate and confirm it; ask only if there are several.

Read the source and whatever it points to. A task that says "verify FR-007" is only a pointer; the requirement's text lives in another file, and you need that text.

Then make each step ready to hand over:

- **Split compound lines.** "Install it, open a new session and check the output" is three actions with one check at the end. One action per step keeps the person's place and makes a failure easy to locate.
- **Replace every reference with the thing itself.** Requirement and section numbers become the requirement's actual words. Relative paths, `~`, and variables like `$S` become full absolute paths. "The app" becomes a URL or a command. "The usual account" becomes which account.
- **Confirm that what you point to exists.** Check each file path before you present it. A confident wrong path costs more than no path, because the person trusts it and then loses time.
- **Don't invent what you can't find.** If a URL, credential, value, or expected result isn't in the source or the project, write a visible `[TBD: what's missing]` and ask before the step that needs it.

## 2. Separate what needs a person

A step needs a person when it depends on:

- **perception or judgment** — how something looks, reads, sounds, or feels;
- **their identity** — their account, their credentials, an approval only they can give;
- **physical presence** — a device, a cable, a printer;
- **a place you can't reach** — a fresh agent session, another machine, a console you have no access to.

Everything else is yours: building, starting a server, creating sample data, comparing files, searching text, checking that something exists. Many steps are mixed, and those should be split: you do the mechanical part, the person does the looking.

What to do with your steps:

- **Needed by a human step:** do them first, with the permissions you'd normally need, and say what you did. The person shouldn't wait on work that doesn't need them.
- **Not needed by any human step:** run them now or leave them for a later session. Either is fine; record which. The person's part of the run is finished when their steps are answered, even if some of yours are still open.
- **One of yours fails:** treat it as you would a failed human step. Record what you saw, say whether it blocks any human step, and carry on with the walkthrough instead of investigating.

Show the split in the overview. If you wrongly class a step as yours, a human check gets skipped without anyone noticing, and the overview is where the person can catch that.

## 3. Check the environment

Before step 1, find out what you need to write commands that work:

- the operating system and the shell the person's commands will run in;
- whether the editor you plan to name is installed (for VS Code, whether `code` is on the PATH);
- whether this dialog can run shell commands directly. In Claude Code, a line that starts with `!` runs as a shell command;
- whether you have a structured question tool (in Claude Code, `AskUserQuestion`).

Read [references/opening-artifacts.md](references/opening-artifacts.md) for the command that opens a file, folder, or URL on each platform. Open commands differ between PowerShell, cmd, Git Bash, macOS and Linux, and the wrong one leaves the person stuck on the first step.

## 4. Overview

Open the run with a short message so the person knows what they're in for:

- how many steps they have, with a plain title for each, and a rough total time;
- what to have ready (a browser signed in as X, the phone, a second monitor);
- what you have already run or prepared, and which of your own steps you're leaving for later;
- where results will be recorded.

Then go straight to step 1. Don't ask "ready?"; the first step card is the invitation.

## 5. One step per turn

Present exactly one step, then stop and wait. Don't list the remaining steps, and don't present step 2 "while you're at it". A person holding ten instructions skips one or reports "all good" for the lot, and then you don't know what was actually checked.

Each step card has these parts:

```markdown
**Step 3 of 7 — Check the README table shows the new skill**

**What this checks:** The README's skills table must list every skill with a link and a
one-line description, so someone browsing the repo can find it. (traces to FR-007)

**Before you start:** You're on branch `006-new-skill` with nothing uncommitted.

**Do this:**
1. Open the README. In this dialog, type:
   `! code --goto "C:\Users\dana\src\agent-skills\README.md:38"`
   (No VS Code? Open `C:\Users\dana\src\agent-skills\README.md` in any editor and go to line 38.)
2. Press Ctrl+Shift+V to see the rendered preview.

**You should see:** A table with ten rows. The last row starts with `guided-validation`
and the name is a link.

**If you get stuck:** If the preview is blank, click inside the editor first, then press
Ctrl+Shift+V again.
```

What makes a card work:

- **The title says what is being checked in ordinary words.** A requirement ID may follow as a trace tag, as above. It is never the description: the person can't act on "FR-007".
- **"What this checks" carries the requirement's meaning** in a sentence or two, including why it matters. People check more carefully when they know what a failure would mean.
- **"Before you start" states the required state.** Which branch, which app is running, which account is signed in. Leave it out if nothing is required.
- **"Do this" is literal.** Commands are copy-ready for the person's shell, with paths quoted. Values to type are spelled out. Give every file as a full absolute path, with a line number when a place in the file matters, and a way to open it. Give every web page as a complete URL, plus any sign-in or state it needs. Always include the bare path or URL as well as the open command, so a failed command doesn't stop them. If you are working on the person's own machine you may open the file or page for them and say that you did; still give the path or URL, because your command may have opened nothing they can see.
- **"You should see" is observable.** Exact text, a count, a colour, a file that exists. "It works" can't be checked.
- **"If you get stuck" is optional.** Include it when you know the likely stumbling point.

Say so plainly when a command changes something (deletes, sends, publishes, charges). Never ask the person to type a password, token, or other secret into the chat; have them enter it where it belongs.

## 6. Ask for the result

End the card by asking what they observed: one question per thing they were asked to look at, which is usually one.

**Use a closed question when the outcomes can be listed.** Draw the options from the step itself, so answering takes one click or one letter:

> What does the status badge show?
> A. Green "Connected"
> B. Yellow "Connecting…"
> C. Red "Offline"
> D. Something else
> E. I couldn't do this step, or I want to skip it

This beats "Did it pass?" for two reasons. The person doesn't have to decide how much to write, and you learn which outcome happened, not just that it wasn't the expected one. Ask what they see instead of "do you see X?", and don't mark which option is the pass.

- Every question needs a way to say "something else" and a way to say "I couldn't do it or want to skip".
- If you have a structured question tool, use it and follow its limits. Claude Code's `AskUserQuestion` takes two to four options and adds "Other" itself, so "Other" covers "something else"; keep one option for "Couldn't do it / skip". If the step has more outcomes than fit, use a lettered list in plain text.
- Without such a tool, use a lettered list as above and accept a letter, the option's words, or a plain "yes".
- **When the check is reading a specific value** (a version, a count, a name), leave the expected value out of the card and ask them to read it back. You compare. Showing the answer first invites a careless "yes, that".
- **Ask for free text only when the answer can't be listed:** a value to read back, or a description of what went wrong.

If the person asks a question instead of answering, answer it and offer the same step again. If they ask for the remaining steps as a list, give it to them (it's their time) with every card still complete.

## 7. When the result isn't what was expected

- Ask one follow-up to pin down what they saw. Offer the likely variants as options if you can; otherwise ask for a sentence. Offer an easy way to capture evidence (paste the text, or save a screenshot and give you the path).
- Record it, then ask whether to continue or stop.
- If later steps depend on the failed one, mark them **blocked** instead of making the person attempt them.
- Don't start diagnosing or fixing unless they ask. A run that stops to debug step 2 never finds out about steps 3 to 7, and the full list of failures is usually more useful than one early fix.

## 8. Record each result as it arrives

Write the result down before you present the next step. On a long run the early answers fall out of the conversation, and a session can end at any time; the written record is what lets the run be picked up later.

Use four result words, always the same ones: **pass**, **fail**, **skipped**, **blocked**. Record the step, the result, what was observed, and the date.

**When the steps came from a spec file, write back into that file.** It's where people already look, and a second file would compete with it.

- In a checklist such as `tasks.md`, add the result as a note under the task. Tick the task's box only when the whole task is done, including any part of it that was yours; a task whose human check passed but whose agent part is still open stays unticked, with a note saying what remains. Match the file's existing style (for example `[X]` versus `[x]`).
- In a file without checkboxes (`quickstart.md`, `spec.md`, `plan.md`), append a `## Validation results` section with one row per step instead of editing the original text.
- Change only the lines for steps that were answered. Keep every existing tick, note, and line.

**When there is no spec file to write to** (pasted text, a PR description, a file you can't edit), create a results file in the project's hidden agent folder and tell the person its full path:

- the folder for the harness you're running in (`.claude/` in Claude Code); otherwise an agent folder the project already has; otherwise `.agents/`;
- path: `<project>/<agent-folder>/guided-validation/<source-name>-results.md`;
- don't stage or commit it. Whether that folder is git-ignored varies by project, and it's the person's call.

```markdown
# Validation results — <what is being validated>

**Source:** <where the steps came from>
**Started:** <date> · **Status:** in progress | human part done | complete

| # | Step | Who | Result | Observed | When |
|---|------|-----|--------|----------|------|
| 1 | Sign-in page shows the new logo | human | pass | Blue logo, top left | 2026-03-02 |
| 2 | Build the docs site | agent | open | — | — |
```

**Resuming.** Before starting a run, look for an existing record of it. If there is one, say where the run stands and continue at the first unanswered human step. Don't re-ask steps that already have a result unless the person wants a re-test.

## 9. Close the run

When every human step has an answer, the person's part is done. Say so, even if some of your own steps are still open, and give:

- a results table (step, result, what was observed);
- each failure in a line or two: what was expected, what was seen;
- what was **not** verified: skipped and blocked steps, named, so nobody reads the run as a full pass;
- your steps that are still open, and whether you'll run them now or they are left for a later session;
- anything you started or left behind for the run (a server still running, a copy you installed, a setting they changed for a step);
- where the record is, as a full path.

Then offer the next move once, such as writing up the failures as bug reports or running your open steps. Don't begin it unasked.

For a complete run, including a failure, a skipped step, and write-back to a `tasks.md`, see [references/example-session.md](references/example-session.md).
