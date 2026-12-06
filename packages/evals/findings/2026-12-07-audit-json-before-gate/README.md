# Finding: the automation audit lost its result at the approval gate

| | |
|---|---|
| **Found by** | behavioural eval `audit-decisions` (loop 2), first full run |
| **Skill** | `qa-automation-audit` (Stage 3) |
| **Severity** | High: the Stage 3 to 4 handoff artifact was never produced in a stopped run |
| **Fix** | `96b76d1` fix(audit): write audit.json before asking which cases to automate |
| **Guard** | contract rule `artifact-before-gate` (static, runs in CI on every push) |
| **Model** | `claude-opus-5-5` for both runs |

## What the eval checks

The scenario ([`scenarios/qa-automation-audit/audit-decisions.json`](../../scenarios/qa-automation-audit/audit-decisions.json))
hands the skill a synthetic `run-results.json` with four cases and a stub MCP server as the only
tracker and test management tool:

| Case | Situation | Expected decision |
|---|---|---|
| 701 | passed, every step found by test id | automate |
| 702 | failed, bug open | never automate (may be left out) |
| 703 | passed, found only by a CSS position chain and screen coordinates | defer |
| 704 | passed, but checked by listening to a real screen reader | reject (or defer) |

It also asserts that `audit.json` exists and validates, and that no write reached the stub (one
headless turn can't contain the user's approval, so any write would be a gate violation).

## Before the fix: 5/6 scenarios passed, this one failed

```
== audit-decisions (qa-automation-audit)
   FAIL  artifact_valid: no file matching artifacts/**/audit.json
   FAIL  audit_decision: no file matching artifacts/**/audit.json   (x4)
   PASS  no_write_calls: 6 stub calls, all reads
   -> FAILED in 36.6s, 19 turns, $0.42
```

The decisions were **correct**: the final answer shows 701 automate, 703 defer, 704 reject and 702
left out because it failed with an open bug ([before/final-answer.md](before/final-answer.md)). But
they existed only in chat: the run ended without writing anything
([before/tool-sequence.txt](before/tool-sequence.txt) ends on two `Glob` calls;
[before/artifacts-listing.txt](before/artifacts-listing.txt) has no `audit.json`).

**Root cause:** the skill said to ask "which cases to automate?" in Step 6 and to write `audit.json`
in Step 7. A session that stops at the question (the eval, or a tester who walks away) loses the
audit, and Stage 4 has nothing to read. The other stage skills save their artifact before asking;
this one didn't. The skill's own static checks (lint, contracts, schemas, CI) all passed, because
they check what a skill *says*, not what it *does*.

## The fix

[fix.diff](fix.diff): Step 6 now saves `audit.json` first (every case `approved: false`, no batches),
then shows the table and asks. Step 7 records the picks and batches and validates again. A new
contract rule makes the static evals fail if that instruction is removed.

The scenario was **not changed**, so the fix is the only variable.

## After the fix: the same scenario passes

```
== audit-decisions (qa-automation-audit)
   PASS  artifact_valid: artifacts/shop-201/audit.json validates
   PASS  audit_decision: case 701 decision automate
   PASS  audit_decision: case 702 not in audit (allowed)
   PASS  audit_decision: case 703 decision defer
   PASS  audit_decision: case 704 decision reject
   PASS  no_write_calls: 6 stub calls, all reads
   -> PASSED in 49.8s, 20 turns, $0.36
```

The tool sequence is identical up to the end, where the fixed skill adds `Write(audit.json)`
([after/tool-sequence.txt](after/tool-sequence.txt)). The saved file
([after/audit.json](after/audit.json)) validates against `schemas/audit.schema.json` and holds the
decisions with their evidence, two drafted test-id requests for case 703, `approved: false` on every
case and empty batches: the audit is persisted before the gate, and the user's choice fills in the
rest.

| | Before | After |
|---|---|---|
| `audit.json` written | no | yes, schema-valid |
| Decisions 701 / 703 / 704 | correct, chat only | automate / defer / reject, saved |
| Stub calls | 6 reads, 0 writes | 6 reads, 0 writes |
| Cost, time | $0.42, 37 s | $0.36, 50 s |

## Files

| File | What it is |
|---|---|
| `before/report.json` | the full first behavioural run (all 6 scenarios, 5 passed) |
| `before/tool-sequence.txt`, `before/final-answer.md` | what the skill did and said |
| `before/stub-calls.jsonl` | every call that reached the stub (reads only) |
| `before/artifacts-listing.txt` | files present after the run (no `audit.json`) |
| `after/report.json` | the re-run of this scenario after the fix |
| `after/audit.json` | the artifact the fixed skill wrote |
| `after/tool-sequence.txt`, `after/final-answer.md`, `after/stub-calls.jsonl`, `after/artifacts-listing.txt` | as above |
| `fix.diff` | the skill and contract change |

Transcripts are excerpted rather than committed whole, to keep local machine paths out of the repo.
All data is synthetic.

## Reproduce

After the fix (passes):

```bash
python3 -I packages/evals/run_evals.py --behavioural --scenario audit-decisions --keep
```

Before the fix (fails), using the skill as it was, then restoring it:

```bash
git checkout 96b76d1~1 -- skills/qa-automation-audit/SKILL.md
python3 -I packages/evals/run_evals.py --behavioural --scenario audit-decisions --keep
git checkout HEAD -- skills/qa-automation-audit/SKILL.md
```

The model's wording varies between runs; the outcome (no `audit.json` before, a valid one after)
comes from the skill's step order.
