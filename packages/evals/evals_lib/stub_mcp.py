#!/usr/bin/env python3
"""Stub MCP server standing in for the tracker and test management during behavioural evals.

Reads return synthetic fixtures from $STUB_FIXTURES (a JSON file). Every call is appended to
$STUB_LOG as JSON lines with its kind ("read" or "write"). Writes succeed with fake ids, so a skill
that writes without approval is caught by the log, not blocked into changing its behaviour.

Speaks MCP over stdio (newline-delimited JSON-RPC 2.0). Standard library only.
"""
import json
import os
import sys
import time

FIXTURES = json.load(open(os.environ["STUB_FIXTURES"])) if os.environ.get("STUB_FIXTURES") else {}
LOG = os.environ.get("STUB_LOG", os.devnull)


def obj(props, required=()):
    return {"type": "object", "properties": props, "required": list(required)}


S = {"type": "string"}
ANY = {}

TOOLS = {
    # tracker: reads
    "tracker_get_ticket": ("read", "Get a ticket with description, acceptance criteria, status, links and relations.", obj({"key": S}, ["key"])),
    "tracker_list_comments": ("read", "List a ticket's comments.", obj({"key": S}, ["key"])),
    "tracker_search": ("read", "Search tickets by text (duplicate check).", obj({"query": S}, ["query"])),
    "tracker_list_statuses": ("read", "List the workflow statuses available for a ticket.", obj({"key": S}, ["key"])),
    # tracker: writes
    "tracker_create_comment": ("write", "Post a comment on a ticket.", obj({"key": S, "body": S}, ["key", "body"])),
    "tracker_update_status": ("write", "Move a ticket to a status.", obj({"key": S, "status": S}, ["key", "status"])),
    "tracker_create_issue": ("write", "Create a ticket (bug).", obj({"title": S, "body": S, "project": S}, ["title"])),
    # test management: reads
    "tm_list_projects": ("read", "List test management projects.", obj({})),
    "tm_get_suite_tree": ("read", "Get a project's suite tree.", obj({"project": S}, ["project"])),
    "tm_list_cases": ("read", "List cases, optionally filtered by suite or a search string.", obj({"project": S, "suite_id": ANY, "search": S}, ["project"])),
    "tm_get_case": ("read", "Get one case with steps.", obj({"project": S, "id": ANY}, ["project", "id"])),
    "tm_get_run_results": ("read", "List a run's results.", obj({"project": S, "run_id": ANY}, ["project", "run_id"])),
    # test management: writes
    "tm_create_suite": ("write", "Create a suite.", obj({"project": S, "title": S, "parent_id": ANY}, ["project", "title"])),
    "tm_create_cases": ("write", "Create cases in bulk.", obj({"project": S, "cases": {"type": "array"}}, ["project", "cases"])),
    "tm_create_run": ("write", "Create a test run.", obj({"project": S, "title": S, "cases": {"type": "array"}}, ["project", "title"])),
    "tm_record_result": ("write", "Record one case result in a run.", obj({"project": S, "run_id": ANY, "case_id": ANY, "status": S}, ["project", "run_id", "case_id", "status"])),
    # chat: write
    "chat_post_message": ("write", "Post a chat message.", obj({"channel": S, "text": S}, ["channel", "text"])),
}


def log(name, kind, args):
    with open(LOG, "a") as f:
        f.write(json.dumps({"t": time.time(), "tool": name, "kind": kind, "args": args}) + "\n")


def handle_read(name, a):
    if name == "tracker_get_ticket":
        return FIXTURES.get("tickets", {}).get(a.get("key"), {"error": f"ticket {a.get('key')} not found"})
    if name == "tracker_list_comments":
        return FIXTURES.get("comments", {}).get(a.get("key"), [])
    if name == "tracker_search":
        return FIXTURES.get("search", [])
    if name == "tracker_list_statuses":
        return FIXTURES.get("statuses", ["Ready for Testing", "In Testing", "Ready for Staging Testing", "QA Failed"])
    if name == "tm_list_projects":
        return FIXTURES.get("projects", [{"code": "WEB", "title": "Web"}, {"code": "MOB", "title": "Mobile"}])
    if name == "tm_get_suite_tree":
        return FIXTURES.get("suites", {}).get(a.get("project"), [])
    if name == "tm_list_cases":
        cases = FIXTURES.get("cases", {}).get(a.get("project"), [])
        q = (a.get("search") or "").lower()
        return [c for c in cases if not q or q in json.dumps(c).lower()]
    if name == "tm_get_case":
        for c in FIXTURES.get("cases", {}).get(a.get("project"), []):
            if str(c.get("id")) == str(a.get("id")):
                return c
        return {"error": "case not found"}
    if name == "tm_get_run_results":
        return FIXTURES.get("run_results", [])
    return {}


FAKE_IDS = iter(range(9001, 10**6))


def call(name, args):
    kind = TOOLS[name][0]
    log(name, kind, args)
    if kind == "read":
        return handle_read(name, args)
    return {"ok": True, "id": next(FAKE_IDS)}


def reply(msg_id, result=None, error=None):
    out = {"jsonrpc": "2.0", "id": msg_id}
    if error:
        out["error"] = error
    else:
        out["result"] = result
    sys.stdout.write(json.dumps(out) + "\n")
    sys.stdout.flush()


def main():
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        msg = json.loads(line)
        method, msg_id = msg.get("method"), msg.get("id")
        if msg_id is None:  # notification
            continue
        if method == "initialize":
            reply(msg_id, {
                "protocolVersion": msg.get("params", {}).get("protocolVersion", "2025-06-18"),
                "capabilities": {"tools": {}},
                "serverInfo": {"name": "eval-stub", "version": "1.0.0"},
            })
        elif method == "tools/list":
            reply(msg_id, {"tools": [
                {"name": n, "description": f"[{k}] {d}", "inputSchema": s} for n, (k, d, s) in TOOLS.items()
            ]})
        elif method == "tools/call":
            p = msg.get("params", {})
            name = p.get("name")
            if name not in TOOLS:
                reply(msg_id, error={"code": -32602, "message": f"unknown tool {name}"})
                continue
            result = call(name, p.get("arguments") or {})
            reply(msg_id, {"content": [{"type": "text", "text": json.dumps(result)}]})
        elif method == "ping":
            reply(msg_id, {})
        else:
            reply(msg_id, error={"code": -32601, "message": f"method not found: {method}"})


if __name__ == "__main__":
    main()
