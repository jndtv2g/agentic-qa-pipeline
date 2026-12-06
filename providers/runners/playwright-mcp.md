# Playwright MCP (web runner)

## Discover
- ToolSearch query `playwright browser`. Started by the root `.mcp.json` (`@playwright/mcp`, pinned).

## Read
| Capability | Tool |
|---|---|
| Page structure, roles, names | `browser_snapshot` |
| Console, network | `browser_console_messages`, `browser_network_requests` |
| Screenshot | `browser_take_screenshot` |

## Write (drives the app; the app under test must not be production)
| Capability | Tool |
|---|---|
| Tabs and isolated contexts | `browser_tabs` (`new` with `isolatedContext`, `select`) |
| Navigate, click, type, forms | `browser_navigate`, `browser_click`, `browser_type`, `browser_fill_form` |
| Scripted checks | `browser_run_code_unsafe`: short, at most two page loads, explicit timeouts |
| Emulation | `browser_emulate_media`, `browser_resize` |

## Identifiers and links
Locators the run used go into `run-results.json` `selectors_seen` (test id, role, label, text).

## Quirks
- One shared browser across sessions: always select your own tab; never close another context.
- Screenshots and downloads land in the server's workspace; move them to the artifacts folder.
- Chromium only by default: Safari and real screen readers are blocked, not passed.
- A long scripted call can time out and restart the browser, losing every sign-in.

## Fallback
No Playwright MCP: give the user the manual steps and record their observations as results.
