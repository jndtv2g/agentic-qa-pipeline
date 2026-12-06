# @agentic-qa/maestro-suite

Reference Maestro layout: the patterns `qa-script-mobile` writes. Copy `e2e/` into your app repo.
Conventions: `skills/qa-script-mobile/references/maestro-layout.md`.

```bash
maestro check-syntax e2e/flows
maestro test --config e2e/config.yaml -e APP_BUNDLE_ID=com.example.shop.dev e2e/flows
```

The demo flows target a fictional app (`com.example.shop.*`) and show the structure only.
