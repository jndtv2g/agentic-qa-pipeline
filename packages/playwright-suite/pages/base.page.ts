import type { Page } from "@playwright/test";

/** Shared page-object base. Page objects expose actions and locators; specs hold the assertions. */
export abstract class BasePage {
    protected constructor(protected readonly page: Page) {}
}
