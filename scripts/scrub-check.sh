#!/usr/bin/env bash
# Fail if the tree (or, with --history, any commit) contains proprietary or personal data.
#
# Generic detectors are built in. Organisation-specific terms live in .scrub-denylist, which is
# gitignored because the list itself is sensitive. One entry per line:
#   plain term     matched case-insensitively as a whole word
#   re:<regex>     extended regex, case-insensitive
# False positives: add a regex to .scrub-allow (committed); matching lines are ignored.
set -uo pipefail
repo="$(cd "$(dirname "$0")/.." && pwd)"
cd "$repo"
history=0; [ "${1:-}" = "--history" ] && history=1

patterns=(
  're:[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}'        # UUIDs (org/project ids)
  're:\b[CGSUW]0[A-Z0-9]{8,11}\b'                                          # Slack channel/user/group ids
  're:(notion\.so|notion\.site|app\.notion\.com)/[A-Za-z0-9]'              # Notion pages
  're:linear\.app/[a-z0-9-]+/(issue|project|team)'                         # Linear workspace links
  're:[a-z0-9-]+\.atlassian\.net'                                          # Jira/Confluence sites
  're:[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}'                      # email addresses
  're:(ghp|gho|github_pat|xox[abpr])_?[A-Za-z0-9_]{16,}'                   # tokens
)
if [ -f .scrub-denylist ]; then
  while IFS= read -r line; do
    line="${line%%#*}"; line="$(echo "$line" | sed 's/[[:space:]]*$//')"
    [ -z "$line" ] && continue
    case "$line" in re:*) patterns+=("$line");; *) patterns+=("re:\\b$line\\b");; esac
  done < .scrub-denylist
else
  echo "WARN  no .scrub-denylist: only generic detectors run (see scripts/scrub-check.sh)"
fi

allow='(noreply@anthropic\.com|@example\.(com|org)|<site>\.atlassian\.net|<workspace>)'
[ -f .scrub-allow ] && while IFS= read -r a; do [ -n "$a" ] && allow="$allow|$a"; done < .scrub-allow

regex=""
for p in "${patterns[@]}"; do regex="${regex:+$regex|}${p#re:}"; done

hits=0
files=$(git ls-files -co --exclude-standard | grep -vE '^(\.scrub-allow|scripts/scrub-check\.sh)$' | grep -vE '(^|/)(pnpm-lock\.yaml|package-lock\.json|yarn\.lock)$')
if [ -n "$files" ]; then
  out=$(echo "$files" | tr '\n' '\0' | xargs -0 grep -nIiE "$regex" 2>/dev/null | grep -viE "$allow" || true)
  [ -n "$out" ] && { echo "$out" | sed 's/^/FAIL  /'; hits=1; }
fi
# Binary build output is skipped by the text scan above but can embed local paths (Python caches do).
junk=$(git ls-files -co --exclude-standard | grep -E '(^|/)__pycache__/|\.py[co]$|(^|/)\.DS_Store$' || true)
[ -n "$junk" ] && { echo "$junk" | sed 's/^/FAIL  build output, may embed local paths: /'; hits=1; }
if [ $history -eq 1 ] && git rev-parse -q --verify HEAD >/dev/null; then
  out=$(git log -p --all --format='commit %h' -- . ':!.scrub-allow' ':!scripts/scrub-check.sh' ':(glob,exclude)**/pnpm-lock.yaml' ':(glob,exclude)**/package-lock.json' ':(glob,exclude)**/yarn.lock' \
        | grep -E '^(commit |\+)' | grep -iE "^commit |$regex" | grep -viE "$allow" \
        | awk '/^commit /{c=$0; next} {print c": "$0}' || true)
  [ -n "$out" ] && { echo "$out" | sed 's/^/FAIL  history /'; hits=1; }
fi

[ $hits -eq 0 ] && echo "scrub-check: passed" || { echo "scrub-check: FAILED (remove the data, or allowlist a false positive in .scrub-allow)"; exit 1; }
