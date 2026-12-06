# Qase (test management)

## Discover
- ToolSearch query `qase`. The connector's tool prefix has changed between versions; always search.
- Self-hosted MCP: `config/mcp/qase.json` (`@qase/mcp-server`, token from `QASE_API_TOKEN`).
- If several Qase connectors are loaded and one rejects its credentials, GET the affected item
  first (a failed call may still have landed), then retry once on the other.

## Read
| Capability | Call |
|---|---|
| List projects | `qase_api` GET `/v1/project` |
| Suite tree, fields, users | `qase_project_context` with `full: true`; build the tree from `parent_id` |
| Cases in a suite | `qase_api` GET `/v1/case/<code>` query `{suite_id, limit: 100}` |
| One case | `qase_get` (`entity: "case"`, `code`, `id`, `fields: ["*"]`) |
| Enum ids | `qase_api` GET `/v1/system_field` |
| Run stats | `qase_api` GET `/v1/run/<code>/<run_id>` (`stats.statuses`) |
| A run's results | `qase_api` GET `/v1/result/<code>` query `{run: "<id>", limit: 100}` |

## Write (each behind a gate)
| Capability | Call |
|---|---|
| Create suite | `qase_api` POST `/v1/suite/<code>` `{title, parent_id, description}` |
| Create cases | `qase_api` POST `/v1/case/<code>/bulk` `{cases: [{title, description, preconditions, steps: [{action, expected_result}], severity, priority, behavior, suite_id}]}` |
| Create run | `qase_api` POST `/v1/run/<code>` `{title, description, cases: [ids]}` |
| Record result | `qase_api` POST `/v1/result/<code>/<run_id>` `{case_id, status, comment, steps: [{position, status, comment}]}` |
| Update result | `qase_api` PATCH `/v1/result/<code>/<run_id>/<hash>` (works on a closed run) |
| Upload attachment | multipart POST `/v1/attachment/<code>` (see Quirks), then PATCH the result with `{attachments: [hashes]}` |

Never call an upsert with an `id` (that edits an existing case or suite) and never delete without
listing the exact items and getting a yes.

## Field mapping (test-cases.json to a Qase case)

| test-cases.json | Qase field |
|---|---|
| `title` | `title` |
| `description` + ticket line | `description`: the one-line description, then `test_management.case_ticket_line` per ticket on its own line, exact |
| `preconditions` | `preconditions`: one state per line, no bullets |
| `steps[].action` / `steps[].expected` | `steps: [{action, expected_result}]` in order (reads back as classic) |
| `type` | `behavior`: positive 2, negative 3 (edge cases that test invalid input are negative, boundary-valid ones positive) |
| `priority` | `priority`: high 1, medium 2, low 3 |
| (none) | `severity`: normal 4; leave `type` and `automation` unset |
| suite | `suite_id` of the sub-suite the user chose |

Read `/v1/system_field` once if the enums might differ on your workspace.

## Identifiers and links
- Status strings on write: `passed`, `failed`, `blocked`, `skipped`, `invalid`. Reads return
  numbers (1 passed, 2 failed, 3 blocked).
- Case: `https://app.qase.io/project/<code>?suite=<suite_id>&case=<id>`
- Run: `https://app.qase.io/run/<code>/dashboard/<run_id>`
- Qase has no ticket-link field on cases. Link a case to its ticket with the
  `test_management.case_ticket_line` from config, kept exact, so runs can be grouped per ticket.

## Quirks
- **Mixed-case project codes.** Some typed tools (`qase_case_bulk_create`, `qase_suite_upsert`,
  `qase_result_record`, `qase_project_context`) only accept uppercase codes. For a mixed-case code
  use `qase_api` for everything.
- **One result per call.** A single POST lands immediately. A bulk result call returns success but
  lands about a minute later; resending in the meantime creates duplicates. If a bulk call was ever
  sent, wait two minutes and GET before resending.
- **Runs close themselves** once every case has a result. After that, PATCH existing results.
- **PATCH replaces the comment.** Read first, keep the old text, append the new note.
- **Attachments and PATCH.** A PATCH with only `attachments` keeps comment and steps. A PATCH with
  `comment` but no `attachments` clears the attachments: resend the hashes in the same PATCH.
- **Uploads from a Code session.** `qase_api` only sends JSON, so upload with curl and the token
  from the environment (never print it):
  `curl -s -X POST -H "Token: $QASE_API_TOKEN" https://api.qase.io/v1/attachment/<code> -F "file[]=@/abs/shot.png"`
- **`behavior` may not stick** through the API (reads back "Not set"). Tell the user which cases are
  positive and which negative so they can bulk-edit in the UI.
- **Run header status** is set when the run closes and may not follow later PATCHes; `stats` does.
- **QQL lags after deletes.** Trust REST GET (404 means gone) right after a delete.

## Fallback
No Qase tools in the session: write `<ticket>-cases.csv` in the working directory for
Qase > Import > CSV. UTF-8, CRLF. Columns:
`title,description,preconditions,priority,severity,behavior,steps_type,steps_actions,steps_result,suite`.
`steps_type` is `classic`; actions and results are numbered lines in one quoted cell each, same count.
