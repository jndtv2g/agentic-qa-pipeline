# QA comment on the ticket and status moves

One comment per ticket covers both the checklist and the execution table. Config:
`tracker.qa_comment`. Formatting quirks (escaping, link formats) are in the tracker provider note.

## Template (copy the structure exactly; only the content changes)

1. Heading: `## ` + `qa_comment.heading` with `{checklist_section}` set to the ticket's own section
   name (`Acceptance criteria`, `Done when`). When the ticket has no such section:
   `### Manual QA - Verification`, then a bold `**End-to-end scenario**` line.
2. The checklist: one line per item, in the ticket's order, saying the action and what was seen.
   - Passed: `- [x] <item>`
   - Failed: `- [ ] <item> ❌ [See related ticket]`
   - Blocked: `- [ ] <item> 🚫 [Blocked - <reason, or "see related ticket">]`
3. `Related ticket: [KEY](url)` or `Related tickets: [KEY](url), [KEY](url)`. Omit only when none.
4. When `include_execution_table` is true:
   `**Test case execution** · [Run <id>](<run url>) · <env>`
5. The table, columns exactly `| Case | Title | Result | Bug |`:
   - Case: the case id linked to the case in test management
   - Title: the case title as is
   - Result: `✅ Passed`, `❌ Failed`, `🚫 Blocked`, `⏭️ Skipped`, `⬜ Untested`
   - Bug: the linked bug key, or for a blocked case with no ticket, a few words on what unblocks it

Nothing else: no intro line, no summary paragraph, no sign-off. With
`include_screenshots: false`, no images: the evidence is on each test management result and the Case
links lead there.

A case linked to two tickets appears in both tables.

## Example

```
## Manual QA - Acceptance criteria

- [x] Apply a valid code at checkout: the total drops from 50.00 to 45.00 and a 'SAVE10 applied' chip shows.
- [ ] Apply an expired code: the message reads 'Invalid code' instead of 'This code has expired'. ❌ [See related ticket]

Related ticket: [SHOP-140](https://tracker.example.com/browse/SHOP-140)

**Test case execution** · [Run 77](https://app.qase.io/run/WEB/dashboard/77) · dev

| Case | Title | Result | Bug |
|---|---|---|---|
| [501](https://app.qase.io/case/WEB-501) | Discount Code - Valid Code Applied | ✅ Passed | |
| [502](https://app.qase.io/case/WEB-502) | Discount Code - Expired Code | ❌ Failed | [SHOP-140](https://tracker.example.com/browse/SHOP-140) |
```

## Status moves

Only on a yes (one yes can cover the whole set if the user gives it). Use only statuses the
ticket's workflow really has: read them from the tracker if unsure. Many workflows have no "Blocked"
status.

| When | Move to |
|---|---|
| Testing starts | `statuses.picked_up` (from `ready_for_testing`) |
| Everything in `move_to_passed_requires` holds | `statuses.passed` |
| The feature doesn't work as specified | `statuses.failed`, with the bug linked |
| Anything blocked or untested, or a linked bug or blocker still open | stay `picked_up`; the comment already shows the gaps |

Post the comment first, then move the status, so the reason is on the ticket before it moves. When
proposing, list what is still open per ticket: blocked cases, open bugs, open blockers.

## Retest

Reply in the original comment's thread starting `QA retest <date>:`, and edit the original comment's
ticks and table rows so the top comment always shows the current state. Both on a yes, and only on
the user's own comment.
