# Maestro folder layout

A starter copy lives in `packages/maestro-suite/e2e/`. The idea: every product feature gets a folder;
each `.yaml` in it is one runnable flow checking one journey end to end; a `shared/` subfolder holds
building blocks (open a screen, add an item, seed data) that flows call like functions. Scenarios that
can't be automated are logged with a reason, not forgotten.

```
e2e/
  config.yaml              which flows run: flows/**/*.yaml, excluding flows/**/shared/*.yaml
  project.config.yaml      platform, device names, app id per non-production build, test management project
  skipped-flows.yaml       source of truth for scenarios deliberately not automated, with reasons
  skipped-flows.md         readable table rebuilt from the YAML; never edited by hand
  fixtures/                files flows upload (images, PDFs)
  recordings/.gitignore    local screen recordings, never committed
  flows/
    <feature>/
      <feature>-<what-it-checks>.yaml
      shared/              building blocks for this feature
```

## Conventions

- `appId: ${APP_BUNDLE_ID}` in every flow, so one flow runs on any non-production build.
- Shared flows sit in their feature's `shared/`, are tagged `shared`, and are excluded from direct runs
  by `config.yaml`. Other features call them by relative path (`runFlow: ../account/shared/sign-in.yaml`).
- Shared flows take parameters through `env:` with defaults, so callers pass only what differs.
- File names describe behaviour (`cart-add-and-remove.yaml`); traceability lives in the tags and
  header, not the file name.
- Each block of steps is preceded by a `#` comment saying what it checks.
- Clean start every time: the sign-in or onboarding building block does `stopApp` then
  `launchApp: clearState: true`, so flows don't depend on each other.
- Where fast typing scrambles a field, a block may retype it once behind `runFlow when: notVisible:`.
  Document it as a known app issue rather than hiding it.
- Recordings are optional and local only (`LOCAL_ARTIFACTS=true`).
- A scenario that can't be automated (can't be produced from the UI, no clock control, a
  platform-only gesture, too flaky) goes into `skipped-flows.yaml` with feature, ticket, scenarios,
  reason and date; rebuild the `.md` table from it every time.
