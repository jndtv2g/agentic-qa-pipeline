# CLAUDE.md: agentic-qa-pipeline

Context for Claude Code when working **on** this repo (building the skills, schemas, packages and
evals). For running the pipeline against an app, install the plugin and use `/qa-pipeline`.

## What this repo is

A provider-agnostic, human-in-the-loop QA pipeline packaged as a Claude Code plugin:

1. **Stage 1, spec ingestion and case design:** ticket to structured test cases, synced to test
   management. Gate: the user approves the cases.
2. **Stage 2, functional execution:** run cases with Playwright MCP (web) or Maestro (mobile); record
   results, evidence and bugs. Gates before every outward write.
3. **Stage 3, post-pass audit:** score passed cases for automation ROI, selector readiness, flake
   risk and feasibility.
4. **Stage 4, script generation and PR:** deterministic Playwright (TypeScript) or Maestro (YAML)
   that follows the target repo's patterns, verified, then a PR. Gate: human code review before merge.

Plus eval harnesses (`packages/evals`) that measure skill accuracy and catch regressions after skill
edits or model upgrades.

## Layout

- `skills/<name>/SKILL.md`: the skills (plugin layout; `.claude/skills` symlinks here for local dev)
- `providers/<role>/<name>.md`: one note per tool; skills only ever name roles
- `config/qa-pipeline.config.example.yaml`: per-fork provider choice, environments, conventions, gates
- `schemas/`: JSON contracts for artifacts passed between stages
- `packages/`: pnpm workspace (`playwright-suite`, `maestro-suite`, `evals`), shared `tsconfig.base.json` and `eslint.config.mjs`
- `hooks/`: plugin hook that validates handoff artifacts on write (also wired in `.claude/settings.json`)
- `scripts/`: `check-skills.sh`, `scrub-check.sh`, `install-local.sh`

## Rules when editing this repo

1. **Provider-agnostic.** No product names, URLs or tool prefixes in skills. Put them in a provider
   note; discover tools with ToolSearch, never a hard-coded prefix.
2. **Nothing proprietary.** No company, product, people, ticket keys, org/project/channel ids or
   internal links. Examples are synthetic. `scripts/scrub-check.sh` must pass before any push.
3. **Hard safety rules stay hard-coded** in every skill, not in config: never sign in or type secrets
   for the user, never target production, ask before outward writes, human review before merge.
4. **Artifacts, not prose, between stages.** Every handoff is JSON validated against `schemas/`.
5. **Deterministic automation.** Locators: test id, then role + name, then text. Web-first assertions,
   named timeout tiers, no fixed sleeps, API setup and teardown, unique data per run.
6. **Small, reviewable changes.** Present a plan and diff summary before multi-file refactors.
7. **No em dashes** in anything written here (the check warns; `--strict` fails).
