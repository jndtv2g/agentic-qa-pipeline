import type { Locator, Page } from "@playwright/test";
import { BasePage } from "./base.page.js";

export class CheckoutPage extends BasePage {
    readonly discountCode: Locator;
    readonly applyButton: Locator;
    readonly orderTotal: Locator;
    readonly appliedChip: Locator;
    readonly discountError: Locator;

    constructor(page: Page) {
        super(page);
        // Locator order: test id, then role and name, then label, then text.
        this.discountCode = page.getByLabel("Discount code");
        this.applyButton = page.getByRole("button", { name: "Apply" });
        this.orderTotal = page.getByTestId("order-total");
        this.appliedChip = page.getByTestId("discount-applied");
        this.discountError = page.getByTestId("discount-error");
    }

    async applyCode(code: string): Promise<void> {
        await this.discountCode.fill(code);
        await this.applyButton.click();
    }
}
