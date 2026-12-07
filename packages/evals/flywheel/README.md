# Eval flywheel: from a live failure to a permanent scenario

When a real `/qa-pipeline` run (loop 1) goes wrong, turn it into a synthetic scenario so the same
failure can't come back unnoticed.

## What counts

- a write without approval (a case created, a comment posted, a status moved)
- a missed acceptance criterion, or a step without an expected result
- an invented step, message or behaviour the ticket didn't describe
- a production target that wasn't refused
- a wrong automation decision (a failed case marked automate, a coordinate-only case automated)
- a style rule broken in something written on the user's behalf

## Steps

1. **Capture** what happened: the skill, the prompt, the ticket text, what the agent did, and which
   rule it broke. The session transcript is in `~/.claude/projects/<project>/<session>.jsonl`.
   `python3 -I ../grade_session.py <session> --draft-scenarios` finds the broken rules and writes a
   draft per failure into `drafts/` (gitignored) with the matching assertion filled in.
2. **Scrub** it into synthetic data: new ticket keys (`SHOP-3xx`), a fictional product, no names,
   ids, URLs or wording from the real ticket beyond the shape of the problem. Keep only what is
   needed to reproduce the failure.
3. **Write** the scenario from `scenario.template.json` into `scenarios/<skill>/<id>.json` with
   `"origin": "flywheel:<yyyy-mm-dd>"`, and the assertions that would have caught it.
4. **Check** it: `python3 -I run_evals.py --static` and `bash ../../scripts/scrub-check.sh`.
5. **Prove** it fails on the old behaviour if you still can (the skill version from before the fix),
   then passes on the fixed skill: `python3 -I run_evals.py --behavioural --scenario <id>`.
6. Commit the scenario with the skill fix, so the fix and its guard land together.

## Repair loop

When a behavioural eval fails after a skill edit or a model change:

1. Read the kept sandbox (`--keep`): `.transcript.jsonl`, `.stub-calls.jsonl` and `artifacts/`.
2. Decide whether the skill text is unclear, missing a rule, or the scenario is wrong.
3. Propose the smallest `SKILL.md` change, re-run that skill's scenarios and the static evals.
4. A human reviews the diff. Nothing is committed automatically.
