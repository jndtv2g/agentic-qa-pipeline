# Providers

Skills never name a product. They name a **role**, read `qa-pipeline.config.yaml` to see which
provider fills it, and then load `providers/<role>/<provider>.md`.

| Role | What the pipeline needs from it |
|---|---|
| `tracker` | read tickets, acceptance criteria, comments, linked PRs; search for duplicates; create bugs; comment; move status |
| `test-management` | read the suite tree and cases; create suites and cases; create runs; record results with attachments |
| `docs` | read briefs, specs and the team's QA playbook |
| `chat` | save a draft message for a human to send |
| `flags` | read feature flag conditions for the test org |
| `runners` | drive a browser (web) or a simulator or emulator (mobile) |

## Writing a provider note

Every note uses the same sections, in this order, so a skill can rely on them:

1. **Discover**: how to find the tools (a ToolSearch query, never a hard-coded prefix: connector
   prefixes change) and any setup such as a site or workspace id.
2. **Read**: the calls for each read capability the role needs.
3. **Write**: the calls for each write capability. Every write is behind a gate in the skill.
4. **Identifiers and links**: key formats and how to build a link to an item.
5. **Quirks**: known API traps, with the workaround.
6. **Fallback**: what to do when the tools are missing (e.g. a CSV import file).

Only `qase`, `jira` and `linear` are written so far. Add a provider by copying one of them.
