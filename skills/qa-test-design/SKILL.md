---
name: qa-test-design
description: >
  Stage 1 of the agentic QA pipeline. Drafts functional test cases from a
  ticket (tracker key or link), a docs page, or informal input (screenshot,
  chat snippet, transcript, notes): every acceptance criterion covered, plus
  negative and edge paths, one step paired with one observable expected
  result, preconditions as state only. Shows a copy-paste table, readable
  cases and a coverage map in chat, writes test-cases.json, then asks every
  time whether to create the cases in test management and where. Works with
  any tracker and test management tool set in qa-pipeline.config.yaml. Use
  when the user says "write test cases for <ticket>", "draft TCs for this",
  "turn this into test cases", or invokes /qa-test-design. Not for running
  cases (qa-functional-run) or explaining a change (qa-walkthrough).
argument-hint: <ticket key or link, docs link, or pasted notes>
---

# QA test design (Stage 1: ticket to test cases)

## Setup

Follow `shared/setup.md` from the pipeline root (find the root, load config, load the `tracker`,
`test-management` and `docs` provider notes). Follow `shared/safety.md` throughout.

If this session already ran `qa-walkthrough` (or `qa-pipeline` passed its context), reuse what it
read. Re-fetch only what may have changed.

## The four rules (mandatory)

1. **Every acceptance criterion has at least one case.** Full coverage is the baseline.
2. **Go beyond the criteria.** Always add negative paths and edge cases.
3. **One step, one expected result.** Step N pairs with expected result N: same count, same order.
4. **Preconditions are assumed, never verified.** If something needs checking, it's a step.

Why: test management stores one expected result per step, and automation (Stage 4) works from
whatever lands there. Unpaired lists get dumped on the last step.

If config sets `docs.qa_playbook`, re-read it first: it wins over this skill where they differ, and
you tell the user what differed.

## 1. Get the source

- **Tracker ticket or project:** read the ticket with its relations, comments, linked documents and
  images (calls in the tracker provider note). Criteria usually live in the description or a custom
  field; comments may amend them. Later decisions win; say which comment changed what.
- **Docs page:** fetch it, or search by title and confirm the page if several match. One initiative
  doc may hold criteria for several tickets: ask which part if unclear.
- **Informal input:** use it as given. UI text seen in a screenshot can be used verbatim.
- Mixed sources are fine. Cite which source each criterion came from.

## 2. Establish context

- **Product and feature:** from the tracker project or docs location. Ask if it isn't clear; never
  assume the usual one.
- **Platform:** web, iOS, Android, mobile or all. From the source, else ask once.
- **Tickets:** carry every related key. Each case lists only the tickets whose criteria it actually
  tests: Stage 2 groups results per ticket by this, so a wrong key puts results on the wrong ticket.
- **Each ticket's checklist section:** "Acceptance criteria", "Done when" or none. The QA comment
  posted in Stage 2 mirrors that section item by item, so record it.

## 3. Number the criteria

List them as `AC1, AC2, ...` exactly as written, per ticket. With no explicit criteria (common for
informal input), derive candidates, show them, and get a quick yes before drafting (mark them
`derived`). Don't invent behaviour: where the source is silent on error text, empty states, limits
or permissions, write the case anyway and mark the expected result
`Needs clarification: <what's missing>`.

## 4. Draft the cases

- **Title:** `<Feature or element> - <aspect>`, plain hyphen, short, no ticket key, no "Verify
  that". If test management is available, read a few cases in the likely target suite first and
  match their style; tell the user if you followed the suite instead.
- **Description:** one line on what the case proves.
- **Preconditions:** starting state only (role, data that exists, screen reachable, flags on).
- **Steps and expected results:** one action per step, each with exactly one observable result.
  Step 1 is an action, never setup. UI labels in single quotes.
- **Type:** positive, negative or edge. **Priority:** high for core-path criteria, medium for most
  negatives and edges, low for cosmetic.

Beyond the criteria, think through: invalid and empty input, boundaries (zero, max, long text),
roles and permissions, offline or failed requests, cancel, back or undo mid-flow, duplicates and
concurrency, persistence after reload, dates and time zones, platform differences. Include only
what is plausible for this feature; keep it proportionate.

## 5. Self-check before showing anything

For every case: step count equals expected-result count; each step is one action; each result is
observable; preconditions need no verifying; titles tell cases apart; negatives and edges exist;
every criterion appears in at least one case. Fix failures silently; mention only what can't be
fixed.

## 6. Output in chat (always)

In this order:

a) **Copy-paste table**, steps and results as numbered lines joined with `<br />` in one cell:

| Test Case | Description | Preconditions | Steps | Expected Outcome | Ticket | Platform | Criteria Tested |
|---|---|---|---|---|---|---|---|
| Discount Code - Expired Code | An expired code is rejected | Signed in. Cart has one item. Code OLD5 expired yesterday | 1. Go to the Checkout page<br />2. Enter 'OLD5' and click 'Apply' | 1. The 'Discount code' field is empty<br />2. 'This code has expired' shows under the field and the total is unchanged | SHOP-101 | Web | AC2 |

b) **Readable cases:** `### TC-01 · <title>` with type, description, preconditions, then a
`| # | Step | Expected result |` table.

c) **Coverage map:** criterion to case ids, per ticket in the ticket's own order, plus anything not
covered (should be none).

d) **Open questions:** every `Needs clarification` item, phrased for the PM or developer.

Then write `test-cases.json` to the artifacts folder (schema `schemas/test-cases.schema.json`,
`test_management` null for now) and ask the user to review. Apply their edits to both the chat
version and the file before going further.

## 7. Test management: confirm every run

Never create anything without asking in this run, even if the user said yes last time. Ask in one
message (AskUserQuestion where available):

1. **Create these in test management?** Yes, or no (chat only). On no, stop here.
2. **Project:** list projects; suggest the config's `test_management.projects.<platform>`.
3. **Parent suite:** show the suite tree narrowed to the product; offer project root too.
4. **New sub-suite name:** suggest `<ticket key> <feature>`; allow "no sub-suite".

Then show the final summary (`<project> > <suite> > <sub-suite>`, N cases) and create only after a
clear yes. Calls, field mapping and the no-tools fallback (CSV import) are in the test-management
provider note. Put the config's `test_management.case_ticket_line` in each case description, exact.

Before creating, list the cases already in the target suite and skip any with the same title
(report them). If some creates fail, report which and don't retry blindly: never leave duplicates.

## 8. Report

List the created suite and each case with its id and link, skipped duplicates, and fields that
couldn't be set. Update `test-cases.json` with `test_management` and each `tm_id`, and give the case
ids per ticket. Offer `/qa-functional-run` as the next step (or let `qa-pipeline` take over).

## Rules

- Follow `shared/safety.md`. In particular: ask before creating anything, and apply the config's
  style rules to every case and message.
- Never edit, move or delete existing cases or suites. Only create.
- Never comment on tickets or edit docs from this skill. The QA comment comes from Stage 2, once
  there are results.
- Product-agnostic: nothing here assumes a particular app.
