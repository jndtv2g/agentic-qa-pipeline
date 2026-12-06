#!/usr/bin/env bash
# Lint the skills: frontmatter, referenced files, em dashes, handoff example.
# Em dashes are warnings by default (some baseline files quote text that has them);
# pass --strict to make them fail.
set -uo pipefail
repo="$(cd "$(dirname "$0")/.." && pwd)"
cd "$repo"
strict=0; [ "${1:-}" = "--strict" ] && strict=1
fail=0; warn=0
shopt -s nullglob
skill_files=(skills/*/SKILL.md)
[ ${#skill_files[@]} -eq 0 ] && echo "INFO  no skills yet"

for f in ${skill_files[@]+"${skill_files[@]}"}; do
  skill="$(dirname "$f")"
  if [ "$(head -1 "$f")" != "---" ] || ! grep -q '^name: ' "$f" || ! grep -q '^description:' "$f"; then
    echo "FAIL  $f: missing frontmatter (---, name, description)"; fail=1
  fi
  name="$(sed -n 's/^name: *//p' "$f" | head -1)"
  [ "$name" = "$(basename "$skill")" ] || { echo "FAIL  $f: name '$name' does not match folder"; fail=1; }
  for ref in $(grep -oE '(references|scripts)/[A-Za-z0-9._-]+' "$f" | sort -u); do
    # own skill first, then sibling skills (e.g. "see qa-test-run's references/x.md")
    [ -e "$skill/$ref" ] || ls skills/*/"$ref" >/dev/null 2>&1 || { echo "FAIL  $f: references missing file $ref"; fail=1; }
  done
  # paths from the pipeline root (placeholders like <role> are skipped)
  for ref in $(grep -oE '(shared|providers|schemas|examples|config)/[A-Za-z0-9._/-]+\.(md|json|yaml)' "$f" | sort -u); do
    [ -e "$ref" ] || { echo "FAIL  $f: references missing file $ref"; fail=1; }
  done
done

dash=$(git ls-files -co --exclude-standard | grep -vE '^\.scrub-denylist$' | tr '\n' '\0' | xargs -0 grep -lI $'\xe2\x80\x94' 2>/dev/null || true)
if [ -n "$dash" ]; then
  for d in $dash; do echo "WARN  em dash (U+2014) in $d"; done
  warn=1; [ $strict -eq 1 ] && fail=1
fi

for example in examples/*.example.json; do
  schema="schemas/$(basename "$example" .example.json).schema.json"
  if [ -f "$schema" ]; then
    python3 -I scripts/validate_json.py "$schema" "$example" || fail=1
  else
    echo "FAIL  $example: no matching $schema"; fail=1
  fi
done

[ $fail -eq 0 ] && echo "check-skills: passed$([ $warn -eq 1 ] && echo ' (with warnings)')" || echo "check-skills: FAILED"
exit $fail
