import { test as base, expect } from "@playwright/test";
import { readFileSync } from "node:fs";
import { CheckoutPage } from "../pages/checkout.page.js";

/**
 * Links a test to its test management case through a Playwright annotation, so any reporter can
 * read it. Swap for your reporter's own wrapper if it has one (see providers/test-management/).
 */
export function linkCase(id: number | string): { annotation: { type: string; description: string } } {
    return { annotation: { type: "case", description: String(id) } };
}

type Fixtures = {
    checkout: CheckoutPage;
};

const demoApp = readFileSync(new URL("./apps/checkout.html", import.meta.url), "utf8");

export const test = base.extend<Fixtures>({
    checkout: async ({ page }, use) => {
        // Demo only: the reference suite runs against an in-page fixture so it works offline.
        // A real suite navigates to baseURL and seeds data through the API here, then cleans it up.
        await page.setContent(demoApp);
        await use(new CheckoutPage(page));
    },
});

export { expect };
