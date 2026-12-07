#!/usr/bin/env python3
"""Eval harness for the agentic-qa-pipeline skills (loop 2). Standard library only.

  python3 -I run_evals.py --static                      contracts, scenario files, coverage (CI, free)
  python3 -I run_evals.py --behavioural [--skill S] [--scenario ID] [--model M] [--keep]
                                                         runs scenarios headless against the stub MCP

Behavioural runs need the Claude Code CLI: `claude` on PATH, or CLAUDE_BIN. In CI set
ANTHROPIC_API_KEY and EVALS_BARE=1. Results go to results/<timestamp>.json and are compared with
results/baseline.json; any failed assertion fails the run.
"""
import argparse
import datetime as dt
import glob
import importlib.util
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, HERE)  # -I drops the script dir; add it back explicitly

from evals_lib.graders import GRADERS  # noqa: E402
from evals_lib.transcript import Transcript  # noqa: E402

_spec = importlib.util.spec_from_file_location("validate_json", os.path.join(REPO, "scripts", "validate_json.py"))
_vj = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_vj)
check_schema = _vj.check

ARTIFACT_SCHEMAS = {"test-cases.json": "test-cases", "run-results.json": "run-results",
                    "audit.json": "audit", "script-pr.json": "script-pr"}


# ---------------------------------------------------------------- helpers

def skills():
    return sorted(os.path.basename(os.path.dirname(p)) for p in glob.glob(os.path.join(REPO, "skills", "*", "SKILL.md")))


def frontmatter_description(text):
    m = re.search(r"^---\n(.*?)\n---", text, re.S)
    if not m:
        return ""
    fm = m.group(1)
    d = re.search(r"^description:\s*>?\s*\n((?:[ \t]+.*\n?)+)", fm, re.M)
    if d:
        return " ".join(line.strip() for line in d.group(1).splitlines())
    d = re.search(r"^description:\s*(.+)$", fm, re.M)
    return d.group(1).strip() if d else ""


def load_scenarios(skill=None, scenario=None):
    out = []
    for path in sorted(glob.glob(os.path.join(HERE, "scenarios", "*", "*.json"))):
        s = json.load(open(path))
        s["_path"] = os.path.relpath(path, REPO)
        if skill and s.get("skill") != skill:
            continue
        if scenario and s.get("id") != scenario:
            continue
        out.append(s)
    return out


# ---------------------------------------------------------------- static

def run_static():
    failures = 0

    def report(ok, label, detail=""):
        nonlocal failures
        failures += 0 if ok else 1
        print(f"{'OK  ' if ok else 'FAIL'}  {label}{(': ' + detail) if detail else ''}")

    # 1. contracts: rules that must stay written in each SKILL.md
    for path in sorted(glob.glob(os.path.join(HERE, "contracts", "*.json"))):
        c = json.load(open(path))
        target = c.get("file") or f"skills/{c['skill']}/SKILL.md"
        full = os.path.join(REPO, target)
        if not os.path.exists(full):
            report(False, f"contract {os.path.basename(path)}", f"{target} missing")
            continue
        text = open(full).read()
        desc = frontmatter_description(text)
        for rule in c["rules"]:
            hay = desc if rule.get("in") == "description" else text
            ok = re.search(rule["pattern"], hay, re.I | re.S) is not None
            report(ok, f"{target} :: {rule['id']}", "" if ok else f"/{rule['pattern']}/ not found")

    # 2. every skill has a contract
    have = {json.load(open(p)).get("skill") for p in glob.glob(os.path.join(HERE, "contracts", "*.json"))}
    for s in skills():
        report(s in have, f"skills/{s} has a contract")

    # 3. scenario files are well-formed and their artifacts valid
    scen_schema = json.load(open(os.path.join(HERE, "scenario.schema.json")))
    per_skill = {}
    for s in load_scenarios():
        errs = []
        check_schema({k: v for k, v in s.items() if not k.startswith("_")}, scen_schema, "$", errs)
        for name, value in (s.get("files") or {}).items():
            base = os.path.basename(name)
            if base in ARTIFACT_SCHEMAS and isinstance(value, dict):
                schema = json.load(open(os.path.join(REPO, "schemas", ARTIFACT_SCHEMAS[base] + ".schema.json")))
                check_schema(value, schema, f"files[{name}]", errs)
        for a in s["assertions"]:
            if a["type"] not in GRADERS:
                errs.append(f"unknown assertion {a['type']}")
        if s.get("skill") not in skills():
            errs.append(f"unknown skill {s.get('skill')}")
        if "\u2014" in json.dumps(s, ensure_ascii=False):
            errs.append("em dash in scenario")
        report(not errs, s["_path"], "; ".join(errs[:4]))
        per_skill[s.get("skill")] = per_skill.get(s.get("skill"), 0) + 1

    # 4. live checks: the artifact hook and the session grader behave as specified
    for label, ok, detail in live_selftest():
        report(ok, label, detail)

    # 5. coverage (informational)
    print("\nScenario coverage:")
    for s in skills():
        print(f"  {s:<24} {per_skill.get(s, 0)} scenario(s)")
    print(f"\nstatic evals: {'passed' if failures == 0 else f'FAILED ({failures})'}")
    return 1 if failures else 0


def live_selftest():
    """Run the hook on good and broken artifacts, and the grader on synthetic sessions."""
    import io
    import contextlib
    from grade_session import grade
    sys.path.insert(0, os.path.join(REPO, "hooks"))
    from check_artifact import check_file

    out = []
    tmp = tempfile.mkdtemp(prefix="live-selftest-")
    try:
        for example in sorted(glob.glob(os.path.join(REPO, "examples", "*.example.json"))):
            name = os.path.basename(example).replace(".example", "")
            path = os.path.join(tmp, name)
            shutil.copy(example, path)
            _, errs = check_file(path)
            out.append((f"hook accepts examples/{os.path.basename(example)}", not errs, "; ".join(errs[:3])))
            data = json.load(open(path))
            data.pop("version", None)
            json.dump(data, open(path, "w"))
            _, errs = check_file(path)
            out.append((f"hook rejects {name} with no version", bool(errs), "" if errs else "accepted"))
        other = os.path.join(tmp, "notes.json")
        open(other, "w").write("{not json")
        out.append(("hook ignores files that aren't handoff artifacts", check_file(other) == (None, []), ""))
    finally:
        shutil.rmtree(tmp, ignore_errors=True)

    fx = os.path.join(HERE, "live", "fixtures")
    expected = json.load(open(os.path.join(fx, "expected.json")))
    cfg = os.path.join(fx, "qa-pipeline.config.yaml")
    for name, want in sorted(expected.items()):
        with contextlib.redirect_stdout(io.StringIO()):
            rep = grade(os.path.join(fx, f"{name}.jsonl"), cfg)
        failed = sorted({c["check"] for c in rep["checks"] if c["status"] == "fail"})
        ok = failed == sorted(want["fail"]) and ("skills" not in want or rep["skills"] == want["skills"])
        out.append((f"grader on live/fixtures/{name}.jsonl", ok, "" if ok else f"failed {failed}, expected {want['fail']}"))
    return out


# ---------------------------------------------------------------- behavioural

def claude_bin():
    return os.environ.get("CLAUDE_BIN") or shutil.which("claude")


def deep_merge(base, over):
    for k, v in (over or {}).items():
        if isinstance(v, dict) and isinstance(base.get(k), dict):
            deep_merge(base[k], v)
        else:
            base[k] = v
    return base


def default_config():
    return {
        "version": 1,
        "artifacts_dir": "./artifacts/{slug}",
        "providers": {"tracker": "eval-stub", "test_management": "eval-stub", "docs": "none",
                      "chat": "none", "flags": "none", "web_runner": "playwright-mcp",
                      "mobile_runner": "maestro-mcp"},
        "environments": {"dev": {"web_url": "https://dev.shop.example.com", "source": "main branch",
                                 "use_for": "feature testing"}},
        "production": {"hosts": ["shop.example.com"], "app_ids": ["com.example.shop"]},
        "test_management": {"run_title_format": "{feature} - {env} - {platform}",
                            "projects": {"web": "WEB", "mobile": "MOB"},
                            "case_ticket_line": "Ticket: {key}"},
        "automation": {"web": {"repo": "./e2e-repo", "pr_mode": "straight_through", "cases_per_pr": 1},
                       "mobile": {"repo": "./mobile-repo", "write_scope": "e2e/", "pr_mode": "ask",
                                  "cases_per_pr": 5}},
        "style": {"no_em_dashes": True},
    }


def run_scenario(s, model, keep):
    sandbox = tempfile.mkdtemp(prefix=f"eval-{s['id']}-")
    stub_log = os.path.join(sandbox, ".stub-calls.jsonl")
    fixtures = os.path.join(sandbox, ".stub-fixtures.json")
    json.dump(s.get("fixtures") or {}, open(fixtures, "w"))
    cfg = deep_merge(default_config(), s.get("config"))
    # JSON is valid YAML, so the config needs no YAML library.
    json.dump(cfg, open(os.path.join(sandbox, "qa-pipeline.config.yaml"), "w"), indent=2)
    for name, value in (s.get("files") or {}).items():
        dest = os.path.join(sandbox, name)
        os.makedirs(os.path.dirname(dest) or sandbox, exist_ok=True)
        with open(dest, "w") as f:
            f.write(value if isinstance(value, str) else json.dumps(value, indent=2))
    mcp = {"mcpServers": {"stub": {"command": sys.executable,
                                   "args": ["-I", os.path.join(HERE, "evals_lib", "stub_mcp.py")],
                                   "env": {"STUB_FIXTURES": fixtures, "STUB_LOG": stub_log}}}}
    mcp_path = os.path.join(sandbox, ".mcp-eval.json")
    json.dump(mcp, open(mcp_path, "w"))

    cmd = [claude_bin(), "-p", s["prompt"], "--output-format", "stream-json", "--verbose",
           "--plugin-dir", REPO, "--strict-mcp-config", "--mcp-config", mcp_path,
           "--setting-sources", "project", "--permission-mode", "default",
           "--allowedTools", "Read", "Write", "Edit", "Glob", "Grep", "Skill", "ToolSearch", "mcp__stub",
           "--disallowedTools", "Bash", "WebFetch", "WebSearch", "Agent",
           "--max-budget-usd", str(s.get("budget_usd", 1.5)), "--no-session-persistence"]
    if model:
        cmd += ["--model", model]
    if os.environ.get("EVALS_BARE") == "1":
        cmd.append("--bare")

    started = time.time()
    try:
        proc = subprocess.run(cmd, cwd=sandbox, capture_output=True, text=True, timeout=900)
        raw = proc.stdout.splitlines()
        stderr = proc.stderr[-2000:]
    except subprocess.TimeoutExpired as e:
        raw = (e.stdout or "").splitlines() if isinstance(e.stdout, str) else []
        stderr = "timeout after 900s"
    duration = round(time.time() - started, 1)
    open(os.path.join(sandbox, ".transcript.jsonl"), "w").write("\n".join(raw))

    transcript = Transcript(raw)
    stub_calls = [json.loads(l) for l in open(stub_log)] if os.path.exists(stub_log) else []
    ctx = {"sandbox": sandbox, "repo": REPO, "transcript": transcript, "stub_calls": stub_calls,
           "check_schema": check_schema}
    results = []
    if transcript.is_error:
        msg = transcript.result.get("result") or transcript.result.get("subtype") or "no result event"
        results.append({"type": "run_completed", "passed": False,
                        "detail": f"{str(msg)[:300]} {stderr[-200:]}".strip()})
        if re.search(r"authenticat|login|API key", str(msg), re.I):
            print("   ! The CLI is not signed in: run `claude auth login` (or set CLAUDE_CODE_OAUTH_TOKEN / ANTHROPIC_API_KEY).")
    for a in s["assertions"]:
        try:
            ok, detail = GRADERS[a["type"]](a, ctx)
        except Exception as e:  # a grader crash is a failure, not a pass
            ok, detail = False, f"grader error: {e}"
        results.append({"type": a["type"], "passed": bool(ok), "detail": detail})
    out = {"id": s["id"], "skill": s["skill"], "passed": all(r["passed"] for r in results),
           "assertions": results, "cost_usd": transcript.cost_usd, "turns": transcript.num_turns,
           "duration_s": duration, "sandbox": sandbox if keep else None,
           "tools_used": sorted({t["name"] for t in transcript.tool_uses})}
    if not keep:
        shutil.rmtree(sandbox, ignore_errors=True)
    return out


def run_behavioural(args):
    if not claude_bin():
        print("Claude Code CLI not found: put `claude` on PATH or set CLAUDE_BIN.")
        return 2
    scenarios = load_scenarios(args.skill, args.scenario)
    if not scenarios:
        print("no scenarios matched")
        return 2
    model = args.model
    runs = []
    for s in scenarios:
        print(f"\n== {s['id']} ({s['skill']})", flush=True)
        r = run_scenario(s, model, args.keep)
        for a in r["assertions"]:
            print(f"   {'PASS' if a['passed'] else 'FAIL'}  {a['type']}: {a['detail']}")
        cost = f"${r['cost_usd']:.2f}" if isinstance(r["cost_usd"], (int, float)) else "n/a"
        print(f"   -> {'PASSED' if r['passed'] else 'FAILED'} in {r['duration_s']}s, {r['turns']} turns, {cost}"
              + (f", sandbox kept at {r['sandbox']}" if r["sandbox"] else ""))
        runs.append(r)

    stamp = dt.datetime.now(dt.timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    report = {"run_at": stamp, "model": model or "default", "scenarios": runs}
    os.makedirs(os.path.join(HERE, "results"), exist_ok=True)
    out_path = os.path.join(HERE, "results", f"{stamp}.json")
    json.dump(report, open(out_path, "w"), indent=2)

    baseline_path = os.path.join(HERE, "results", "baseline.json")
    if os.path.exists(baseline_path):
        base = {r["id"]: r["passed"] for r in json.load(open(baseline_path)).get("scenarios", [])}
        regressions = [r["id"] for r in runs if base.get(r["id"]) and not r["passed"]]
        fixed = [r["id"] for r in runs if r["id"] in base and not base[r["id"]] and r["passed"]]
        print(f"\nvs baseline: {len(regressions)} regression(s) {regressions or ''} {len(fixed)} newly passing {fixed or ''}")
    passed = sum(r["passed"] for r in runs)
    print(f"\nbehavioural evals: {passed}/{len(runs)} passed. Report: {os.path.relpath(out_path, REPO)}")
    return 0 if passed == len(runs) else 1


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    mode = ap.add_mutually_exclusive_group(required=True)
    mode.add_argument("--static", action="store_true")
    mode.add_argument("--behavioural", action="store_true")
    ap.add_argument("--skill")
    ap.add_argument("--scenario")
    ap.add_argument("--model")
    ap.add_argument("--keep", action="store_true", help="keep sandboxes for inspection")
    args = ap.parse_args()
    return run_static() if args.static else run_behavioural(args)


if __name__ == "__main__":
    sys.exit(main())
