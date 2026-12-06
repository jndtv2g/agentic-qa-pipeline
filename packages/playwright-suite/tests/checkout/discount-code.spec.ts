import { expect, linkCase, test } from "../../fixtures/test.js";

// Each test follows its case's steps in order; each step ends with that step's expected result.

test.describe("Discount Code", () => {
    test("Discount Code - Valid Code Applied", { ...linkCase(501), tag: ["@checkout"] }, async ({ checkout }) => {
        // Step 1: on the checkout page, the total is the undiscounted price.
        await expect(checkout.orderTotal).toHaveText("50.00");

        // Step 2: applying SAVE10 reduces the total and shows the applied chip.
        await checkout.applyCode("SAVE10");
        await expect(checkout.orderTotal).toHaveText("45.00");
        await expect(checkout.appliedChip).toHaveText("SAVE10 applied");
    });

    test("Discount Code - Expired Code", { ...linkCase(502), tag: ["@checkout"] }, async ({ checkout }) => {
        // Step 1: the discount field starts empty.
        await expect(checkout.discountCode).toHaveValue("");

        // Step 2: an expired code shows the specified message and leaves the total unchanged.
        await checkout.applyCode("OLD5");
        await expect(checkout.discountError).toBeVisible();
        await expect(checkout.discountError).toHaveText("This code has expired");
        await expect(checkout.orderTotal).toHaveText("50.00");
    });
});
