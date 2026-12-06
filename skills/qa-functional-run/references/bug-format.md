# Bug format

The fields come from `tracker.bug` in config. Defaults below.

## Fields

- **Title:** `tracker.bug.title_format`, default `[{env_tag}] {symptom} ({area})`, for example
  `[DEV] Checkout page scrolls sideways at 1280 px because the summary is wider than the column (Checkout)`.
  The symptom is plain language a developer can picture.
- **Project / team:** the source ticket's, when the bug belongs to it; none for a pre-existing issue
  elsewhere (say so).
- **Labels:** `tracker.bug.labels`. **Status:** `tracker.bug.initial_status` if set.
- **Assignee:** `tracker.bug.assign_to`. With `pr_author`, the author of the PR that introduced the
  change; unassigned when there's no clear owner (say so).
- **Priority:** from `tracker.bug.priority_map`: a failed release check or an accessibility failure
  maps to `release_check_or_accessibility`; edge cases and side notes to `edge_case_or_side_note`.
- **Relation:** related to the source ticket.

## Body

```
* **Environment:** <env> <platform> (<host>), <test org / project>
* **Date:** <yyyy-mm-dd>

**Repro:**
1. ...
2. ...

**Outcome:**
* What happens, with numbers.
* Reproduced N out of N times.

**Expected:**
* What should happen, citing the ticket or brief where it says so.

<One closing line: likely cause, why this priority, and "Found while running case <id> (<title>).">

![<what it shows>](<uploaded screenshot>)
```

## Screenshots

Upload them with the tracker's upload flow (provider note) and embed the link it returns. Bugs keep
their own screenshots even when `qa_comment.include_screenshots` is false.

## After filing

Append `Bug: <key> <url>` to the matching result comment (resend attachments if the provider's PATCH
needs it), record the bug in `run-results.json`, and report the keys, priorities and assignees.
