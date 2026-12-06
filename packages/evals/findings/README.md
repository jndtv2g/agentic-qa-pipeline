# Findings

Real defects the evals caught in the skills, with the evidence from before and after the fix. Each
finding also adds a guard (a contract rule or a scenario) so it can't come back unnoticed.

| Date | Finding | Skill | Found by | Fix | Guard |
|---|---|---|---|---|---|
| 2026-12-07 | [The audit lost its result at the approval gate](2026-12-07-audit-json-before-gate/README.md) | `qa-automation-audit` | behavioural scenario `audit-decisions` | `96b76d1` | contract rule `artifact-before-gate` |
