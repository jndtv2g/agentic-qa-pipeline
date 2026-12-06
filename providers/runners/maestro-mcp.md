# Maestro MCP (mobile runner)

## Discover
- ToolSearch query `maestro`. Started by the root `.mcp.json` (`maestro mcp`; needs the Maestro CLI).
- Load the syntax reference tool (for example `cheat_sheet`) once per session.

## Read
| Capability | Tool |
|---|---|
| Devices | `list_devices` |
| Screen structure (ids, text, bounds) | `inspect_view_hierarchy` |
| Screenshot | `take_screenshot` |
| Syntax check | `check_flow_syntax` |

## Write (drives the app; non-production builds only)
| Capability | Tool |
|---|---|
| Start a device, launch the app | `start_device`, `launch_app` (app id from `project.config.yaml`) |
| Run flows | `run_flow_files`, or `maestro test --config e2e/config.yaml -e APP_BUNDLE_ID=... <files>` |
| Ad hoc steps | `run_flow` with inline YAML |

## Identifiers and links
Flows tag cases as `case-<id>`. JUnit output (`--format junit --output <file>`) is what gets reported
to test management, only on a yes.

## Quirks
- Maestro sees the accessibility tree only; framework-internal keys are invisible.
- `maestro check-syntax` works even when `--help` doesn't list it on some versions.
- Builds can take a long time: run them in the background.

## Fallback
No Maestro: run the case manually on the device and record what was seen; mark device-only checks
blocked if no device is available.
