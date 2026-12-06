# Setup every skill runs first

## 1. Find the pipeline root

Skills are installed by symlink or as a plugin, so the folder a skill is loaded from may not be the
repo. Resolve it once:

```bash
ROOT="$(cd "$(dirname "$(realpath "<this skill's base directory>/SKILL.md")")/../.." && pwd)"
```

`$ROOT/providers`, `$ROOT/schemas` and `$ROOT/shared` are then available. If they don't exist, say
so and continue with the provider-neutral wording in the skill (ask the user how their tools work
rather than guessing).

## 2. Load the config

Read the first that exists, then merge `qa-pipeline.config.local.yaml` from the same folder on top:

1. `./qa-pipeline.config.yaml` (the repo the user is working in)
2. `~/.config/agentic-qa/qa-pipeline.config.yaml`
3. `$ROOT/config/qa-pipeline.config.example.yaml`: defaults only. Tell the user you are on defaults
   and which provider each role is set to, once.

Never print secrets from config or `.env`. Keys this pipeline reads are documented in the example.

## 3. Load the provider notes

For each role the skill needs, read `$ROOT/providers/<role>/<provider>.md` (role folders:
`tracker`, `test-management`, `docs`, `chat`, `flags`, `runners`). Then load the tools in **one**
ToolSearch call using the queries those notes give. Never trust a hard-coded tool prefix.

If a provider note doesn't exist yet, use the provider's tools by search, say which note is missing,
and offer to draft one at the end from what was learned.

## 4. Artifacts

Stage artifacts go in `artifacts_dir` from config (default `~/qa-runs/<slug>/`, where `<slug>` is
the ticket key or feature name in kebab case): `test-cases.json`, `run-results.json`, screenshots.
Validate each against `$ROOT/schemas/<name>.schema.json` before handing it on. Writing these local
files needs no approval; they are not outward actions.

## 5. Session title (optional)

If `mcp__ccd_session_mgmt__set_session_title` is available, rename the session as the skill says.
If it isn't, or the rename is refused, carry on without retrying.
