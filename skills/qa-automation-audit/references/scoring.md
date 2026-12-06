# Scoring rubric for the automation audit

## Selector readiness, per step then the minimum

| Score | Best locator that worked for the step | Notes |
|---|---|---|
| 3 | test id, accessibility identifier | Stable, not translated |
| 2 | role and accessible name, form label, placeholder | Stable unless copy changes |
| 1 | visible text only | Breaks on copy edits, translation, renames; fine for stable labels with a comment |
| 0 | CSS class chain, nth position on a dynamic list, coordinates, nothing usable | Needs a test id from the developers |

Take the **minimum** across steps: one fragile step makes the whole test fragile. Mobile apps built
with cross-platform frameworks often expose only text to Maestro until the developers add
identifiers (for example `Semantics(identifier:)` in Flutter, `testID` in React Native,
`testTag` in Compose, `accessibilityIdentifier` in UIKit or SwiftUI).

## Flake risk signals

| Signal | Raises risk because |
|---|---|
| Animations or transitions on the asserted element | Assertions race the animation |
| Third-party widgets (payments, maps, chat) | Outside the app's control, slow, rate limited |
| Email, SMS or push to complete the flow | Needs an inbox API or a stub |
| Dates, times, time zones, "today" | Midnight and DST boundaries, CI time zone |
| Org-level or shared data | Outlives the test, collides between parallel workers |
| Slow or variable loads seen in the run | Timeouts under CI load |
| Depends on another case's leftovers | Order-dependent, breaks on retries and sharding |

Low: none apply. Medium: one, with a known mitigation (API seeding, a clock fixture). High: several,
or one with no mitigation.

## ROI

High: core user path, high priority, area changed often or touched shared code, cheap to set up
through the API. Medium: secondary path or moderate setup cost. Low: cosmetic, rarely changes, or
setup only through slow UI with no API.

## Worked example

Case "Discount Code - Valid Code Applied", passed on dev. `selectors_seen`: label "Discount code"
(2), role button "Apply" (2), test id "order-total" (3). Minimum 2. No timing issues seen, codes can
be seeded through the API: flake low. Core checkout path, PR touched the shared order summary: ROI
high. Decision: automate.

Case "Discount Code - Expired Code", failed, bug open: not eligible, defer. Error message located by
text only (1): draft a request for `discount-code-error`.
