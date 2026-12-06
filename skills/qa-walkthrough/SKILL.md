---
name: qa-walkthrough
description: >
  Stage 1 of the agentic QA pipeline, read-only. Walks the tester through what
  changed in a ticket, a tracker project or a docs page (brief, spec) and what
  to test manually: reads every linked ticket, the linked PRs and their diffs,
  comments and the brief; explains the change in plain terms for someone new
  to the product; flags where each change landed, what the PRs left
  unverified, and where ticket, brief and PRs disagree; ends with a grouped
  manual test checklist. Works with any tracker or docs tool set in
  qa-pipeline.config.yaml. Use when the user sends a ticket, project or spec
  link and asks "walk me through this", "what changed here", "what do I need
  to test", "I'm not familiar with this", or invokes /qa-walkthrough. Not for
  writing formal cases (qa-test-design) or reviewing automation PRs
  (qa-pr-review).
argument-hint: <ticket or project link, or docs link>
---

# QA walkthrough (link to changes and a manual test plan)

Understanding first, testing second: explain what the feature is and why it exists before listing
what changed, and write for someone who has not read the code.

## Setup

Follow `shared/setup.md` (find the root, load config, load the `tracker` and `docs` provider notes,
plus the git host if PRs are linked). Follow `shared/safety.md` throughout.

## Rules

- **Read-only.** Don't comment on, move, edit or create anything in the tracker, docs, test
  management, the git host or chat. This skill only reads and explains.
- **Evidence over guesses.** Say where each claim comes from (ticket, PR, brief). When you infer
  something, such as which environment shows a change, say so.
- **Answer in chat.** Don't write files other than the product notes (below) unless asked.

## Step 0: rename the session

As soon as the title is known (right after the first fetch), rename the session to the title of
what was linked, exactly as written in the source, with emoji dropped and the config's style rules
applied (for example em dashes swapped for colons). See `shared/setup.md` step 5.

## Step 1: read the link

| Link | First read |
|---|---|
| Ticket | the ticket with status, attachments, relations, project and parent; its sub-tickets |
| Project / epic | the project with resources and milestones, and every ticket in it |
| Tracker document | the document |
| Docs page | the page |

Exact calls are in the provider notes.

## Step 2: follow the links outward

Build the full picture before explaining anything. Run independent calls in parallel.

1. **Tickets.** For a project, read every ticket in full (list results truncate descriptions).
   Note each one's checklist ("Acceptance criteria", "Done when") and any agent or build notes,
   which often say which branch it targets, what is flagged and what's out of scope.
2. **PRs.** From each ticket's links: summary, **target branch**, merge state, the **test plan** and
   which items are unchecked, and "not in this PR" notes. Later PRs on a ticket can override earlier
   ones, so read them in date order. If the git host CLI can't see the repo, use the tracker's diff
   view when its provider note has one.
3. **Brief or spec.** If one is linked, read it: the why, requirements with their "done when", out of
   scope, decisions. From a docs link, find the tracker project it names and read that too.
4. **Comments** on each ticket and the project: late decisions and QA notes live there.
5. **Designs and chat threads:** list the links; open them only if something can't be understood
   without them.

## Step 3: work out what matters for testing

The most useful part for the tester:

- **Where each change landed.** Merged into the branch the test environment runs (see config
  `environments`) means testable there. Merged into a feature branch means not visible until that
  branch merges. Say which tickets can't be tested yet and why.
- **What nobody verified:** unchecked test plan items, especially "not checked in the real app" or
  "not checked that the analytics event arrives". This run may be the first real check.
- **Disagreements** between ticket, brief and PR (wording, naming, event names, order, which flag
  controls what). List both sides and who to ask.
- **Open decisions** still pending.
- **Requirements without a ticket** (a brief requirement that is only a release check).
- **Shared code touched:** name the other places that use it, for regression.
- **Out of scope:** things a tester might wrongly report.
- **Concrete checkables** the PRs mention: flags, storage keys, analytics events, accessibility
  labels, reduced motion, window sizes.

## Step 4: write the walkthrough

Scale to the link: a one-ticket fix gets a short version, a project gets all of it.

```
## Some background first
<What this part of the product is and what the user sees today, in 2 to 4 short paragraphs.
Then the problem and the fix, a sentence or two each.>

## What changed, ticket by ticket
| Ticket | What it does | PRs | Where it landed |

## Things to know before you test
<numbered: where it landed, unverified items, disagreements, open decisions, out of scope>

## Manual test checklist
<grouped by ticket or area, then "Regression". Each item is an action and the expected result.
Include the tickets' own "done when" scenarios, edge cases (empty or blocked storage, other
browsers, keyboard and screen reader, small windows, flags on and off), and regression of shared
code.>
```

Keep jargon light. When a technical term is needed, add how to check it (for example "in DevTools,
Application > Local Storage").

## Step 5: wrap up

Offer one next step: formal cases with `/qa-test-design`, or, if cases already exist in test
management, a run with `/qa-functional-run`. When `qa-pipeline` is driving, it replaces this offer
with its gate.

## Product notes

If config sets `docs.product_notes` (a file in the user's own repo), read it first for background.
When a walkthrough teaches something durable about the product (what an area is, its pages, a
branch to watch), append a dated line under the right heading. Treat the notes as possibly stale:
the ticket and PRs win when they disagree. Format: `references/product-notes.example.md`. Never put
product notes in this repo.
