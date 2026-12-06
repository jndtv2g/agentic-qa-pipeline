# Linear (tracker)

## Discover
- ToolSearch query `linear`, load the tools you need in one call. Tool names have changed between connector versions: check the loaded names against the tables below. Remote MCP:
  `config/mcp/linear.json` (OAuth in the browser, completed by the user).

## Read
| Capability | Tool |
|---|---|
| Ticket with relations | `get_issue` (ask for status, assignee, attachments, relations) |
| Project and its tickets | `get_project` (with resources), `list_issues` (filter by project or `parentId`) |
| Workflow states | `list_issue_statuses` for the team |
| Comments | `list_comments` |
| Linked PR diff | `get_diff` on the PR URL. Use this when the GitHub CLI can't see the app repo |
| Linked docs and images | `get_document`, `extract_images` |
| Duplicate search | `list_issues` with a keyword query on the team |

## Write (each behind a gate)
| Capability | Tool |
|---|---|
| Comment | `save_comment` with `issueId` and `body` (markdown, real newlines) |
| Edit or reply to a comment | `save_comment` with the comment `id` (edit) or `parentId` (reply in thread) |
| Move status | `save_issue` with `id` and `state`; use only states the team really has |
| Create bug | `save_issue` without `id` (title from `tracker.bug.title_format`, team, labels, assignee, relation) |
| Upload a screenshot | `prepare_file_upload`, then PUT the file with the signed headers exactly as returned (the URL expires quickly; one file at a time), and embed the markdown it returns |

## Identifiers and links
- Key: `<TEAM>-<number>`. Link: `https://linear.app/<workspace>/issue/<KEY>`.
- Comment link: `https://linear.app/<workspace>/issue/<KEY>#comment-<first 8 chars of comment id>`.

## Quirks
- Square brackets right after an emoji render as a broken link: escape them (`\[`, `\]`).
- Each team has its own workflow states. Read the team's states before proposing a move; there is
  often no "Blocked" state.
- Acceptance criteria usually live in the description under "Acceptance criteria" or "Done when";
  comments may amend them. Note which section the ticket uses so the QA comment can mirror it.

## Fallback
No Linear tools: ask the user to paste the ticket text, and give drafts in chat instead of writing.
