#!/usr/bin/env bash
# .claude/hooks/check-hook.sh: Claude Code hooks over the check entry point,
# written by setup-harness.
#
#   check-hook.sh edit   PostToolUse, matcher Edit|Write: check.sh edit <file>
#   check-hook.sh turn   Stop: check.sh turn, skipped when the working tree has
#                        not changed since the last check
#
# The edit rung checks in the edited file's repo, and notes it for the session;
# the turn rung checks the cwd's repo, then each repo noted, under one budget. A
# worktree changed only through Bash is not noted. A repo with no $CHECK, or an
# edited file outside the session's repo and its worktrees, is skipped in
# silence.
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
tmp='' errf=''
trap 'rm -f "$tmp" "$errf"' EXIT

say() { # <message>: a systemMessage for the human; never blocks
  local m=${1//\\/\\\\}
  printf '{"systemMessage":"%s"}\n' "${m//\"/\\\"}"
}

# The file, under <common git dir>, noting the worktrees this session edited.
session=$(printf '%s' "$input" | sed -nE 's/.*"session_id"[[:space:]]*:[[:space:]]*"([A-Za-z0-9_-]+)".*/\1/p')
notes() { printf '%s/setup-harness-edited/%s' "$1" "$session"; }

# <epoch s> <command>...: run it in its own process group, stopped at that time.
until_time() {
  local left=$(( $1 - $(date +%s) )) pid dog rc
  shift
  set -m
  "$@" &
  pid=$!
  (sleep $((left > 0 ? left : 0)); kill -- "-$pid") > /dev/null 2>&1 &
  dog=$!
  set +m
  wait "$pid" 2>/dev/null; rc=$?
  kill -- "-$dog" 2>/dev/null; wait "$dog" 2>/dev/null
  return "$rc"
}

where='' deadline=$(( $(date +%s) + budget ))
if [ "$rung" = edit ]; then
  # The one string field Claude Code sends that ends in `file_path`; JSON
  # escapes in a path are rare enough that only \" and \\ are undone.
  file=$(printf '%s' "$input" | sed -nE 's/.*"file_path"[[:space:]]*:[[:space:]]*"(([^"\\]|\\.)*)".*/\1/p' | sed 's/\\"/"/g; s/\\\\/\\/g')
  [ -n "$file" ] || exit 0
  # The repo that owns the edited file, wherever the shell's cwd has moved.
  root=$(git -C "$(dirname "$file")" rev-parse --show-toplevel 2>/dev/null) || exit 0
  # Only the session's own repo or one of its worktrees (the same git common
  # dir): another checkout's check.sh would run its own installs.
  common=$(git -C "$root" rev-parse --path-format=absolute --git-common-dir)
  [ "$common" = \
    "$(git -C "${CLAUDE_PROJECT_DIR:-.}" rev-parse --path-format=absolute --git-common-dir 2>/dev/null)" ] || exit 0
  note=$(notes "$common")
  if [ -n "$session" ] && ! grep -qxF -- "$root" "$note" 2>/dev/null; then
    { mkdir -p "${note%/*}" && printf '%s\n' "$root" >> "$note"
      find "${note%/*}" -type f -mtime +30 -delete; } 2>/dev/null
  fi
  set -- "$file"
elif [ "$#" -eq 1 ]; then
  # One run of this hook per worktree, `turn <deadline> <cwd's root>`, whose
  # stdout is plain text: Claude Code reads one JSON object from a hook.
  cwd=$(git rev-parse --show-toplevel 2>/dev/null)
  common=$(git -C "${CLAUDE_PROJECT_DIR:-.}" rev-parse --path-format=absolute --git-common-dir 2>/dev/null)
  errf=$(mktemp) || exit 0
  said=''
  while IFS= read -r root; do
    [ -d "$root" ] || continue
    out=$(cd "$root" && bash "$0" turn "$deadline" "$cwd" 2>"$errf" < /dev/null); code=$?
    said=$said${out:+${said:+; }$out}
    if [ "$code" -eq 2 ]; then echo "$said"; cat "$errf" >&2; exit 2; fi
  done < <({ printf '%s\n' "$cwd"; [ -z "$session" ] || cat "$(notes "$common")" 2>/dev/null; } | awk 'NF && !seen[$0]++')
  [ -z "$said" ] || say "$said"
  exit 0
else
  root=$(git rev-parse --show-toplevel 2>/dev/null) || exit 0
  deadline=$2
  [ "$root" = "$3" ] || where=" in $root"
  say() { printf '%s\n' "$1"; }
  set --
fi
# A repo with no check entry point has no harness, so nothing to check; one
# that exists but cannot run is a broken harness, reported below.
[ -e "$root/$CHECK" ] || exit 0
cd "$root" || exit 0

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
  # Stopped at the deadline too: hashing a large untracked folder can outlast
  # the hook's timeout. check.sh then answers over budget, and the next stop
  # resumes from the blobs already written.
  fp=$(export GIT_INDEX_FILE=$tmp; until_time "$deadline" git add -A > /dev/null 2>&1 && git write-tree 2>/dev/null)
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
        say "harness: turn rung still ${last%% *}$where, unchanged since the last check"
        exit 0 ;;
    esac
  fi
fi

errf=$(mktemp) || exit 0
left=$(( deadline - $(date +%s) ))
# check.sh stops itself at the deadline; 5 s past it, this stops check.sh, so
# whatever holds it up, the answer still comes before Claude Code's timeout.
out=$(export CHECK_DEADLINE=$deadline; until_time $((deadline + 5)) "./$CHECK" "$rung" "$@" 2>"$errf")
code=$?
[ "$code" -ne 143 ] || code=3
# An over-budget rung could finish on a quieter machine, but it never blocks and
# the next rung still catches the defect, so a retry is not worth the whole
# budget again. One that started with under half of it, the rest spent on another
# worktree or the fingerprint, is not recorded. The record carries HEAD: a commit empties the change set the rung
# checks and leaves the fingerprint as it was. An unavailable rung is not
# recorded: installing the tool fixes it without changing the tree.
if [ "$rung" = turn ] && [ -n "$fp" ]; then
  case $code in
    0) printf '%s pass\n' "$fp" > "$state" ;;
    1) printf '%s failing\n' "$fp" > "$state" ;;
    3) [ $((left * 2)) -lt "$budget" ] || printf '%s over-budget %s\n' "$fp" "$head" > "$state" ;;
  esac
fi
case $code in
  0) exit 0 ;;
  1) n=$(named fail "$out"); echo "harness: $rung rung failed$where${n:+: $n}"
     head -c 9000 "$errf" >&2; exit 2 ;;
  3) n=$(named over-budget "$out")
     if [ -z "$out" ]; then say "harness: $rung rung over its $budget s budget$where: $CHECK stopped with no answer"
     elif [ -n "$n" ]; then say "harness: $rung rung over its $budget s budget$where: $n"
     else say "harness: $rung rung over its $budget s budget$where before $(named skipped "$out") started"; fi ;;
  *) n=$(named unavailable "$out"); say "harness: $rung rung unavailable$where: ${n:-check.sh exited $code}" ;;
esac
exit 0
