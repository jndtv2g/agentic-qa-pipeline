---
name: qa-script-web
description: >
  Stage 4 (web) of the agentic QA pipeline. Creates or updates Playwright +
  TypeScript tests in the user's automation repo for existing test management
  cases: new tests, tests whose behaviour changed, fixes for broken or flaky
  tests, and the page objects they need. Every test starts from a case; with
  no valid case it stops and says so. Checks the scenario is valid
  (read-only) and not already automated, follows the repo's own conventions,
  verifies with typecheck, test listing, the affected tests and lint, walks
  the user through the change, then opens the PR (straight through when every
  check is clean, otherwise asks once). Writes script-pr.json. Never merges.
  Use when the user says "automate case 501", "fix the flaky checkout test",
  passes an audit.json batch, or invokes /qa-script-web. Not for reviewing
  someone else's PR (qa-pr-review) or writing cases (qa-test-design).
argument-hint: <case ids, audit.json + batch id, a failing test, or a file path>
---

# QA script: web (Stage 4, Playwright)

Explain things to the user one item at a time, as a question header followed by
**What I did / What it found**. Write PR descriptions plainly.

## Setup

Follow `shared/setup.md` (config `automation.web`, the `test-management`, `tracker` and `docs`
provider notes) and `shared/safety.md`. Work in the repo at `automation.web.repo`.

## Hard rules

- **Only automate scenarios that are in test management.** Every test links an existing case. No
  case, or a case that is incomplete or out of date: **stop** and say so; the user decides whether to
  fix it first (`qa-test-design`). Never invent a scenario the case doesn't describe.
- **No duplicates.** The four checks in Step 2 run for every case id, every time.
- **Re-runnable.** Running a test twice, or after a failed run, must not create duplicate data or
  depend on leftovers: unique names (timestamp or worker index), created in setup, removed in
  teardown.
- **Read-only on test management, the tracker and docs.** Report what should change there; the user
  decides.
- **Never touch the default branch, never force-push without asking, never merge.**
- **Never run against production** (config `production.hosts`, and anything that looks like it). Run
  on the environment the suite's README names for non-production runs.
- **Never print secrets.** Redact values when inspecting env files; keep local env files ignored.
- **Attribution** follows `automation.commit_attribution` (default off: no AI trailer on commits, no
  AI footer on the PR). This is the user's standing choice for their own repos.

## Step 0: load the repo's rules (every time)

They change, so re-read them on the latest default branch: README (contributing, PR rules, safety
sections), CONTRIBUTING, the PR template, lint and formatter config, the timeouts or wait helpers,
the fixtures file, and any agent rules folder (`.cursor/rules`, `.claude/`, `AGENTS.md`). If config
sets `docs.qa_playbook`, re-read it too. Summarise the rules that matter for this change in chat
(see `references/repo-conventions.md` for what to look for). The repo's written rules win over this
skill.

## Step 1: branch hygiene

`git fetch origin`; say whether the user's checkout is behind. Work in a new branch (or worktree)
cut from the latest default branch, with a prefix the repo allows. One new branch per PR; never reuse
one, never stack on an unmerged PR without asking. If the audit batched several cases that need the
same new setup helper, the first PR adds it and later ones stack on it: say so in each PR.

## Step 2: is the scenario valid, and is it already automated?

Report both as short tables before writing code.

**Valid (read-only):**

| Check | Pass when |
|---|---|
| Case exists and is current | Not in a draft suite; steps equal expected results; preconditions filled |
| Behaviour unchanged since the case was written | No later ticket contradicts the expected results; note flags |
| Matches the product rules | The spec or brief agrees with the expected results |
| Reachable in the test environment | Entitlements and flags are on for the suite's test account |

**Already automated? (mandatory, every case id):**
1. By id on the latest default branch: search every case-link call, multi-line aware (ids can be on
   the next line or in an array), and confirm with the runner's `--list`.
2. In flight: search every remote branch for the id.
3. By behaviour: search tests and page objects for the case title and key UI text.
4. Skipped: a `test.skip` or `test.fixme` for it means fix that test, not write a new one.

Any match: **stop** and say where (file:line or branch) and whether to update, fix or leave it.

Outcomes: valid (go), case needs fixing (stop; list the exact fix), no case (stop; suggest
`qa-test-design`), blocked (flag off, behaviour in flux).

## Step 3: learn the neighbourhood

Read the nearest test file, its page objects and components, the API clients, the fixtures, the
timeout helpers, and the last few commits in the area (`git log --oneline -- <path>`). Reuse existing
page objects and test ids. Don't invent new patterns.

## Step 4: write it

- **Locators:** test id, then role and name, then label, then text, then `.nth()` with a comment.
  Never framework-generated ids or class chains. Where copy may change, prefer test ids and say so.
- **Assertions:** web-first (`await expect(locator)...`); a visibility assertion before every hidden
  assertion; throw on null; assert what the feature guarantees, not derived values.
- **Waits:** no fixed sleeps; use the repo's named timeout tiers.
- **Structure:** follow the repo's page-object rules (typically no raw locators in specs and no
  assertions in page objects).
- **Setup and teardown through the API**, scoped to the tests that need them; teardown best-effort
  and logged, never silently swallowed.
- **Case link:** the repo's convention (a reporter wrapper, a title suffix, or an annotation). Steps
  in the test follow the case's steps in order, each ending with its expected result.
- Keep the blast radius small: prefer new feature-only files over editing shared helpers.

## Step 5: verify (report real output)

1. Typecheck. Compare against the default branch so pre-existing errors aren't blamed on this change.
2. `--list`: the test count changed by exactly what you added.
3. Run the new or changed tests with retries off on the non-production environment, then the set the
   change reaches (`--only-changed` against the default branch, or the repo's equivalent). Above
   `automation.web.full_regression_threshold` tests reached (default 50), tell the user a full
   regression is required.
4. **Control:** change one expectation, confirm the test fails at that line, restore the file byte for
   byte.
5. Lint the changed files.

After a fix for specific failures, rerun those first, then the full affected set. If a run is
killed, run the repo's global teardown (if it has one) before the next run, and never run two local
runs in the same checkout at once.

Classify failures by signature: timeouts are usually environment; strict-mode, not-found and missing
files are usually code. Say what passed and what didn't.

## Step 6: walk the user through it

Question headers, each with What I did / What it found: what it covers (which case), how it works,
how it was verified (real results), risks and limits.

## Step 7: commit, push and PR

**Clean means all of these hold:**
- the Step 5 run finished on the latest code and every target test passed (a failure counts as
  resolved only if it has a known environment signature and its rerun passed; say so);
- the control failed at the changed line and the file is restored;
- typecheck and lint are clean on the changed files; tests reached are at or below the threshold;
- the branch is fresh from the default branch with an allowed prefix, merges cleanly, and only the
  intended files are staged (no env files, no strays);
- nothing waits on the user: no case fix, no product bug to decide, no scope change, no edit to shared
  files outside the feature, no unexplained flake.

With `automation.web.pr_mode: straight_through` and a clean result: walk through it, then commit,
push and open the PR in the same turn and report the link. Otherwise, or with `pr_mode: ask`: stop and
ask once, naming any issue; one yes covers commit, push and PR together.

**Proof before any PR:** never open one until the Step 5 run has finished and its real result is in
the Testing section. PR title, body and commit style: `references/pr-style.md` and the repo's
template. Posting review replies or comments always needs a yes.

## Step 8: record and hand back

Write `script-pr.json` (schema `schemas/script-pr.schema.json`) next to `audit.json`, with each
case's outcome, first and final run, the control result and the verification block. End with a note
the user can paste: which cases are now automated, which tests were fixed, and the changes they may
want in test management (automation field, tags, case fixes). Don't make those changes. If a
`qa-review-request` skill is installed, offer it for the new PR.
