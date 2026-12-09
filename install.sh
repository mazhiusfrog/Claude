#!/usr/bin/env bash
# Link every skill in ./skills into ~/.claude/skills so Claude Code can use it in all projects.
# Safe to re-run. Never overwrites a real (non-link) folder of the same name.
set -euo pipefail
SRC="$(cd "$(dirname "$0")" && pwd)/skills"
DEST="$HOME/.claude/skills"
mkdir -p "$DEST"
for dir in "$SRC"/*/; do
  name="$(basename "$dir")"
  target="$DEST/$name"
  if [ -e "$target" ] && [ ! -L "$target" ]; then
    echo "skip  $name (a real folder already exists at $target)"
    continue
  fi
  ln -sfn "${dir%/}" "$target"
  echo "link  $name"
done
