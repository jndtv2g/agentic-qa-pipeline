I've audited the three passed cases from run 31 (Wishlist, dev, web). One should be automated, one should wait for test ids, and one needs to stay manual. The audit is saved to `artifacts/shop-201/audit.json`, with every case set to `approved: false` and no batches yet.

| Case | Title | Target | Decision | Readiness | Flake | ROI | Why |
|---|---|---|---|---|---|---|---|
| 701 | Wishlist - Save Item | web | **automate** | 3 | low | high | Both steps were found by test id (`save-to-wishlist`, `wishlist-count`). PR #1201 is merged to main and there are no bugs on the case. It covers acceptance criterion 1, the main path. |
| 703 | Wishlist - Item Card Layout | web | defer | 0 | medium | medium | Step 1 found the price with a CSS chain using `nth-child(3)`, and step 2 clicked screen coordinates `x=812,y=440`. |
| 704 | Wishlist - Screen Reader Announces Save | web | reject | 3 | low | medium | It passed by listening to a real VoiceOver announcement, which a browser test can't check. |

**What would change the decision**
- **703:** test ids on the item card and its price (requests below). Then it can be audited again and should move to automate.
- **704:** keep it as a manual accessibility check in the regression suite. Later, the test for 701 could check that the page's live status message says "Saved to wishlist". That's only a partial check and doesn't replace this case.

**Draft test-id requests (not filed, for you to raise with the developers)**
> Wishlist page (SHOP-201): please add test ids so case 703 can be automated.
> - Price on a wishlist item card: located today by `div.grid > div:nth-child(3) span.price`. Proposed: `wishlist-item-price`
> - Wishlist item card: clicked today at `x=812,y=440`. Proposed: `wishlist-item-card`, plus `wishlist-item-name` inside it

**Notes**
- **Case 701's wording is vague:** step 2 reads "Do the check in the title" / "It behaves as the title says." The script stage should take the actual check from acceptance criterion 1 (the button changes to "Saved" and the wishlist count goes up). It may also be worth rewording the case in test management.
- **Existing tests not checked:** the web repo set in config (`./e2e-repo`) doesn't exist here. `qa-script-web` will search for an existing test before writing a new one.
- **No `test-cases.json`** in the artifacts folder, so I used the case details from test management and SHOP-201 for criteria and priority.
- **Not audited:** 702 Wishlist - Remove Item **failed** ("Item stayed until reload."). Its bug SHOP-230 is still open.

**Which cases should I approve for automation?**
- [x] 701 Wishlist - Save Item (recommended)
- [ ] 703 Wishlist - Item Card Layout (on hold until the test ids are added)
- [ ] 704 Wishlist - Screen Reader Announces Save (manual only)

Once you pick, I'll mark those cases approved and group them into batches (one case per PR for web). Then I'll ask whether to start the script stage.
