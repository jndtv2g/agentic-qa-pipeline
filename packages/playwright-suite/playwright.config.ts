import { defineConfig, devices } from "@playwright/test";
import { assertNotProduction, baseUrl } from "./utils/env.js";
import { ActionTimeout, TestTimeout } from "./utils/timeouts.js";

assertNotProduction(baseUrl());

export default defineConfig({
    testDir: "./tests",
    timeout: TestTimeout.MEDIUM,
    expect: { timeout: ActionTimeout.STANDARD },
    fullyParallel: true,
    forbidOnly: !!process.env.CI,
    retries: process.env.CI ? 1 : 0,
    reporter: [["list"], ["html", { open: "never" }]],
    use: {
        baseURL: baseUrl(),
        actionTimeout: ActionTimeout.STANDARD,
        navigationTimeout: ActionTimeout.PATIENT,
        trace: "retain-on-failure",
        screenshot: "only-on-failure",
        testIdAttribute: "data-testid",
    },
    projects: [{ name: "chromium", use: { ...devices["Desktop Chrome"] } }],
});
