# What to look for in the target repo before writing a test

Read these on the latest default branch every time; they win over this skill.

| Where | What it usually tells you |
|---|---|
| README, CONTRIBUTING | branch prefixes, PR rules, which environment local runs use, safety rules, how to run teardown |
| PR template | the exact headings and checkboxes the PR body must fill |
| Lint and formatter config | indent, return types, Playwright rules (`expect-expect`, no focused tests, no conditional expects) |
| Timeout helpers | named tiers for test and action timeouts; magic numbers are usually rejected |
| Fixtures | how projects, users and data are created per test or per worker |
| API clients | required headers and timeouts for setup calls; never put API headers on the browser context |
| Agent rules (`.cursor/rules`, `AGENTS.md`, `.claude/`) | team rules written for AI tools |
| Recent merged PRs | the real conventions reviewers enforce (titles, body shape, evidence) |
| CI workflows | env vars a new test needs, which lanes run what, artifact rules |

## Common review findings to avoid

- A test that can't fail: if the feature broke, would this still pass? Prove it with the control.
- Raw locators in specs when the repo uses page objects; assertions inside page objects.
- Cleanup errors swallowed (`.catch(() => {})`) instead of logged.
- Data created at org or account level that outlives the test and isn't cleaned up.
- Fixed sleeps, or the longest timeout tier used to paper over slow UI setup (move setup to the API).
- Text locators for copy that is about to change.
- Shared helpers edited for one feature, widening the blast radius.
- New env vars not added to every workflow that runs the code.
- Traces or reports from production-like lanes that may contain session tokens.
