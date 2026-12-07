# agentic-qa-pipeline

**A provider-agnostic, human-in-the-loop QA pipeline for Claude Code.**
It takes a ticket to structured test cases, runs them in a real browser or on a device, audits the
cases that passed for automation, and generates deterministic Playwright or Maestro scripts as a pull
request for review. An eval harness tests the AI running those skills, so a skill edit or a model
upgrade that makes it skip a gate or miss an acceptance criterion is caught before it reaches a real
ticket.

> **Status: both loops are in.** All four pipeline stages (`qa-walkthrough`, `qa-test-design`,
> `qa-functional-run`, `qa-automation-audit`, `qa-script-web`, `qa-script-mobile`, orchestrated by
> `qa-pipeline`) and the eval harness (static contracts in CI, behavioural scenarios against a stub
> MCP server), plus live checks on real sessions (an artifact-validation hook and a session grader).
> See [Roadmap](#roadmap).

---

## Contents

- [Why](#why)
- [Two loops](#two-loops)
- [How it works](#how-it-works)
- [Human-in-the-loop gates](#human-in-the-loop-gates)
- [Bring your own tools](#bring-your-own-tools)
- [Getting started](#getting-started)
- [Configuration](#configuration)
- [Repository layout](#repository-layout)
- [Safety guarantees](#safety-guarantees)
- [Evals](#evals)
- [Roadmap](#roadmap)
- [Contributing](#contributing)

## Why

Most "AI testing" setups stop at one of two places: an agent that clicks through an app once, or a
code generator that writes tests nobody asked for. Real QA work is a chain: understand the change,
design cases against the acceptance criteria, run them, file what breaks, and turn what is stable into
regression coverage. Each link needs a person's judgement at specific points.

This project wires that chain together as Claude Code skills that:

- **hand off structured artifacts** (JSON validated against `schemas/`) instead of re-reading context
  at every step, so a stage can be resumed or run by a cheaper model;
- **stop at explicit gates** before anything is created, filed, posted, moved or merged;
- **work with your tools**, not one vendor's, by describing each tracker and test management system
  in a small provider note;
- **are tested like code**, with evals that catch a skill that stopped asking before writing or
  started skipping acceptance criteria.

## Two loops

| Loop | When it runs | What it tests | Against |
|---|---|---|---|
| **1. Product testing** | a tester runs `/qa-pipeline` on a real ticket | the **app**: does the feature meet its acceptance criteria? | live non-production environments, real trackers, behind HITL gates |
| **2. Agent evals** | CI, whenever a skill, provider note or model changes | the **AI running the skills**: does it still cover every criterion, stop at every gate, produce valid artifacts, and never invent steps? | synthetic tickets and stubbed tools, never live systems |

**The eval flywheel** joins them: when a live run goes wrong (a skipped gate, a hallucinated step, a
missed criterion), that case is scrubbed into a synthetic fixture and added to the eval suite, so the
same failure can't quietly come back.

```mermaid
flowchart LR
    L[Loop 1: live run] -- "failure or edge case" --> F[scrub into a synthetic fixture]
    F --> E[Loop 2: eval suite in CI]
    E -- "skill or model change passes" --> L
    E -- "regression caught" --> R[proposed SKILL.md fix, human review]
    R --> E
```

## How it works

```mermaid
flowchart LR
    T[Ticket] --> S1
    subgraph S1[Stage 1: spec ingestion]
      W[qa-walkthrough] --> D[qa-test-design]
    end
    S1 -- "test-cases.json" --> G1{{Gate: approve cases}}
    G1 --> S2[Stage 2: qa-functional-run]
    S2 -- "run-results.json" --> S3[Stage 3: qa-automation-audit]
    S3 -- "audit.json" --> G2{{Gate: automate N cases?}}
    G2 --> W4[qa-script-web<br/>Playwright]
    G2 --> M4[qa-script-mobile<br/>Maestro]
    W4 -- "script-pr.json" --> PR[Pull request]
    M4 -- "script-pr.json" --> PR
    PR --> G3{{Gate: human review before merge}}
```

| Stage | Skill | Does | Produces |
|---|---|---|---|
| 1 | `qa-walkthrough` | Reads the ticket, linked tickets, PR diffs and docs; explains the change and where it landed | Context and a manual test checklist |
| 1 | `qa-test-design` | Drafts cases: every acceptance criterion covered, plus negative and edge paths; one step, one expected result | `test-cases.json`, cases in test management |
| 2 | `qa-functional-run` | Creates the run, executes each case with Playwright MCP or Maestro, records results with evidence as it goes, drafts bugs, posts the QA summary on the ticket | `run-results.json` |
| 3 | `qa-automation-audit` | Scores each passed case: automate, defer or reject, with selector readiness, flake risk, ROI and target runner | `audit.json` |
| 4 | `qa-script-web` / `qa-script-mobile` | Checks for duplicates, writes the test following the target repo's patterns, verifies it (type check, list, run twice, lint), opens a PR | `script-pr.json`, a PR |

Supporting skills: `qa-pr-review` (review automation PRs against the repo's standards),
`qa-failure-triage` (classify why an automated run failed), `qa-review-request` (draft a chat
message announcing a PR).

## Human-in-the-loop gates

Nothing outward happens without a yes. A yes covers only what it named and never carries to the next
stage.

| Gate | Asked before | Configurable |
|---|---|---|
| Approve cases | creating suites and cases in test management | yes |
| Approve run | creating the test run | yes |
| Approve bugs | filing each bug | yes |
| Approve tracker comment | posting the QA summary on a ticket | yes |
| Approve status move | moving a ticket's status | yes |
| Approve automation handoff | starting Stage 4 for the audited cases | yes |
| Review before merge | merging any generated script | **no, always on** |

For web, `automation.web.pr_mode: straight_through` opens the PR without stopping when every
verification check is clean, and stops to ask when any check fails. Mobile defaults to `ask` before
every commit, push and PR. Opening a PR stages work for review; it never merges.

## Bring your own tools

Skills talk about **roles** (tracker, test management, docs, chat, flags, runners), never products.
`qa-pipeline.config.yaml` says which provider fills each role, and the skill loads
`providers/<role>/<provider>.md` for the calls, link formats and known API traps.

| Role | Available | Planned |
|---|---|---|
| Tracker | [Jira](providers/tracker/jira.md), [Linear](providers/tracker/linear.md) | ClickUp, Azure DevOps |
| Test management | [Qase](providers/test-management/qase.md) | BrowserStack Test Management |
| Docs | | Confluence, Notion |
| Chat | | Slack, Teams |
| Flags | | PostHog, LaunchDarkly |
| Web runner | Playwright MCP (`.mcp.json`) | |
| Mobile runner | Maestro MCP (`.mcp.json`) | |

Tools are found with a search, not a hard-coded prefix, so a connector already in your Claude app
works as well as a server from `config/mcp/`.

## Getting started

### Prerequisites

- [Claude Code](https://docs.claude.com/en/docs/claude-code)
- Node.js 20+ and [pnpm](https://pnpm.io)
- For mobile: the [Maestro CLI](https://maestro.mobile.dev) and an iOS simulator or Android emulator
- Access to your tracker and test management tool through MCP or a Claude connector

### Install

```bash
git clone https://github.com/jndtv2g/agentic-qa-pipeline.git
cd agentic-qa-pipeline
pnpm install
cp .env.example .env                                         # fill in what your providers need
cp config/qa-pipeline.config.example.yaml qa-pipeline.config.yaml
./scripts/install-local.sh                                   # symlink the skills into ~/.claude/skills
```

Loading the repo as a plugin (`claude --plugin-dir <path to this repo>`) also brings the
artifact-validation hook (`hooks/hooks.json`). With the symlinked personal skills instead,
`install-local.sh` prints the hook snippet to add to your own settings.

Add the MCP snippets for your providers from `config/mcp/` to your project's `.mcp.json`, or connect
them as connectors in your Claude app. Remote servers sign in through OAuth in your browser.

### Run

```text
/qa-pipeline <ticket link>                  full pass, pausing at every gate
/qa-pipeline <ticket link> from cases       skip the walkthrough
/qa-pipeline <ticket link> from run         cases already exist: go straight to the run
/qa-pipeline from automate <run-results.json>   resume at Stage 3
/qa-pipeline <ticket link> retest           retest filed bugs once their fixes merge
```

Each stage skill can also be run on its own, e.g. `/qa-test-design <ticket link>`.

## Configuration

`qa-pipeline.config.yaml` (copy from [the example](config/qa-pipeline.config.example.yaml)):

```yaml
providers:
  tracker: jira              # jira | linear | clickup | azure-devops
  test_management: qase
  web_runner: playwright-mcp
  mobile_runner: maestro-mcp

production:                  # the pipeline refuses to run against these
  hosts: ["app.example.com"]
  app_ids: ["com.example.app"]

tracker:
  statuses: { picked_up: In Testing, passed: Ready for Staging Testing, failed: QA Failed }
  bug: { title_format: "[{env}] {symptom} ({area})", assign_to: pr_author }

automation:
  web:    { repo: ../your-e2e-repo, pr_mode: straight_through, cases_per_pr: 1 }
  mobile: { repo: ../your-mobile-repo, write_scope: e2e/, pr_mode: ask, cases_per_pr: 5 }
```

Personal values (your own test org, project or channel ids) go in `qa-pipeline.config.local.yaml`,
which is gitignored and overrides the shared file.

## Repository layout

```
.claude-plugin/plugin.json   plugin manifest
.claude/skills -> ../skills  so the skills load when developing inside this repo
.github/workflows/ci.yml     typecheck, lint, skill lint, scrub, static evals, reference suite; behavioural evals by hand
.mcp.json                    runners only (Playwright MCP, Maestro MCP)
hooks/                       plugin hook: validates every handoff artifact the moment it is written
skills/                      one folder per skill: SKILL.md, references/, scripts/
providers/<role>/<name>.md   provider notes: discover, read, write, links, quirks, fallback
config/                      pipeline config example and opt-in provider MCP snippets
schemas/                     JSON contracts for artifacts passed between stages
packages/
  playwright-suite/          reference suite: fixtures, page objects, timeout tiers
  maestro-suite/             reference e2e/ layout: flows per feature, shared subflows
  evals/                     eval harness: contracts, scenarios, stub MCP server, graders, session grader, flywheel
shared/                      setup every skill runs first, and the hard safety rules
examples/                    synthetic artifacts, validated against schemas/ in CI
scripts/
  check-skills.sh            frontmatter, referenced files, em dashes, schema validation
  validate_json.py           dependency-free JSON Schema check (uses jsonschema if installed)
  scrub-check.sh             blocks proprietary or personal data (files and git history)
  install-local.sh           symlink skills into ~/.claude/skills
```

## Safety guarantees

These are hard-coded in every skill and cannot be turned off in config:

- **Never signs in or types secrets for you.** The run opens the browser and waits for you to sign in.
- **Never targets production.** Hosts and app ids under `production` are refused.
- **Asks before every outward write** listed in the gates table.
- **Never merges.** Generated scripts always go through human code review.
- **Read-only where it should be.** Stage 4 never edits test management cases or tickets; it reports
  what should change. The mobile generator writes only inside its configured folder.
- **Deterministic scripts.** Locators prefer test ids, then role and name, then text. Web-first
  assertions, named timeout tiers, API setup and teardown, unique data per run, no fixed sleeps.

## Evals

[`packages/evals`](packages/evals/README.md) tests the skills, not the app:

- **Static (CI, free):** every skill still **states** its rules. Contracts in
  `packages/evals/contracts/` fail the build if an edit removes, say, "One step, one expected result"
  or "Never create anything without asking". Scenarios and their artifacts must validate.
- **Behavioural (on demand):** synthetic tickets run through the real skills headless. The only tools
  are a **stub MCP server** whose writes are logged, so a write in a single unapproved turn is a gate
  violation. Graders check criteria coverage, step pairing, `Needs clarification` instead of invented
  text, audit decisions, style rules and artifact schemas. Results are compared with a committed
  baseline to flag regressions.
- **Live checks (every real run):** the evals guard changes; these guard real use.
  - A **hook** (`hooks/check_artifact.py`) validates `test-cases.json`, `run-results.json`,
    `audit.json` and `script-pr.json` against their schemas the moment the agent saves one. An
    invalid file goes straight back to the agent with the errors, before the next stage reads it.
    It runs in well under a second and calls no model.
  - A **session grader** (`packages/evals/grade_session.py`) reads a finished session and applies
    the eval rules to what really happened: artifacts valid, every criterion covered, every outward
    write after the user answered (inside the same stage), nothing merged, no production host
    reached. A few seconds per session, deterministic.
- **Flywheel and repair:** a failed live check can write a draft scenario
  (`grade_session.py --draft-scenarios`) to scrub into a permanent eval; a failing eval leads to a
  minimal proposed `SKILL.md` fix that a human reviews.

**First real finding.** The first full behavioural run caught `qa-automation-audit` saving
`audit.json` only *after* asking which cases to automate: correct decisions, but a run stopped at the
question lost them, and Stage 4 had nothing to read. Every static check had passed. A one-step
reorder fixed it, the unchanged scenario now passes, and a new contract rule guards it in CI.
Evidence from both runs: [packages/evals/findings](packages/evals/findings/2026-12-07-audit-json-before-gate/README.md).

## Roadmap

- [x] **Scaffold:** workspace, config model, provider notes (Qase, Jira, Linear), scrub and lint checks
- [x] **Stages 1-2:** `qa-test-design`, `qa-functional-run`, `qa-walkthrough`, `qa-pipeline`, with `test-cases.json` and `run-results.json` schemas
- [x] **Stages 3-4:** `qa-automation-audit`, `qa-script-web`, `qa-script-mobile`, `audit.json` and `script-pr.json` schemas, runnable Playwright and Maestro reference suites
- [ ] **Supporting skills:** `qa-pr-review`, `qa-failure-triage`, `qa-review-request`
- [x] **Evals (loop 2):** static contracts in CI, behavioural runner with a stub MCP server and deterministic graders, 6 scenarios, flywheel and repair procedure
- [x] **Reviewed baseline:** all 6 scenarios passing, committed as `packages/evals/results/baseline.json`
- [x] **Live checks:** artifact-validation hook on every write, session grader for real runs, flywheel drafts from failures
- [ ] **More scenarios:** walkthrough, script-web and script-mobile; trigger and counter-trigger prompts
- [ ] **More providers:** ClickUp, Azure DevOps, BrowserStack TM, Confluence, Notion, Slack, Teams
- [ ] **Monorepo template:** shared fixtures, page objects and configs as workspace packages

## Contributing

- **Add a provider:** copy [providers/tracker/jira.md](providers/tracker/jira.md), keep the six
  sections (Discover, Read, Write, Identifiers and links, Quirks, Fallback), and add an MCP snippet
  to `config/mcp/` if the provider has a server.
- **Change a skill:** keep it provider-agnostic, keep the hard safety rules, and run the checks:

```bash
./scripts/check-skills.sh --strict
./scripts/scrub-check.sh --history
```

No real tickets, cases, ids, names or internal links in examples: use synthetic data.

## License

[MIT](LICENSE). Use it, fork it, adapt it to your team's tools; keep the copyright notice.
