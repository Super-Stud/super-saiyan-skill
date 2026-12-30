#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "$SCRIPT_DIR/.." && pwd)"
SKILL_SRC="$REPO_ROOT/skills/skill-blueprint-research"
TARGET="${1:-claude}"

install_to() {
  local dest="$1/skill-blueprint-research"
  mkdir -p "$1"
  rm -rf "$dest"
  ln -s "$SKILL_SRC" "$dest"
  echo "Installed skill-blueprint-research -> $dest"
}

case "$TARGET" in
  claude)    install_to "$HOME/.claude/skills" ;;
  codex)     install_to "$HOME/.codex/skills" ;;
  cursor)    install_to "$HOME/.cursor/skills" ;;
  gemini)    install_to "$HOME/.gemini/skills" ;;
  opencode)  install_to "$HOME/.config/opencode/skills" ;;
  workbuddy) install_to "$HOME/.workbuddy/skills" ;;
  openclaw)  install_to "$HOME/.openclaw/skills" ;;
  agents)    install_to "$HOME/.agents/skills" ;;
  all)
    for dir in "$HOME/.claude/skills" "$HOME/.codex/skills" "$HOME/.cursor/skills" "$HOME/.gemini/skills" "$HOME/.config/opencode/skills" "$HOME/.workbuddy/skills" "$HOME/.openclaw/skills" "$HOME/.agents/skills"; do
      install_to "$dir"
    done
    ;;
  *)
    echo "Usage: $0 [claude|codex|cursor|gemini|opencode|workbuddy|openclaw|agents|all]" >&2
    exit 1
    ;;
esac
