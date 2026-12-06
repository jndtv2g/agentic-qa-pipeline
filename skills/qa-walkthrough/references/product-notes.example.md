# Product notes (from QA walkthroughs)

Dated facts picked up while walking through tickets. Possibly stale: tickets and PRs win when they
disagree. Add new lines under the right area, with the date and the source.

## Checkout

- 2026-11-02 (SHOP-88, brief): discount codes are validated server-side; the client only shows the
  message the API returns.
- 2026-11-10 (SHOP-95, PR 870): the order summary is shared by Cart and Checkout, so a change to it
  needs regression on both pages.

## Account

- 2026-11-12: feature-branch PRs are not on the dev environment until the branch merges to main.
