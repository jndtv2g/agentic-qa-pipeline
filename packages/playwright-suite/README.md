# @agentic-qa/playwright-suite

Reference Playwright suite that `qa-script-web` generates into. Filled in at step 3:

- `fixtures/` shared test fixtures (API setup and teardown, unique data names)
- `pages/` page-object base class and components
- `utils/timeouts.ts` named timeout tiers (no `waitForTimeout`)
- `tests/<feature>/` specs, each linked to a test-management case ID

Locator order: test id, then role + name, then text. Never CSS class chains or framework ids.
