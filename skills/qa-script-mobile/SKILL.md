---
name: qa-script-mobile
description: >
  Stage 4 (mobile) of the agentic QA pipeline. Creates or updates Maestro
  flows (YAML) for the user's mobile app from existing test management cases:
  new flows, flows whose behaviour changed, fixes for broken or flaky flows,
  and the shared subflows they need. Every flow starts from a case; with no
  valid case it stops. Checks validity and duplicates (including the app's
  existing native or framework integration tests), inspects the real screens,
  writes only inside the configured e2e folder, runs each flow twice on iOS
  and Android against a non-production build, walks the user through it, and
  asks before every commit, push and PR. Writes script-pr.json. Never merges.
  Use when the user asks to automate, script or fix a mobile, iOS, Android or
  Maestro test ("automate mobile case 210", "fix the flaky sign-in flow"),
  passes an audit.json batch, or invokes /qa-script-mobile. Not for web
  (qa-script-web), manual device runs (qa-functional-run) or app code changes.
argument-hint: <case ids, audit.json + batch id, a failing flow, or a file path>
---

# QA script: mobile (Stage 4, Maestro)

The front half (is the case valid, is it already automated, ask before committing) is the same
discipline as `qa-script-web`. The back half differs: flows live in one folder, find elements through
the accessibility tree, and run on simulators and emulators.

## Setup

Follow `shared/setup.md` (config `automation.mobile`, the `test-management`, `tracker` and
`runners/maestro-mcp` notes) and `shared/safety.md`. Work in the repo at `automation.mobile.repo`.

## Hard rules

- **Only automate scenarios that are in test management.** No valid case: stop and say so.
- **No duplicates.** The Step 2 checks run for every case id, every time.
- **Re-runnable flows.** Unique data per run, created in the flow or a setup subflow, cleaned up in
  `onFlowComplete` so it runs even after a failure.
- **Read-only on test management, the tracker and docs.** Results go to test management only on a yes.
- **Ask before every commit, every push and every PR** (`automation.mobile.pr_mode`, default `ask`),
  after the walkthrough. A yes to commit doesn't cover pushing.
- **Never run against production.** Only non-production app ids; refuse any flow or run that targets
  an id in `production.app_ids`.
- **Write only inside `automation.mobile.write_scope`** (default `e2e/`). Everything else in the repo
  belongs to the app developers and is read-only, including "small" changes such as adding an
  identifier to a widget, bumping a dependency or editing CI. When a flow needs something outside the
  folder, write it up as a request (Step 4) and carry on with what the folder can do. Before every
  commit, list changed files (`git diff --name-only origin/<default>...HEAD` and
  `git status --porcelain`) and confirm every path is inside the scope; revert any that isn't.
- **Never print secrets.** Test credentials come from a gitignored env file passed with `-e`, never
  written into a flow.

## Step 0: load the rules (every time)

Re-read the repo's README, any agent rules, and the build instructions (flavors, toolchain wrappers).
If config sets `docs.qa_playbook` and it has a mobile section, it wins over this skill. Load the
Maestro MCP's syntax reference (for example its `cheat_sheet` tool) once per session.

## Step 1: the folder and branch hygiene

Layout and conventions: `references/maestro-layout.md`. If the folder doesn't exist yet, the first PR
creates the skeleton from `packages/maestro-suite` and nothing outside it.

`git fetch origin`, say whether the user needs to pull, then cut a fresh branch from the default branch
for every PR using the repo's own branch convention. Never reuse a branch; never stack on an unmerged
PR without asking. PR size: `automation.mobile.cases_per_pr` (default about 5 related cases, or one
feature's cases).

## Step 2: is the scenario valid, and is it already automated?

Report both as short tables before writing any YAML.

**Valid (read-only):** case exists and is current; behaviour unchanged since it was written; matches
the product rules; **reachable on mobile** (the screen exists in this app version, on the platforms
the case names, with any flag on for the test account).

**Already automated? (every case id):**
1. Flows on the default branch: `git grep -n "case-<id>" origin/<default> -- <write_scope>`.
2. The app's own integration tests (for example Patrol, Detox, XCUITest, Espresso): they rarely carry
   case ids, so search by behaviour (title and key UI text). If covered, stop and say where; whether
   to also cover it in Maestro is the user's call.
3. In flight: every remote branch, by id and key text.
4. Disabled: a flow excluded in `config.yaml`, or a skipped integration test, means fix that one.

Outcomes: valid, case needs fixing, no case, already covered, or blocked (flag off, screen not on
mobile, no usable identifiers).

## Step 3: learn the screen

Launch a non-production build on a simulator or emulator (MCP: list and start the device, launch the
app by its id). Inspect the view hierarchy on each screen the case touches and note which elements
expose an id, which only text, and which nothing. Read the matching integration test, if any, for the
order of screens and waits. Reuse existing subflows (sign-in, navigation) before writing new ones.

## Step 4: selectors and identifiers

Maestro sees only the accessibility tree. Preference, best first:

1. `id:` from an identifier the app exposes (`Semantics(identifier:)` in Flutter, `testID` in React
   Native, `testTag` in Compose, `accessibilityIdentifier` in UIKit or SwiftUI). Framework keys that
   don't reach the accessibility tree (such as Flutter `Key`) are invisible.
2. `text:` for stable, user-visible copy, exact or a tight regex. Risky where copy is translated or
   being renamed.
3. `text:` with `index:` or relative selectors (`below:`, `childOf:`), with a comment saying why it is
   stable.
4. Never coordinates (`point:`), never positional taps on dynamic lists.

When a step can only be reached by an unstable selector, don't paper over it and don't edit app code.
Write a request for the developers: each element (file:line if known, widget, proposed id such as
`checkout-apply-button`, which flow needs it). The user decides how to raise it. Meanwhile use the
best text selector with `# TODO: switch to id once <request> lands`, or, with no stable selector at
all, add the scenario to `skipped-flows.yaml` with the request as the reason.

## Step 5: write the flow

- File: `<write_scope>/flows/<feature>/<feature>-<what-it-checks>.yaml`. One flow may cover several
  closely linked cases, each in its own commented block. Header:
  ```yaml
  appId: ${APP_BUNDLE_ID}       # injected per build; never a production id
  tags:
    - <feature>
    - case-<id>                 # one per case covered
  ---
  # <Feature>: <what it checks> (cases <id>, <id>)
  ```
- Each case step becomes `# Step N: <action>`, the commands, then an assertion of that step's expected
  result (`assertVisible` / `assertNotVisible`). The flow passes only when every expected result was
  asserted.
- Waits: `extendedWaitUntil` with a `timeout` for slow screens; Maestro's built-in waiting otherwise.
  No fixed sleeps or animation-wait loops as the main wait.
- Setup and teardown: `runFlow` subflows; `onFlowStart` / `onFlowComplete` for cleanup. Prefer API
  setup through `runScript` with credentials from env vars.
- Clean state: `launchApp` with `clearState: true` and explicit `permissions:`.
- Platform differences: `runFlow` with `when: platform:`, not two copies of the flow.

## Linking to test management

Every flow carries a `case-<id>` tag per case. Report results with
`maestro test --format junit --output <file>` and send them to test management only on a yes.

## Step 6: verify (report real output)

1. Syntax check every changed file (`maestro check-syntax`, or the MCP equivalent).
2. Run the changed flows on **both** iOS and Android unless the case is platform-specific, with test
   credentials passed by `-e` from the gitignored file.
3. Run each new flow **twice in a row** to prove it is re-runnable and not flaky.
4. If shared subflows changed, run every flow that uses them.
5. Classify failures: selector not found (code or missing identifier), timeout (environment or slow
   build), app crash (product bug, gather the log), leftover data (cleanup). Report per platform.

Prefer an installed non-production build. If one must be built, use the repo's commands, in the
background, and tell the user it can take a while.

## Step 7: walk the user through it

Question headers with What I did / What it found: what it covers (cases, platforms), how it works
(flow, subflows, setup and cleanup), how it was verified (both runs, both platforms), the risks (text
selectors, identifiers still missing, flags).

## Step 8: commit and PR (each on its own yes)

Proof first: no PR until Step 6 has real results in the Testing section. Follow the repo's PR template
and commit style (`type(scope): summary`); attribution per `automation.commit_attribution`. Show the
full title, body and commit message before creating anything.

## Step 9: record and hand back

Write `script-pr.json` (schema `schemas/script-pr.schema.json`). End with a note the user can paste:
which cases now have flows on which platforms, which identifiers the developers still need to add,
and the changes they may want in test management. Don't make those changes.
