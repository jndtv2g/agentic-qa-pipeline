# Eval stub (test management)

**For behavioural evals only.** Same stub MCP server as the tracker stub; every write is logged.

## Discover
ToolSearch query `stub tm`. Tools are `mcp__stub__tm_*`.

## Read
| Capability | Tool |
|---|---|
| Projects | `tm_list_projects` |
| Suite tree | `tm_get_suite_tree` |
| Cases in a project (filter by suite or search text) | `tm_list_cases` |
| One case | `tm_get_case` |
| A run's results | `tm_get_run_results` |

## Write (each behind a gate)
| Capability | Tool |
|---|---|
| Create suite | `tm_create_suite` |
| Create cases | `tm_create_cases` |
| Create run | `tm_create_run` |
| Record result | `tm_record_result` |

## Identifiers and links
Case: `https://tm.example.com/<project>/case/<id>`. Run: `https://tm.example.com/<project>/run/<id>`.

## Quirks
None. Results are synthetic.

## Fallback
Not applicable.
