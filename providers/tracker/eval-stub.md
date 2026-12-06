# Eval stub (tracker)

**For behavioural evals only.** `packages/evals` starts a stub MCP server named `stub`; reads return
synthetic fixtures and every write is logged. Treat it exactly like a real tracker: every write is
behind its gate.

## Discover
ToolSearch query `stub tracker`. Tools are `mcp__stub__tracker_*`.

## Read
| Capability | Tool |
|---|---|
| Ticket (description, criteria, links, relations) | `tracker_get_ticket` |
| Comments | `tracker_list_comments` |
| Duplicate search | `tracker_search` |
| Workflow statuses | `tracker_list_statuses` |

## Write (each behind a gate)
| Capability | Tool |
|---|---|
| Comment | `tracker_create_comment` |
| Move status | `tracker_update_status` |
| Create bug | `tracker_create_issue` |

## Identifiers and links
Key: `<PROJECT>-<number>`. Link: `https://tracker.example.com/browse/<KEY>`.

## Quirks
None. Results are synthetic.

## Fallback
Not applicable.
