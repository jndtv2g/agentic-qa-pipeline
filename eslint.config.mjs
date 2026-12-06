// Shared flat config for every workspace package.
import tseslint from "typescript-eslint";
import playwright from "eslint-plugin-playwright";

export default tseslint.config(
  { ignores: ["**/node_modules/**", "**/playwright-report/**", "**/test-results/**"] },
  ...tseslint.configs.recommended,
  {
    files: ["packages/playwright-suite/**/*.ts"],
    ...playwright.configs["flat/recommended"],
    rules: {
      ...playwright.configs["flat/recommended"].rules,
      // Deterministic waits only: no fixed sleeps, no force clicks, no focused tests.
      "playwright/no-wait-for-timeout": "error",
      "playwright/no-force-option": "error",
      "playwright/no-focused-test": "error",
      "playwright/no-skipped-test": "warn",
    },
  },
);
