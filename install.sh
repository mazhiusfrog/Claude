#!/usr/bin/env bash
# Link skills (./skills/*) into ~/.claude/skills and agents (./agents/*.md) into ~/.claude/agents,
# so Claude Code can use them in all projects. Safe to re-run. Never overwrites a real file/folder.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")" && pwd)"

link() {  # link <source> <destination>
  local src="$1" dest="$2" name
  name="$(basename "$dest")"
  if [ -e "$dest" ] && [ ! -L "$dest" ]; then
    echo "skip  $name (a real file/folder already exists at $dest)"
    return
  fi
  ln -sfn "$src" "$dest"
  echo "link  $name"
}

mkdir -p "$HOME/.claude/skills" "$HOME/.claude/agents"
for dir in "$ROOT"/skills/*/; do
  link "${dir%/}" "$HOME/.claude/skills/$(basename "$dir")"
done
for file in "$ROOT"/agents/*.md; do
  [ -e "$file" ] && link "$file" "$HOME/.claude/agents/$(basename "$file")"
done
