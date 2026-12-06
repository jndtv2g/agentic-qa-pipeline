---
name: qa-automation-audit
description: >
  Stage 3 of the agentic QA pipeline. Reads run-results.json from a functional
  run and audits every passed case for automation: eligibility (passed,
  merged where automation runs, case complete, no open bug), selector
  readiness from the locators seen during the run, flake risk, ROI,
  feasibility and existing coverage in the target repo. Decides automate,
  defer or reject per case with reasons, drafts test-id requests for the
  developers, groups approved cases into PR-sized batches per target repo,
  writes audit.json, and on the user's yes hands each batch to qa-script-web
  (Playwright) or qa-script-mobile (Maestro). Read-only everywhere else. Use
  when the user says "which of these should we automate", "audit the passed
  cases", passes a run-results.json, or invokes /qa-automation-audit. Not for
  writing the scripts themselves (qa-script-web, qa-script-mobile).
argument-hint: <path to run-results.json, or a test management run link>
---

# QA automation audit (Stage 3: passed cases to an automation plan)

## Setup

Follow `shared/setup.md` (config, the `test-management` and `tracker` provider notes) and
`shared/safety.md`. The target repos come from config `automation.web.repo` and
`automation.mobile.repo`.

## Rules

- **Read-only.** No writes to test management, the tracker, docs or the target repos. The only file
  written is `audit.json` (and a draft test-id request, shown in chat).
- **Evidence for every score.** Each reason cites the run (a result comment, `selectors_seen`, a
  bug), the case, or the target repo (file:line).
- **The audit is a recommendation.** The script skills re-check validity and duplicates before
  writing anything.

## Step 1: load the inputs

1. `run-results.json`: validate against `schemas/run-results.schema.json`. Given a run link instead,
   rebuild the same facts from the run's results and say `selectors_seen` is unavailable (selector
   readiness will then come from the target screen in Step 3, or be marked unknown).
2. Each passed case in full from test management (steps, expected results, preconditions, suite).
3. `test-cases.json` from the same artifacts folder, when present, for criteria and priority.

Only `passed` cases are audited. Every other case is listed once at the end with its status.

## Step 2: eligibility (all must hold, else `defer`)

| Check | Pass when |
|---|---|
| Case is complete | Not in a draft or "in progress" suite; every step has an expected result; no `Needs clarification`; preconditions filled |
| Change is where automation runs | Every PR of the case's tickets is merged into the branch the target suite runs against (`prs[].merged` and target branch) |
| No open bug on it | No open bug linked to the case or its tickets' criteria it covers |
| Behaviour is settled | No later ticket or comment contradicts the expected results; note any flag the case needs and whether the automation environment has it on |

## Step 3: score each eligible case

Rubric details and examples: `references/scoring.md`.

- **Selector readiness (0 to 3):** the weakest step's best locator from `selectors_seen`: 3 test id or
  accessibility id, 2 role and name or label, 1 visible text only, 0 CSS chain, coordinates or none.
  Text is risky where copy is translated or being renamed.
- **Flake risk (low, medium, high):** timing and animation, third-party widgets, email or SMS, dates
  and time zones, data shared beyond the test's own (org-level settings, other users), long or
  variable loads seen in the run, order-dependent state.
- **ROI (low, medium, high):** how core the path is (case priority, criteria it covers), how often the
  area changes or regresses (shared code touched in the PRs), cost to build (API setup available or
  UI-only), and manual time it saves per release.
- **Feasibility:** `feasible`; `needs_app_change` (no stable locator, or setup only possible through a
  hidden admin path); `not_automatable` (a real screen reader, real OS settings, physical device
  features, CAPTCHA, an inbox with no API).
- **Target:** `web` or `mobile` from the run's platform; a case marked all platforms may need both.

## Step 4: existing coverage

For each candidate, search the target repo's default branch (read-only, `git fetch` then
`git grep` on the remote ref, never touching the user's working tree) for the case id and, by
behaviour, its title and key UI text. Note any match with `active`, `skipped` or `in_flight` (on an
unmerged branch). A match turns `automate` into "update or fix the existing test" rather than a new
one; the script skill does the full four-way check.

## Step 5: decide

| Decision | When |
|---|---|
| `automate` | eligible, `feasible`, selector readiness 2 or more (or 1 with the risk stated), flake risk not high, ROI medium or high |
| `defer` | not eligible yet, or `needs_app_change`, or readiness 0, or flake risk high with a fix in sight |
| `reject` | `not_automatable`, or ROI low with high cost; say where it should be recorded instead (for mobile, the suite's skipped-flows tracker) |

For `needs_app_change` and readiness 0 or 1, draft `selector_requests`: the element, the step, the
locator used today, and a proposed id in kebab case (`checkout-discount-error`). Show the request as a
draft the user can raise; never file it.

## Step 6: the gate

**Write `audit.json` before asking anything.** Save it next to `run-results.json` (schema
`schemas/audit.schema.json`) with every audited case, its decision, scores, reasons and selector
requests, `approved: false` on every case, and `batches` empty. The audit must survive the user
stopping at the question below, and it is what a later session resumes from. Say where it was saved.

Then show one table: `| Case | Title | Target | Decision | Readiness | Flake | ROI | Why |`, the
deferred and rejected cases with what would change the decision, and the draft test-id requests.

Ask which cases to automate (AskUserQuestion, multi-select, `automate` ones preselected).

## Step 7: record the choice and the batches

Update `audit.json`: mark the picked cases `approved: true`, then group them into batches per target
repo:
- web: `automation.web.cases_per_pr` per batch (default 1);
- mobile: `automation.mobile.cases_per_pr` per batch (default 5), keeping one feature per batch.

Suggest a branch per batch from the repo's own convention (read its README or recent branches), else
`feat/<feature>-<what>`. Validate the file again after the update.

## Step 8: hand off (after a yes)

With `gates.approve_automation_handoff` on, ask: **Start the script stage** / **Stop here**. On a
yes:
- If the session tool is available, start one session per target repo (`initiation: user_asked`,
  `context: fresh`, in that repo's folder), briefing only: the skill (`qa-script-web` or
  `qa-script-mobile`), the `audit.json` path and the batch ids. Record each session in its batches.
- Otherwise load the script skill here, one batch at a time.

The yes covers starting the stage only. Every stop-and-ask point inside the script skills stays, and
the human code review before merge is always on.
