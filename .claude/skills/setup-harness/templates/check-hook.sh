#!/usr/bin/env bash
# .claude/hooks/check-hook.sh: Claude Code hooks over the check entry point,
# written by setup-harness.
#
#   check-hook.sh edit   PostToolUse, matcher Edit|Write: check.sh edit <file>
#   check-hook.sh turn   Stop: check.sh turn, skipped when the working tree has
#                        not changed since the last check
#
# The edit rung checks in the edited file's repo, the turn rung in the cwd's;
# a repo with no $CHECK, or an edited file outside the session's repo and its
# worktrees, is skipped in silence.
#
# Claude Code sees only exit 2, so a failing check (check.sh exit 1) becomes
# exit 2 with its output on stderr, capped under the 10k-character limit past
# which Claude Code swaps it for a file path, and one line on stdout, with the
# failing checks' names when check.sh reports them. A Stop hook that exits 2
# with empty stdout and a stderr naming a missing file is non-blocking
# (measured, #1189), and a failing test's tail often names a missing file. A
# check that is unavailable (exit 2) or over budget (exit 3) never blocks: it
# is a systemMessage to the human, and the next rung still catches defects.
#
# Bash 3.2 and no jq. The budgets below are written from the harness profile's
# `## Budgets`; each hook entry's `timeout` in .claude/settings.json is the
# budget plus max(10 s, budget / 4), so this wrapper reports before Claude
# Code discards a timed-out hook's output.
set -uo pipefail

# >>> setup-harness configuration
CHECK=scripts/check.sh
EDIT_BUDGET=5
TURN_BUDGET=60
# <<< setup-harness configuration

rung=${1:-}
case $rung in
  edit) budget=$EDIT_BUDGET ;;
  turn) budget=$TURN_BUDGET ;;
  *) echo "usage: check-hook.sh edit | turn" >&2; exit 2 ;;
esac
input=$(cat)
if [ "$rung" = edit ]; then
  # The one string field Claude Code sends that ends in `file_path`; JSON
  # escapes in a path are rare enough that only \" and \\ are undone.
  file=$(printf '%s' "$input" | sed -nE 's/.*"file_path"[[:space:]]*:[[:space:]]*"(([^"\\]|\\.)*)".*/\1/p' | sed 's/\\"/"/g; s/\\\\/\\/g')
  [ -n "$file" ] || exit 0
  # The repo that owns the edited file, wherever the shell's cwd has moved.
  root=$(git -C "$(dirname "$file")" rev-parse --show-toplevel 2>/dev/null) || exit 0
  # Only the session's own repo or one of its worktrees (the same git common
  # dir): another checkout's check.sh would run its own installs.
  [ "$(git -C "$root" rev-parse --path-format=absolute --git-common-dir)" = \
    "$(git -C "${CLAUDE_PROJECT_DIR:-.}" rev-parse --path-format=absolute --git-common-dir 2>/dev/null)" ] || exit 0
  set -- "$file"
else
  # The cwd's repo, so a session in a worktree checks the worktree.
  root=$(git rev-parse --show-toplevel 2>/dev/null) || exit 0
  set --
fi
# A repo with no check entry point has no harness, so nothing to check; one
# that exists but cannot run is a broken harness, reported below.
[ -e "$root/$CHECK" ] || exit 0
cd "$root" || exit 0
tmp='' errf=''
trap 'rm -f "$tmp" "$errf"' EXIT

say() { # <message>: a systemMessage for the human; never blocks
  local m=${1//\\/\\\\}
  printf '{"systemMessage":"%s"}\n' "${m//\"/\\\"}"
}

# The names of the checks carrying <status> in a check.sh JSON line.
named() { printf '%s' "$2" | sed 's/.*"checks":{//' | grep -o "\"[^\"]*\":\"$1\"" | sed 's/":".*//; s/^"//' | paste -sd, - | sed 's/,/, /g'; }

if [ "$rung" = turn ]; then
  # A throwaway index seeded from the real one, so the fingerprint costs
  # milliseconds and the real index is never touched. `git add` still writes
  # each changed file's blob to the object store, where gc reclaims it.
  # `cp -p` keeps the index's mtime: git re-reads a file no older than its
  # index, so a newer copy hides a same-size edit made in the second of its add.
  state=$(git rev-parse --git-path setup-harness-turn)
  tmp=$(mktemp) || exit 0
  cp -p "$(git rev-parse --git-path index)" "$tmp" 2>/dev/null || rm -f "$tmp"
  fp=$(GIT_INDEX_FILE=$tmp git add -A 2>/dev/null && GIT_INDEX_FILE=$tmp git write-tree 2>/dev/null)
  head=$(git rev-parse -q --verify HEAD)
  last=$(cat "$state" 2>/dev/null)
  # Unchanged since the last check, continuation or not: re-running would
  # only repeat its answer, and blocking again would loop Claude on a failure
  # it has not touched.
  if [ -n "$fp" ]; then
    case $last in
      "$fp pass") exit 0 ;;
      "$fp failing" | "$fp over-budget $head")
        last=${last#* }
        say "harness: turn rung still ${last%% *}, unchanged since the last check"
        exit 0 ;;
    esac
  fi
fi

errf=$(mktemp) || exit 0
out=$(CHECK_DEADLINE=$(( $(date +%s) + budget )) "./$CHECK" "$rung" "$@" 2>"$errf")
code=$?
# An over-budget rung could finish on a quieter machine, but it never blocks and
# the next rung still catches the defect, so a retry is not worth the whole
# budget again. Its record carries HEAD: a commit empties the change set the rung
# checks and leaves the fingerprint as it was. An unavailable rung is not
# recorded: installing the tool fixes it without changing the tree.
if [ "$rung" = turn ] && [ -n "$fp" ]; then
  case $code in
    0) printf '%s pass\n' "$fp" > "$state" ;;
    1) printf '%s failing\n' "$fp" > "$state" ;;
    3) printf '%s over-budget %s\n' "$fp" "$head" > "$state" ;;
  esac
fi
case $code in
  0) exit 0 ;;
  1) n=$(named fail "$out"); echo "harness: $rung rung failed${n:+: $n}"
     head -c 9000 "$errf" >&2; exit 2 ;;
  3) n=$(named over-budget "$out")
     if [ -n "$n" ]; then say "harness: $rung rung over its $budget s budget: $n"
     else say "harness: $rung rung over its $budget s budget before $(named skipped "$out") started"; fi ;;
  *) n=$(named unavailable "$out"); say "harness: $rung rung unavailable: ${n:-check.sh exited $code}" ;;
esac
exit 0
