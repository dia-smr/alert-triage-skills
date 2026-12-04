#!/usr/bin/env bash
# Copy the skills into the folder your agent reads skills from.
# Usage: ./install.sh [claude|codex|cursor|project] [target-dir]
#   claude  -> ~/.claude/skills        (Claude Code, user level)
#   codex   -> ~/.codex/skills         (Codex CLI, user level)
#   cursor  -> ./.cursor/skills        (Cursor, current project)
#   project -> ./.claude/skills        (Claude Code, current project; commit it for the team)
set -euo pipefail
here="$(cd "$(dirname "$0")" && pwd)"
case "${1:-claude}" in
  claude)  dest="${2:-$HOME/.claude/skills}" ;;
  codex)   dest="${2:-$HOME/.codex/skills}" ;;
  cursor)  dest="${2:-$PWD/.cursor/skills}" ;;
  project) dest="${2:-$PWD/.claude/skills}" ;;
  *) echo "unknown target: $1" >&2; exit 2 ;;
esac
mkdir -p "$dest"
for d in "$here"/skills/*/; do
  name="$(basename "$d")"
  rm -rf "${dest:?}/$name"
  cp -r "$d" "$dest/$name"
  echo "installed $name -> $dest/$name"
done
