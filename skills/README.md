# Skills

One folder per skill: `skills/<name>/SKILL.md`, with optional `references/` and `scripts/`.
Skills are ported here, scrubbed and provider-agnostic, from step 2 onward.

Rules every skill follows:
- Refer to roles (tracker, test management, docs, chat, flags, web runner, mobile runner), never to a
  product. Provider specifics live in `providers/<role>/<name>.md`, chosen by `qa-pipeline.config.yaml`.
- Hard safety rules are not configurable: never sign in or type secrets for the user, never target
  production, ask before any outward write, and a human reviews before merge.
- Inputs and outputs between stages are JSON artifacts validated against `schemas/`.
