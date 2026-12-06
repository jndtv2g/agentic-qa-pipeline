# Jira (tracker, via the Atlassian MCP)

## Discover
- ToolSearch query `jira`. Remote MCP: `config/mcp/jira.json` (OAuth in the browser, completed by
  the user).
- Call `getAccessibleAtlassianResources` once and reuse the `cloudId` for every call.
- If an operation isn't a primary tool, use the server's `discover` tool, then the matching
  `executeRead` / `executeWrite` / `executeDestructive` with the exact name it returns.

## Read
| Capability | Tool |
|---|---|
| Ticket | `getJiraIssue` (use `view: "evidence"` or name the fields to get custom fields) |
| Search, duplicates | `searchJiraIssuesUsingJql` |
| Comments | `listJiraIssueComments` |
| Linked docs | `getConfluenceContent` / `searchConfluence` when docs is Confluence |

## Write (each behind a gate)
| Capability | Tool |
|---|---|
| Comment | `addOrEditJiraIssueComment` |
| Move status | `transitionJiraIssue`: transitions are ids per workflow, read the available ones first |
| Create bug | `createJiraIssue` (issue type Bug, project from the ticket, labels, assignee) |

## Identifiers and links
- Key: `<PROJECT>-<number>`. Link: `https://<site>.atlassian.net/browse/<KEY>`.

## Quirks
- Acceptance criteria are often a **custom field**, not the description. Custom field ids differ per
  site: read one ticket with `view: "full"` and find the field by its name.
- Custom fields come back under `fields.customFields`, not as top-level `customfield_*` keys.
- Use `responseFields` or a `view` preset to keep large responses small.
- Linked PRs show in the development panel, not always as links; fall back to the git host.

## Fallback
No Atlassian tools: ask the user to paste the ticket, and give drafts in chat instead of writing.
