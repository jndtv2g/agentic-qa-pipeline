#!/usr/bin/env python3
"""PostToolUse hook: validate a pipeline handoff artifact the moment it is written.

Claude Code runs this after every Write, Edit or MultiEdit. When the file is one of the four
handoff artifacts (test-cases.json, run-results.json, audit.json, script-pr.json), it is checked
against schemas/<name>.schema.json. An invalid file is reported back to Claude with the errors so
it fixes the file before the next stage reads it. Any other file is ignored.

Standard library only, no network, no model call. It never blocks the user: a crash or an
unreadable event exits 0 silently.
"""
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))  # -I drops the script dir; add the validator

from validate_json import validate  # noqa: E402

ARTIFACTS = {"test-cases.json": "test-cases", "run-results.json": "run-results",
             "audit.json": "audit", "script-pr.json": "script-pr"}
MARKER = "[agentic-qa artifact check]"
MAX_ERRORS = 15


def check_file(path):
    """Return (schema_name, errors) for an artifact path, or (None, []) when it isn't one."""
    name = ARTIFACTS.get(os.path.basename(path))
    if not name or not os.path.isfile(path):
        return None, []
    try:
        with open(path) as f:
            data = json.load(f)
    except json.JSONDecodeError as e:
        return name, [f"not valid JSON: {e}"]
    with open(os.path.join(ROOT, "schemas", f"{name}.schema.json")) as f:
        schema = json.load(f)
    return name, validate(data, schema)


def main():
    try:
        event = json.load(sys.stdin)
        tool_input = event.get("tool_input") or {}
        path = tool_input.get("file_path") or tool_input.get("path") or ""
        if not path:
            return 0
        if not os.path.isabs(path):
            path = os.path.join(event.get("cwd") or os.getcwd(), path)
        name, errors = check_file(path)
    except Exception:
        return 0
    if not name or not errors:
        return 0
    shown = errors[:MAX_ERRORS]
    more = f"\n  ...and {len(errors) - MAX_ERRORS} more" if len(errors) > MAX_ERRORS else ""
    reason = (f"{MARKER} {path} does not validate against schemas/{name}.schema.json, so the next "
              f"stage can't use it. Fix these and save it again:\n  " + "\n  ".join(shown) + more)
    print(json.dumps({"decision": "block", "reason": reason}))
    return 0


if __name__ == "__main__":
    sys.exit(main())
