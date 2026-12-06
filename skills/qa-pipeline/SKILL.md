---
name: qa-pipeline
description: >
  One command for the full agentic QA pass on a ticket, tracker project or
  docs page: Stage 1 (qa-walkthrough, then qa-test-design), Stage 2
  (qa-functional-run), then Stage 3 and 4 (qa-automation-audit, then
  qa-script-web or qa-script-mobile) for the cases that passed. Runs the stages
  in order in this session, hands JSON artifacts between them instead of
  re-reading, pauses at a gate between stages, and skips stages already done.
  Every approval point inside the stage skills stays. Use when the user
  invokes /qa-pipeline with a link, or says "QA this", "do the full QA pass",
  "walk me through it, write the cases and run them". Not for one stage alone:
  call that stage's skill directly.
argument-hint: <ticket, project or docs link> [from cases | from run | retest] | from automate <run-results.json>
---

# QA pipeline (orchestrator)

This skill only runs the stage skills in order and carries their artifacts. The real work and every
rule live in the stage skills.

| Stage | Skill | Hands on |
|---|---|---|
| 1a. Understand | `qa-walkthrough` | tickets, PRs, brief, comments, where each change landed, flags, unverified items |
| 1b. Design | `qa-test-design` | `test-cases.json`: cases, ids in test management, ticket and criteria per case |
| 2. Run | `qa-functional-run` | `run-results.json`: results, evidence, bugs, selectors seen, ticket statuses |
| 3. Audit | `qa-automation-audit` | `audit.json`: automate, defer or reject per passed case |
| 4. Script | `qa-script-web` / `qa-script-mobile` | `script-pr.json` and a PR per batch |

Load each stage skill with the Skill tool when its stage starts and follow it in full. Use the name
as it appears in your skill list: `qa-walkthrough` locally, or `agentic-qa:qa-walkthrough` when
installed from the plugin (prefer the plugin one when both exist).

## Rules

- **Run in the main session, never in a subagent.** The stages need the user's yes several times and
  a sign-in in the browser or on the device; a subagent can't ask for either. (Stage 4 may start its
  own sessions, which the user can open and talk to.)
- **Keep every approval point** of the stage skills. A yes covers only what it named and never
  carries from one stage to the next.
- **Read once.** Later stages reuse what earlier stages fetched and wrote. Re-fetch only what may
  have changed since (statuses, new comments, PR merges).
- Follow `shared/setup.md` once at the start and `shared/safety.md` throughout.

## Step 0: read the arguments

- No link: ask for the ticket, project or docs link and stop.
- `from cases`: skip 1a (do a short read of the ticket for context).
- `from run`: skip Stage 1; the cases must already be in test management.
- `retest`: go straight to `qa-functional-run` retest mode for the bugs linked to this ticket or
  project. Nothing else runs.
- `from automate <run-results.json>`: validate the file and go to Gate 3.
- Otherwise start at 1a.

## Stage 1a: walkthrough

Load `qa-walkthrough` and follow it (it renames the session and is read-only). While it reads, check
quietly whether later stages are already done, so the gate can say so:
- **Cases in test management:** search for cases whose description has the ticket line.
- **Earlier runs and comments:** a QA comment already on a ticket, or a run for this feature. Note
  any ticket another tester has already tested or moved: Stage 2 posts nothing on those. Mention them
  at Gate 1, since that ticket may not need testing at all.

Replace the walkthrough's closing offer with Gate 1.

## Gate 1: on to test cases?

One short message: what Stage 1b will cover (which tickets, roughly how many cases), and anything
that argues for stopping now:
- the change isn't on any test environment yet (feature branch, unmerged PR);
- open decisions or disagreements that would change the expected results;
- cases already exist for these tickets (offer to skip to the run).

Ask (AskUserQuestion where available): **Write the test cases** / **Cases exist, go to the run**
(only when true) / **Stop here**. On stop, say how to resume: `/qa-pipeline <link> from cases`.

## Stage 1b: test design

Load `qa-test-design` with Stage 1a's material as the source, so it doesn't read the tracker again.
Follow it in full, including its own test management questions and the final yes. If the user chose
chat only (nothing in test management), there is nothing to run: stop after this stage and say so.

## Gate 2: on to the run?

One short message: the run you'd create (environment, number of cases, what is known to be blocked
and why), and whether this session is getting long. For a large pass (roughly more than 8 tickets or
25 cases), recommend a fresh session with `/qa-pipeline <link> from run`.

Ask: **Start the run** / **Stop here** (resume: `/qa-pipeline <link> from run`).

## Stage 2: functional run

Load `qa-functional-run` in run mode with `test-cases.json` and Stage 1's findings (where each PR
landed, flags, case ids per ticket), so its step 1 only fills gaps. Follow it through step 8. Replace
its step 9 offer with Gate 3.

## Gate 3: on to automation?

Only cases with status `passed` can go further. One short message: how many passed, per platform,
and anything that argues for waiting (the change isn't merged to the branch automation runs against,
open bugs on the same tickets, cases still marked `Needs clarification`).

Ask: **Audit the passed cases** / **Stop here** (resume:
`/qa-pipeline from automate <run-results.json>`). If `qa-automation-audit` isn't installed, say so
and stop with the path to `run-results.json`.

## Stages 3 and 4: audit and scripts

Load `qa-automation-audit` with `run-results.json`. It scores each passed case, asks which to
automate (its own gate), writes `audit.json`, and on a yes starts `qa-script-web` /
`qa-script-mobile` per target repo, usually as their own sessions so each repo's work, branch and PR
stay separate. Follow it in full; every approval inside the script skills and the human code review
before merge stay. Each script stage writes `script-pr.json`; collect their PR links for the finish.

## Finish

End with the last stage's wrap-up table, then one line each on: what is left (blocked cases and what
unblocks them, open bugs) and how to come back (`/qa-pipeline <link> retest` once fixes merge,
`/qa-pipeline from automate <path>` for automation).
