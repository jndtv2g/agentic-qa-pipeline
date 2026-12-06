# Linear (tracker)

## Discover
- ToolSearch query `linear`, load the tools you need in one call. Remote MCP:
  `config/mcp/linear.json` (OAuth in the browser, completed by the user).

## Read
| Capability | Tool |
|---|---|
| Ticket with relations | `get_issue` (ask for status, assignee, attachments, relations) |
| Project and its tickets | `get_project`, `list_issues` (filter by project) |
| Comments | `list_comments` |
| Linked PR diff | `get_diff` on the PR URL. Use this when the GitHub CLI can't see the app repo |
| Linked docs and images | `get_document`, `extract_images` |
| Duplicate search | `list_issues` with a keyword query on the team |

## Write (each behind a gate)
| Capability | Tool |
|---|---|
| Comment | `create_comment` (markdown) |
| Move status | `update_issue` with the target state; use only states the team really has |
| Create bug | `create_issue` (title from `tracker.bug.title_format`, labels, assignee) |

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
