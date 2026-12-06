#!/usr/bin/env bash
# Shared by codex-hook and codex-config, which each write one Codex file into a
# checkout from a template beside this skill. Sourced after _lib.sh, never run.
# The sourcing script sets `file` (the checkout's copy) and `template`.
# shellcheck disable=SC2154 # file and template, set by the sourcing script

# codex_answer <action>: the one line each prints.
codex_answer() { jq -cn --arg f "$file" --arg a "$1" '{file: $f, action: $a}'; }

# codex_create: an absent $file becomes $template, answered `created`, and the
# script exits; a present one returns.
codex_create() {
  [ -e "$file" ] && return 0
  mkdir -p "$(dirname "$file")" && cp "$template" "$file" || ship_fail "cannot write $file"
  codex_answer created
  exit 0
}

# codex_replace <command>...: $file becomes what <command> prints, answered
# `merged`. Written beside the file and renamed over it, so an interrupted run
# leaves the old file whole; cp -p first gives the copy the file's mode. Its
# cleanup fires on EXIT rather than on return, since this is each caller's last
# step and the script ends here.
codex_replace() {
  codex_tmp=$(mktemp "$file.XXXXXX") && trap 'rm -f "$codex_tmp"' EXIT && cp -p "$file" "$codex_tmp" ||
    ship_fail "cannot write $file"
  "$@" > "$codex_tmp" && mv "$codex_tmp" "$file" || ship_fail "cannot write $file"
  codex_answer merged
}
