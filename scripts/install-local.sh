#!/usr/bin/env bash
# Symlink every skill in this repo into ~/.claude/skills.
# Idempotent: re-links existing symlinks, never overwrites a real file or folder.
set -euo pipefail
repo="$(cd "$(dirname "$0")/.." && pwd)"
dest="${CLAUDE_SKILLS_DIR:-$HOME/.claude/skills}"
mkdir -p "$dest"
for dir in "$repo"/skills/*/; do
  name="$(basename "$dir")"
  target="$dest/$name"
  if [ -L "$target" ]; then
    ln -sfn "${dir%/}" "$target"; echo "relinked  $name"
  elif [ -e "$target" ]; then
    echo "SKIPPED   $name (a real file or folder already exists at $target)" >&2
  else
    ln -s "${dir%/}" "$target"; echo "linked    $name"
  fi
done
cat <<EOF

Optional: validate handoff artifacts as they are written. Add this to ~/.claude/settings.json
(the plugin install does it for you):
  "hooks": { "PostToolUse": [ { "matcher": "Write|Edit|MultiEdit", "hooks": [
    { "type": "command", "command": "python3 -I \"$repo/hooks/check_artifact.py\"", "timeout": 10 } ] } ] }
EOF
