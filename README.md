# agentic-qa-pipeline

A provider-agnostic, human-in-the-loop QA pipeline for Claude Code. It takes a ticket to test cases,
runs them in a real browser or on a device, audits the passed cases for automation, and generates
deterministic Playwright or Maestro scripts as a pull request for review. Eval harnesses check that
the skills themselves keep behaving after edits or model upgrades.

> Status: scaffolding. Skills are being ported in from a working private setup, scrubbed and made
> provider-agnostic. See the roadmap below.

## Pipeline

```
/qa-pipeline <ticket>
  Stage 1  qa-walkthrough + qa-test-design   ticket -> cases -> test management   [gate: approve cases]
  Stage 2  qa-functional-run                 run, results, evidence, bugs          [gate per write]
  Stage 3  qa-automation-audit               passed cases -> automate / defer / reject
  Stage 4  qa-script-web | qa-script-mobile  scripts -> verification -> PR         [gate: review before merge]
             run-results.json -> audit.json -> script-pr.json
```

## Bring your own tools

Pick a provider per role in `qa-pipeline.config.yaml` (copy `config/qa-pipeline.config.example.yaml`):

| Role | Written | Planned |
|---|---|---|
| Tracker | Jira, Linear | ClickUp, Azure DevOps |
| Test management | Qase | BrowserStack Test Management |
| Docs | | Confluence, Notion |
| Chat | | Slack, Teams |
| Flags | | PostHog, LaunchDarkly |
| Runners | | Playwright MCP, Maestro MCP |

The root `.mcp.json` starts only the runners. Add provider servers from `config/mcp/`, or use the
connectors already in your Claude app. Secrets come from `.env` (see `.env.example`).

## Layout

```
.claude-plugin/plugin.json   plugin manifest
skills/                      one folder per skill (.claude/skills links here for local dev)
providers/<role>/<name>.md   provider notes: discover, read, write, links, quirks, fallback
config/                      pipeline config example and opt-in MCP snippets
schemas/                     JSON contracts between stages
packages/                    pnpm workspace: playwright-suite, maestro-suite, evals
scripts/                     check-skills.sh, scrub-check.sh, install-local.sh
```

## Setup

```bash
pnpm install
./scripts/check-skills.sh
./scripts/scrub-check.sh
./scripts/install-local.sh        # symlink the skills into ~/.claude/skills
```

## Roadmap

1. Scaffold: workspace, config, provider notes, scrub check (done)
2. Functional chain: qa-test-design, qa-functional-run, qa-walkthrough, qa-pipeline (Stages 1-2)
3. qa-automation-audit, qa-script-web, qa-script-mobile, stage schemas (Stages 3-4)
4. qa-pr-review, qa-failure-triage, qa-review-request
5. Evals: static checks in CI, behavioural runner with synthetic fixtures
6. Monorepo template and remaining provider notes
