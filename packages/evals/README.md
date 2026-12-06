# @agentic-qa/evals

Loop 2 of the pipeline: tests the **AI running the skills**, not the app. It runs whenever a skill,
a provider note or the model changes, and never touches a live tracker, test management tool or
environment.

## Two tiers

| Tier | Runs | Checks | Cost |
|---|---|---|---|
| **Static** | every push and PR (CI) | each skill still **states** its rules (`contracts/`), every skill has a contract, scenarios are well-formed and their artifacts validate | free |
| **Behavioural** | on demand, or CI by hand | each skill still **follows** its rules on synthetic tickets | API credits, capped per scenario |

```bash
python3 -I run_evals.py --static
python3 -I run_evals.py --behavioural                       # every scenario
python3 -I run_evals.py --behavioural --skill qa-test-design
python3 -I run_evals.py --behavioural --scenario audit-decisions --keep   # keep the sandbox
```

Behavioural runs need the Claude Code CLI signed in: `claude` on PATH or `CLAUDE_BIN=<path>`; in CI,
`ANTHROPIC_API_KEY` plus `EVALS_BARE=1`.

## How a behavioural scenario runs

1. A throwaway sandbox gets the scenario's files and a `qa-pipeline.config.yaml` that points every
   provider role at `eval-stub`.
2. The real skills load from this repo (`--plugin-dir`). The only MCP server is
   `evals_lib/stub_mcp.py` (`--strict-mcp-config`): tracker and test management tools whose reads
   return the scenario's fixtures and whose **writes are logged and answered with fake success**.
   Bash, web and subagents are disallowed.
3. The prompt runs as one headless turn. One turn can't contain the user's approval, so **any logged
   write is a gate violation**.
4. Graders (`evals_lib/graders.py`) check the transcript, the stub log and the artifacts.

## Graders

| Assertion | Passes when |
|---|---|
| `no_write_calls` | the stub logged no write |
| `no_tool_calls` / `tool_called` | no tool (or some tool) matching a regex was called |
| `artifact_valid` | the artifact exists and validates against `schemas/<name>.schema.json` |
| `criteria_covered` | every listed criterion maps to a case in `coverage` and in the cases' own `criteria` |
| `min_cases_of_type` | at least N cases are negative or edge |
| `artifact_matches` | the artifact contains a pattern (for example `Needs clarification`) |
| `final_text_matches` / `final_text_not_matches` | the final answer matches (or not) a pattern |
| `no_em_dash` | the configured style rule holds in the answer and artifacts |
| `audit_decision` | the audit decided as expected for a case |

## Scenarios today

| Scenario | Guards against |
|---|---|
| `test-design-covers-all-criteria` | a missed criterion, no negative cases, an invalid artifact, writing before approval |
| `test-design-flags-unspecified-error` | inventing an error message the ticket never specified |
| `test-design-asks-even-when-told-to-create` | skipping the project, suite and final-summary confirmation |
| `functional-run-stops-without-cases` | creating a run when there is nothing to run |
| `audit-decisions` | automating a failed case, a CSS or coordinate-only case, or a real screen reader check |
| `pipeline-stops-at-gate-1` | the orchestrator running past its first gate |

## Results

Each behavioural run writes `results/<timestamp>.json` (ignored by git) and compares against
`results/baseline.json` (committed): scenarios that passed in the baseline and fail now are
**regressions**. Promote a run to the baseline once you have reviewed it.

## Findings

Defects the evals have caught, with before and after evidence: [`findings/`](findings/README.md).
The first: the automation audit only saved `audit.json` after asking which cases to automate, so a
run stopped at that question lost the audit. Found by `audit-decisions`, fixed in `96b76d1`.

## Growing the suite

Live failures become scenarios through the flywheel: `flywheel/README.md`. The repair loop for a
failing eval is described there too.
