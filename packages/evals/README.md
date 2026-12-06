# @agentic-qa/evals

Phase 3 eval harness for the skills. Built at step 5:

- **Static (CI):** skill frontmatter and reference integrity, schema validation of fixtures,
  trigger / no-trigger prompt lists, scrub check.
- **Behavioural (on demand):** runs fixture tickets through a skill headless with every write tool
  stubbed, and asserts the rules: gates fire before outward writes, one step one expected result,
  every acceptance criterion covered, no production targets, configured style rules.
- **Repair:** a failing eval produces a proposed minimal SKILL.md diff for human review. Never
  auto-committed.

Fixtures are synthetic only. No real tickets, cases or runs.
