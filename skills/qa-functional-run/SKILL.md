---
name: qa-functional-run
description: >
  Stage 2 of the agentic QA pipeline. Runs existing test cases for a ticket or
  project handed to QA: checks where the change landed and which environment
  and feature flags are needed, creates the test run, executes each case in an
  isolated Playwright MCP browser (web) or on a simulator or emulator through
  Maestro (mobile), records every result with screenshots as soon as it is
  known, reproduces and drafts bugs, posts the QA comment with an execution
  table on each ticket and moves its status, writes run-results.json for
  Stage 3, and later retests fixes. Asks before anything is created, filed,
  posted or moved. Works with any tracker and test management tool set in
  qa-pipeline.config.yaml. Use when the user says "create a test run", "run
  the test cases", "test this ticket", "carry on testing", "retest the bugs",
  or invokes /qa-functional-run. Not for explaining a change (qa-walkthrough),
  writing cases (qa-test-design) or automated regression scripts
  (qa-script-web, qa-script-mobile).
argument-hint: <ticket or project link, case ids, or "retest <bug keys>">
---

# QA functional run (Stage 2: cases to results, bugs and ticket updates)

Two modes:
- **Run:** first pass on a ticket or project (steps 1 to 9).
- **Retest:** the user asks whether bugs were fixed, or to retest them (step 10).

A pass isn't finished when test management is up to date: the result also belongs on each ticket
(a QA comment with the execution table, and the status moved). That's step 8.

## Setup

Follow `shared/setup.md`: load config and the `tracker`, `test-management`, `flags` and `runners`
provider notes, and the runner tools (web: tabs, run code, screenshot, snapshot; mobile: devices,
launch, view hierarchy, run flow, screenshot). Follow `shared/safety.md` throughout.

## Rules

- Everything in `shared/safety.md`. In particular, ask before: creating the run, filing bugs,
  commenting on a ticket, moving a status, editing a flag, deleting results.
- **Never edit or delete test cases or suites.** Only runs and results.
- **Feature flags are the user's to change.** Read them and say exactly what to add; don't edit a
  flag unless the user explicitly asks.
- **Record each result as soon as it is known,** one call per result, never batched at the end
  (see the test-management provider note for why).
- **List every plausible bug,** weak or edge ones included, labelled (bug, edge case, side note,
  likely pre-existing). The team discards invalid ones.

## Step 1: gather the context

If this session already ran `qa-walkthrough` / `qa-test-design` (or `qa-pipeline` passed their
output), reuse it and only fill gaps.

1. **Tickets and PRs:** each ticket's PRs, their target branch, merge state, unchecked test plan
   items and flags mentioned.
2. **Where it landed:** compare each PR with what each environment in config runs (a branch, a
   release tag, a build). A PR merged into a feature branch is on neither; its cases will be blocked.
3. **The cases:** from `test-cases.json` if present, else find the suite in test management. No
   cases yet: stop and offer `/qa-test-design`. Read every case's preconditions: they say which
   flags, data and accounts the run needs.

## Step 2: pick the environment and check access

- Propose the environment that has the change, using each environment's `use_for` in config (for
  example dev for feature testing in isolation, staging for regression). Say why.
- **The tester's own test account, org and project** come from `qa-pipeline.config.local.yaml`.
  If missing, ask once and offer to save them there. Re-check rather than assume they still exist.
- **Feature flags:** if a case needs a flagged feature, check the flag before calling the case
  blocked. Procedure: `references/feature-flags.md`.

## Step 3: create the run (after a yes)

Show in one message: title from `test_management.run_title_format`, a description (tickets, which
PRs are in, what is known to be blocked and why) and the case ids. Create it only on a yes.

In the same message, list each ticket with its current status and offer to move the ones in
`tracker.statuses.ready_for_testing` to `picked_up`. Check each ticket's comments: an existing QA
comment of the user's own is updated in step 8 instead of posting a second one. If another tester
has already tested a ticket or moved it to `picked_up` or beyond, say who, don't offer to move it,
and ask whether to test it at all (`tracker.respect_other_testers`).

Start `run-results.json` now (schema `schemas/run-results.schema.json`) with the run and tickets.

## Step 4: open an isolated session

- **Web:** other sessions may share the browser. Open a new isolated context named after the ticket
  (`browser_tabs` new, `isolatedContext: "<ticket-slug>"`) at the app's URL, and ask the user to
  sign in there. Never close or use another session's context. Select your own tab before each call.
- **Mobile:** use the device config names; install or reuse a non-production build (refuse
  production app ids); ask the user to sign in on the device.
- If the browser or device restarted since last time (tabs or app state gone), start fresh and ask
  them to sign in again.

## Step 5: run each case and record it as you go

For each case, in order:

1. Do the steps. Keep each scripted browser call short: at most two page loads, explicit 5 s
   timeouts on clicks, short waits. Long loops have timed out and restarted the browser, losing every
   sign-in.
2. Measure rather than eyeball where you can (widths, scroll, focus styles, animation frames,
   events). Recipes and traps: `references/browser-checks.md`.
3. Note the locator that worked for each step (test id, role and name, label, text, accessibility
   id) in the case's `selectors_seen`. Stage 3 scores selector readiness from this.
4. Take screenshots as you go: at least one per case that was run (the step that shows the result,
   plus every failed step), saved in the artifacts folder.
5. Record the result in test management straight away: status, and a comment that starts
   `Tested on <env> (<host>, <branch, tag or build>)`, names the browser or device and the test
   project, says what was seen with numbers, and explains any failed or blocked step. Attach that
   case's screenshots to the result right away (provider note: attachments). A file path in a
   comment is not evidence. Only a blocked case where nothing could be run may have none.
6. Update the case in `run-results.json`, then tell the user in one line what passed or failed and
   move on. Don't stop between cases unless something needs them (sign-in, a flag, data only they
   can create).

**Status guide.** Passed: every step seen to match. Failed: a step didn't match. Blocked: a step
couldn't be done (missing flag, data, device, unmerged branch); write what would unblock it. A case
with both a failed and a blocked step is failed.

## Step 6: bugs

Collect every failure and side finding as you go. When the user asks to draft bugs (or at the end of
the run, offer it):

1. Search the tracker for duplicates.
2. Reproduce each one again, fresh, before drafting. Note the count ("Reproduced 3 out of 3 times").
3. Draft each in the format in `references/bug-format.md` and show them all.
4. File only on a yes, upload screenshots, then append `Bug: <key> <url>` to the matching result
   comment and record the bug in `run-results.json`.

## Step 7: wrap up the run

A table: each case, status, one-line reason. Then group what is still blocked by what unblocks it
(a flag, data, a device, a branch merge). Give the final counts.

Check the evidence: every result except "blocked, nothing run" has at least one attachment (read the
run's results back; attach any missing). Set `finished_at` and validate `run-results.json`.

## Step 8: post the result on each ticket

Format and rules: `references/qa-comment.md`. In short:

0. **Another tester's work first.** Fresh, for every ticket in the run: read its comments and who
   moved its status. If another tester has posted results or moved the status themselves, draft
   nothing for that ticket, propose no move, never edit or correct their comment, never move it back.
   Tell the user which tickets were skipped and who did what. If the user's results disagree with
   theirs, say so in chat and leave it to the user.
1. Group the run's cases by ticket (the `case_ticket_line` in each case description).
2. Draft one comment per ticket from the template, mirroring that ticket's own checklist section.
   A criterion passes only if every case covering it passed.
3. Propose each ticket's new status with a one-line reason, using only statuses the workflow has.
   A ticket moves to `statuses.passed` only when everything in `move_to_passed_requires` holds;
   otherwise it stays `picked_up`, with the comment posted anyway. Push back before moving one that
   doesn't meet the rule.
4. Show all drafts and proposed statuses together. Post and move only on a yes. Re-read the statuses
   afterwards, then close with `| Ticket | Comment | Status now |` (Comment is a link to the posted
   comment; Status now is the real current status, with `(moved)` when this pass changed it).

## Step 9: hand off

Tell the user where `run-results.json` is. When `qa-pipeline` is driving, it takes over here (Stage 3
gate). Standalone, offer `/qa-automation-audit <run-results.json>` for the passed cases.

## Step 10: retest mode

1. For each bug: status, assignee, linked fix PRs (merged? target branch? unchecked test plan items?)
   and the release it went out in. Note side changes in the PR that make old measurements stale.
2. Report a table: bug, status, release, fixing PR, what it changed. Name bugs nobody picked up. Ask
   before retesting.
3. Retest on the environment that has the fix, with the same measurements as the original bug so
   before and after compare.
4. Report, then ask before writing anything. On a yes:
   - test management: update the existing result (append `Retest <yyyy-mm-dd> on <env> (after <PR>):
     ...`, keep the old text, update status and steps);
   - tracker: one comment per bug, `QA retest: fixed on <env>` (or not) with the numbers, the PR and
     the case; don't change the bug's status unless asked;
   - the feature ticket's QA comment, only if it is the user's own: update its ticks and table rows,
     and reply in its thread with `QA retest <date>:` and what changed. If everything now passes,
     propose the move to `statuses.passed`.
