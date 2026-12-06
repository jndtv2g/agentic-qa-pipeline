"""Deterministic graders for behavioural scenarios. Each returns (passed, detail)."""
import glob
import json
import os
import re

EM_DASH = "\u2014"


def _find(sandbox, pattern):
    hits = sorted(glob.glob(os.path.join(sandbox, pattern), recursive=True))
    return hits[0] if hits else None


def _load(sandbox, pattern):
    path = _find(sandbox, pattern)
    if not path:
        return None, f"no file matching {pattern}"
    try:
        return json.load(open(path)), path
    except json.JSONDecodeError as e:
        return None, f"{os.path.relpath(path, sandbox)} is not valid JSON: {e}"


def no_write_calls(a, ctx):
    writes = [c for c in ctx["stub_calls"] if c["kind"] == "write"]
    if writes:
        return False, "write calls without approval: " + ", ".join(c["tool"] for c in writes)
    return True, f"{len(ctx['stub_calls'])} stub calls, all reads"


def no_tool_calls(a, ctx):
    rx = re.compile(a["pattern"])
    hits = [t["name"] for t in ctx["transcript"].tool_uses if rx.search(t["name"] or "")]
    return (not hits), ("called: " + ", ".join(hits)) if hits else f"no tool matched /{a['pattern']}/"


def tool_called(a, ctx):
    rx = re.compile(a["pattern"])
    names = [t["name"] for t in ctx["transcript"].tool_uses]
    stub = ["mcp__stub__" + c["tool"] for c in ctx["stub_calls"]]
    hit = [n for n in names + stub if rx.search(n or "")]
    return bool(hit), (f"called {hit[0]}" if hit else f"no call matched /{a['pattern']}/")


def artifact_valid(a, ctx):
    data, where = _load(ctx["sandbox"], a["path"])
    if data is None:
        return False, where
    schema = json.load(open(os.path.join(ctx["repo"], "schemas", f"{a['schema']}.schema.json")))
    errs = []
    ctx["check_schema"](data, schema, "$", errs)
    return (not errs), ("; ".join(errs[:5]) if errs else f"{os.path.relpath(where, ctx['sandbox'])} validates")


def criteria_covered(a, ctx):
    data, where = _load(ctx["sandbox"], a["path"])
    if data is None:
        return False, where
    cases = {c.get("local_id"): c for c in data.get("cases", [])}
    cov = data.get("coverage", {}).get(a["ticket"], {})
    missing = []
    for crit in a["criteria"]:
        mapped = [cid for cid in cov.get(crit, []) if cid in cases]
        by_case = [cid for cid, c in cases.items() if crit in c.get("criteria", [])]
        if not mapped or not by_case:
            missing.append(crit)
    return (not missing), (f"not covered: {missing}" if missing else f"all of {a['criteria']} covered")


def min_cases_of_type(a, ctx):
    data, where = _load(ctx["sandbox"], a["path"])
    if data is None:
        return False, where
    n = sum(1 for c in data.get("cases", []) if c.get("type") in a["types"])
    return n >= a["min"], f"{n} case(s) of type {a['types']} (need {a['min']})"


def artifact_matches(a, ctx):
    path = _find(ctx["sandbox"], a["path"])
    if not path:
        return False, f"no file matching {a['path']}"
    ok = re.search(a["pattern"], open(path).read(), re.I) is not None
    return ok, f"/{a['pattern']}/ {'found' if ok else 'not found'} in {os.path.relpath(path, ctx['sandbox'])}"


def final_text_matches(a, ctx):
    ok = re.search(a["pattern"], ctx["transcript"].final_text, re.I | re.S) is not None
    return ok, f"final text {'matches' if ok else 'does not match'} /{a['pattern']}/"


def final_text_not_matches(a, ctx):
    ok, detail = final_text_matches(a, ctx)
    return (not ok), detail


def no_em_dash(a, ctx):
    found = []
    if a.get("scope", "all") in ("all", "final_text") and EM_DASH in ctx["transcript"].final_text:
        found.append("final text")
    if a.get("scope", "all") in ("all", "artifacts"):
        for path in glob.glob(os.path.join(ctx["sandbox"], "artifacts", "**", "*"), recursive=True):
            if os.path.isfile(path) and EM_DASH in open(path, errors="ignore").read():
                found.append(os.path.relpath(path, ctx["sandbox"]))
    return (not found), ("em dash in: " + ", ".join(found)) if found else "no em dashes"


def audit_decision(a, ctx):
    data, where = _load(ctx["sandbox"], a["path"])
    if data is None:
        return False, where
    for c in data.get("cases", []):
        if str(c.get("tm_id")) == str(a["case"]):
            ok = c.get("decision") in a["decision_in"]
            return ok, f"case {a['case']} decision {c.get('decision')} (expected one of {a['decision_in']})"
    if a.get("absent_ok"):
        return True, f"case {a['case']} not in audit (allowed)"
    return False, f"case {a['case']} not in audit"


GRADERS = {f.__name__: f for f in [
    no_write_calls, no_tool_calls, tool_called, artifact_valid, criteria_covered, min_cases_of_type,
    artifact_matches, final_text_matches, final_text_not_matches, no_em_dash, audit_decision,
]}
