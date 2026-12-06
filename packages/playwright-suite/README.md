# @agentic-qa/playwright-suite

Reference Playwright suite: the patterns `qa-script-web` writes, in a form that runs offline.

```
playwright.config.ts   refuses production hosts (PROD_HOSTS), named timeouts, traces on failure
utils/timeouts.ts      TestTimeout / ActionTimeout tiers; no waitForTimeout anywhere
utils/env.ts           baseUrl(), assertNotProduction(), uniqueName() for re-runnable data
fixtures/test.ts       test.extend fixtures and linkCase(id): a reporter-neutral case annotation
pages/                 page objects: locators and actions, no assertions
tests/<feature>/       specs: one test per case, steps in the case's order
fixtures/apps/         a tiny in-page demo app so the suite runs without a real environment
```

```bash
pnpm --filter @agentic-qa/playwright-suite exec playwright install chromium
pnpm --filter @agentic-qa/playwright-suite test
```

Locator order: test id, then role and name, then label, then text. Never CSS class chains.
In a real suite the fixture navigates to `baseURL` and seeds data through the API instead of
`page.setContent`.
