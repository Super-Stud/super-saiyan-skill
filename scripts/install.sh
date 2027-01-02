#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd -P)"
REPO_ROOT="$(cd "$SCRIPT_DIR/.." && pwd -P)"
SKILL_SRC="$REPO_ROOT/skills/super-saiyan-skill"
TARGET="${1:-claude}"

case "$TARGET" in
  claude)    dirs=("$HOME/.claude/skills") ;;
  codex)     dirs=("$HOME/.codex/skills") ;;
  cursor)    dirs=("$HOME/.cursor/skills") ;;
  gemini)    dirs=("$HOME/.gemini/skills") ;;
  opencode)  dirs=("$HOME/.config/opencode/skills") ;;
  workbuddy) dirs=("$HOME/.workbuddy/skills") ;;
  openclaw)  dirs=("$HOME/.openclaw/skills") ;;
  agents)    dirs=("$HOME/.agents/skills") ;;
  all)
    dirs=("$HOME/.claude/skills" "$HOME/.codex/skills" "$HOME/.cursor/skills"
          "$HOME/.gemini/skills" "$HOME/.config/opencode/skills" "$HOME/.workbuddy/skills"
          "$HOME/.openclaw/skills" "$HOME/.agents/skills")
    ;;
  *)
    echo "Usage: $0 [claude|codex|cursor|gemini|opencode|workbuddy|openclaw|agents|all]" >&2
    exit 1
    ;;
esac

if [[ ! -f "$SKILL_SRC/SKILL.md" ]]; then
  printf 'Missing skill: %s\n' "$SKILL_SRC/SKILL.md" >&2
  exit 1
fi

is_ours() {
  [[ -L "$1" ]] && [[ "$(readlink "$1")" == "$SKILL_SRC" ]]
}

# Check every destination before installing to any of them in `all` mode.
for dir in "${dirs[@]}"; do
  dest="$dir/super-saiyan-skill"
  if [[ -e "$dir" || -L "$dir" ]] && [[ ! -d "$dir" ]]; then
    printf 'Not a skills directory: %s\n' "$dir" >&2
    exit 1
  fi
  if [[ -e "$dest" || -L "$dest" ]] && ! is_ours "$dest"; then
    printf 'Refusing to overwrite existing installation: %s\n' "$dest" >&2
    exit 1
  fi
done

for dir in "${dirs[@]}"; do
  dest="$dir/super-saiyan-skill"
  if is_ours "$dest"; then
    printf 'Already installed: %s\n' "$dest"
    continue
  fi
  mkdir -p "$dir"
  ln -s "$SKILL_SRC" "$dir/"
  printf 'Installed: %s\n' "$dest"
done
