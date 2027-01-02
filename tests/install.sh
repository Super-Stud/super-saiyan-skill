#!/usr/bin/env bash
set -euo pipefail

root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd -P)"
test_home="$(mktemp -d "${TMPDIR:-/tmp}/saiyan-install.XXXXXX")"
trap 'rm -rf "$test_home"' EXIT

install_skill() {
  local home="$1"
  shift
  HOME="$test_home/$home" bash "$root/scripts/install.sh" "$@"
}

expect_refusal() {
  local output
  if output="$(install_skill "$@" 2>&1)"; then
    printf 'Expected a refusal: %s\n' "$*" >&2
    exit 1
  fi
  [[ "$output" == *'Refusing to overwrite existing installation:'* ]]
}

install_skill empty
installed="$test_home/empty/.claude/skills/super-saiyan-skill"
[[ "$(readlink "$installed")" == "$root/skills/super-saiyan-skill" ]]
[[ -r "$installed/references/evidence.md" ]]
[[ -r "$installed/references/verification.md" ]]
[[ "$(install_skill empty)" == 'Already installed: '* ]]
printf 'PASS: default installation and idempotent rerun\n'

existing="$test_home/custom/.codex/skills/super-saiyan-skill"
mkdir -p "$existing"
printf 'my rules\n' > "$existing/SKILL.md"
expect_refusal custom codex
[[ ! -L "$existing" && "$(<"$existing/SKILL.md")" == 'my rules' ]]
printf 'PASS: custom installation preserved\n'

target="$test_home/foreign/.codex/skills/super-saiyan-skill"
mkdir -p "$(dirname "$target")" "$test_home/other-repo"
ln -s "$test_home/other-repo" "$target"
expect_refusal foreign codex
[[ "$(readlink "$target")" == "$test_home/other-repo" ]]
rm "$target"
ln -s "$test_home/removed-repo" "$target"
expect_refusal foreign codex
[[ "$(readlink "$target")" == "$test_home/removed-repo" ]]
printf 'PASS: foreign and dangling symlinks preserved\n'

expect_refusal custom all
[[ ! -e "$test_home/custom/.claude" ]]
[[ "$(<"$existing/SKILL.md")" == 'my rules' ]]
printf 'PASS: all refuses before touching other clients on a known conflict\n'

install_skill clean all
for client in .claude .codex .cursor .gemini .config/opencode .workbuddy .openclaw .agents; do
  dest="$test_home/clean/$client/skills/super-saiyan-skill"
  [[ -L "$dest" && -r "$dest/SKILL.md" ]]
done
printf 'PASS: all installs all eight clients in a clean home\n'
