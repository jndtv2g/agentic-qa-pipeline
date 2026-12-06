# PR and commit style

The repo's own template and recent merged PRs win. Without them, use this.

## Title (also the squash commit subject)

`type(scope): plain lowercase summary`, no trailing period, no ticket prefix. Types: `feat` (new
tests), `fix` (broken or flaky tests, helpers), `chore` (tooling, refactors), `infra` (CI). Scope is
the area. New tests carry the case range: `feat(checkout): discount code tests (cases 501-503)`.

## Body: two shapes

**Small or new-test PRs:** the template headings exactly, typically
`## What changed` / `## Why` / `## How` / `## Testing`.
- What changed: bullets with a **bold lead** naming the file or helper, then one or two sentences, and
  which callers are affected ("It has no other callers").
- Why: which cases, where and when they failed or were missing, the mechanism, with measured numbers.
- How: where the change lives and why there, plus the trade-off.
- Testing: tick only true boxes. Paste the real result: the command shape, the environment, the
  `N passed, N failed (time)` line, and the control (fails without the fix, passes with it).
- **Report failures, never hide them.** Unrelated failures stay in the numbers and are explained
  right below.

**Investigations and multi-cause fixes:** an opening paragraph (cases fixed, run link, the verdict in
bold), then `## Root cause` (mechanism, short snippets, file:line, whether the app behaves correctly),
`## Changes` (a `File | Before | After` table), `## Verification` (exact flags, environment, a bold
summary line, and a `Case | Test | Before | After` table). Optional: `## Not included`,
`## Follow-up (not in this PR)`, `## Also ruled out`.

## Voice

Evidence first; "measured" or "verified" only when true. Short, direct sentences, past tense for what
happened. Separate test-code issues from product issues; product follow-ups get their own section.
Bold the case ids and key verdicts; tables for three or more items. Say what was deliberately not
done and why. Apply the config's style rules (for example no em dashes). Reviewers come from
CODEOWNERS; don't add any by hand.

## Commits

Same `type(scope): summary` subject. The body is plain prose: the mechanism and the fix, case ids
inline, controls ("12/12 pass with the gate, 8/8 fail without it"), and what was left untouched.
Attribution per `automation.commit_attribution`.
