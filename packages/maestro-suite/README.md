# @agentic-qa/maestro-suite

Reference Maestro layout that `qa-script-mobile` generates into. Filled in at step 3:

```
e2e/
  config.yaml            which flows run (flows/**, excluding flows/**/shared/*)
  project.config.yaml    platform, device, app id per build flavor
  skipped-flows.yaml     scenarios deliberately not automated, with reasons
  flows/<feature>/       one runnable flow per behaviour, shared/ for subflows
```

Every flow uses `appId: ${APP_BUNDLE_ID}` so one flow runs on any non-production build.
