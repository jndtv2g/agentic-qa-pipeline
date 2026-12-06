Inputs are loaded. I checked case details, ticket SHOP-201, its comments and a tracker search. Here is the audit.

**Setup notes**
- Target web repo `./e2e-repo` (from config) **does not exist** in this folder, so I couldn't run the existing-coverage check (Step 4). Coverage is marked *unknown*, and `qa-script-web` will do the full duplicate check.
- There is no `test-cases.json` in `artifacts/shop-201/`, so criteria and priority come from the SHOP-201 acceptance criteria.
- Eligibility: PR #1201 is merged into `main`, which is the tested ref and what dev runs. SHOP-201 has no comments and the search found no other wishlist bugs. The one open bug is SHOP-230, which only covers criterion 3 (Remove).
- In all three cases, step 2 reads "Do the check in the title / It behaves as the title says", and step 1 is the product page in every case. The steps don't describe what's actually checked. The script skill will need the real assertions, so tightening these cases first would help.

## Audit

| Case | Title | Target | Decision | Readiness | Flake | ROI | Why |
|---|---|---|---|---|---|---|---|
| 701 | Wishlist - Save Item | web | **automate** | 3 | low | high | Both steps use test ids (`save-to-wishlist`, `wishlist-count`). Covers criterion 1, the core path. Uses the shopper's own wishlist data, which can be cleaned up per test. |
| 703 | Wishlist - Item Card Layout | web | **defer** | 0 | medium | medium | Step 1 uses `div.grid > div:nth-child(3) span.price` (nth item on a dynamic list) and step 2 uses coordinates `x=812,y=440`, so it needs test ids. |
| 704 | Wishlist - Screen Reader Announces Save | web | **reject** | 3 | n/a | medium | It needs a real screen reader ("VoiceOver on a real Mac", per the run comment), which makes it `not_automatable`. |

**What would change the decision**
- **703**: if the developers add the test ids below, it becomes an automate candidate (criterion 2: name, price, Remove button). The case steps also need fixing: step 1 opens a product page, but the layout being checked is on the Wishlist page.
- **704**: keep it as a manual accessibility check in the regression suite. A Playwright test could assert the `aria-live` text "Saved to wishlist", but that checks less than a real announcement does, so it would need its own case.

**Not audited (not passed)**
- 702 Wishlist - Remove Item: **failed**. Open bug SHOP-230 ("Removed item stays until reload"). Revisit after the fix is retested.

## Draft test-id requests (for you to raise, not filed)

> **Wishlist page: test ids needed for automation (SHOP-201, case 703)**
> - Step 1, item price: today it's located by `div.grid > div:nth-child(3) span.price`. Proposed id: `wishlist-item-price`
> - Step 2, item card: today it's located by coordinates `x=812,y=440`. Proposed id: `wishlist-item-card`
> - Also proposed, for the same card: `wishlist-item-name` and `wishlist-item-remove`
>
> Each card should also carry the product id (for example `data-product-id`), so tests can pick a specific item without relying on list order.

**Which cases should I approve for automation?** I'd go with **701 only**. Reply with the case ids (or "701"). I'll then write `artifacts/shop-201/audit.json` with that case in one web batch (`cases_per_pr: 1`, branch suggestion `feat/wishlist-save-item`, since the repo isn't here to check its naming convention) and ask whether to start the script stage.
