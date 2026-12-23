#!/usr/bin/env bash
# scripts/check.sh: this repo's check entry point, written by setup-harness.
#
#   scripts/check.sh edit <file>...   lint and format the files, fix mode
#   scripts/check.sh turn [<file>...] typecheck and affected tests; default
#                                     file set: every uncommitted change
#   scripts/check.sh full             the whole repo; each `--skip <check>`
#                                     after it leaves that one out, `skipped`
#   scripts/check.sh deps             only the installs below
#
# Each rung here first installs, frozen and one after another, each DEPS_ROWS
# root whose present test fails, reported as deps:<name>; a root already present
# is not reported. The rung still runs after a failed install.
#
# stdout: one JSON line {"rung","verdict","checks":{<name>:<status>}}, status
#         pass | fail | unavailable | skipped | over-budget
# stderr: each failing check's last 40 lines, and under a check whose tool is
#         missing, where the harness profile names a cloud setup (or, local-only,
#         .claude/hooks/cloud-setup.sh exists), one line
#         `a missing tool installs with: <that path> --local`
# exit:   0 pass · 1 fail · 2 unavailable or tooling · 3 over budget
#
# `full` runs the runner first, then every TURN_ROWS row and every FULL_ROWS row
# at once, a row's own checks one after another, and reports them in the
# declared order. CHECK_DEADLINE=<epoch s> stops the run at that time: every check
# running at it is over-budget (none, when no check was running then), every
# check not yet started skipped, exit 3. A `turn` still sorting the changed files
# at it reports `changed-files:<count>` alone, over-budget. Without it, exit 3
# never occurs.
#
# Bash 3.2 and no jq, because hooks run this on every edit on macOS too. Edit
# the configuration block freely: a setup-harness re-run compares this file by
# what it says and keeps what you added.
set -uo pipefail
# File lists and globs here are data, so no pathname expansion; the commands
# the configuration names get it back in their own subshell.
set -f
# Bash 5.2 expands `&` in a ${x//pat/rep} replacement; a file name is not a
# pattern reference.
shopt -u patsub_replacement 2>/dev/null || :

# >>> setup-harness configuration
# The tools live in this checkout's .venv, else the main checkout's: a sibling
# worktree's own is optional, and PYTHONPATH points the main venv's editable
# install at this tree (the same resolution scripts/local-gate.sh uses).
top=$(git rev-parse --show-toplevel 2>/dev/null)
VENV=$top/.venv
[ -x "$VENV/bin/python" ] || VENV=$(cd "$(git rev-parse --git-common-dir 2>/dev/null)/.." 2>/dev/null && pwd)/.venv
export PYTHONPATH=$top
# The skill evals run `crm` by name; without this they find an installed release
# binary, or nothing in a cloud session.
export PATH=$VENV/bin:$PATH
# Files the edit rung covers, as shell globs on the file name; any other file
# is `skipped`.
EDIT_GLOBS='*.py *.pyi *.sh *.yml *.yaml *.md'
# The runner on a file list ({files}), and on every file for `full`.
# shellcheck disable=SC2016 # $VENV expands when the command runs
EDIT_RUN='"$VENV"/bin/pre-commit run --files {files}'
# shellcheck disable=SC2016 # $VENV expands when the command runs
FULL_RUN='"$VENV"/bin/pre-commit run --all-files'
# The turn table, one row per member:
#   <path prefix>|<member>|<globs>|<typecheck>|<tests>|<affected tests>
# A changed file matching a row's globs belongs to the row with the longest
# prefix it sits under (an empty prefix is the repo root). Commands run in the
# member's directory; <affected tests> takes {files}, the changed files on
# disk, or {paths}, every changed path with deleted ones included, for a
# selector that maps a path to tests by name; both are relative to the member,
# and an empty one runs <tests>. An empty command is no check.
# pyright: Microsoft's npm package at the repo's one pin (ADR 0038).
# testmon: --testmon-forceselect, since addopts carries -m.
# shellcheck disable=SC2016 # $VENV expands when the command runs
TURN_ROWS='|crm|*.py *.pyi pyproject.toml setup.py|npx --yes --package=pyright@1.1.414 pyright --pythonpath "$VENV"/bin/python|"$VENV"/bin/python -m pytest -q|"$VENV"/bin/python -m pytest -q --testmon --testmon-forceselect'
# Extra checks on `full` only, one per line: <name>|<command>, from the root.
# The two CI checks the runner and the turn table miss: docs.yml's strict build,
# and the semgrep house rules at ci.yml's pin, through uvx (on PATH, else the
# venv's, where the cloud setup installs uv) to keep it out of the venv as CI
# does. A missing binary exits 127, which reads as `unavailable`.
# shellcheck disable=SC2016 # $VENV expands when the command runs
FULL_ROWS='docs|"$VENV"/bin/mkdocs build --strict
semgrep|"$(command -v uvx || echo "$VENV"/bin/uvx)" semgrep==1.169.0 scan --config ci/semgrep-rules.yml --error --metrics off'
# FULL_ROWS names the cloud cannot run (the profile's Local-only: parts),
# space-separated: `skipped` unrun when CLAUDE_CODE_REMOTE=true.
LOCAL_ONLY=''
# The profile's Excluded: prefixes, one per line: the edit rung skips a file
# under one, which belongs to no TURN_ROWS row and is no new root.
EXCLUDED='crm/tests/fixtures/
crm/tests/e2e/fixtures/
evals/skill/fixtures/'
# A workspace root's own files (`package.json`, `pnpm-workspace.yaml`), repo-
# relative and space-separated: a change to one belongs to no member and is no
# new root, and re-checks every TURN_ROWS member.
WORKSPACE_FILES=''
# The roots whose dependencies install into the checkout, one per line:
#   <name>|<present test>|<frozen install>
# Both commands run from the repo root, so each names its root's path, and the
# present test carries no `|`; the install runs only when that test fails, or
# when an earlier install of the root never passed.
DEPS_ROWS=''
# <<< setup-harness configuration
: "${DEPS_ROWS=}" "${EDIT_GLOBS=}" "${EDIT_RUN=}" "${FULL_RUN=}" "${TURN_ROWS=}" "${FULL_ROWS=}" "${LOCAL_ONLY=}" "${EXCLUDED=}" "${WORKSPACE_FILES=}"

rung=${1:-}
case $rung in
  edit | turn | full | deps) shift ;;
  *) printf 'usage: check.sh edit <file>... | turn [<file>...] | full [--skip <check>]... | deps\n' >&2; exit 2 ;;
esac
root=$(git rev-parse --show-toplevel 2>/dev/null) || { echo "check.sh: not in a git repo" >&2; exit 2; }
cd "$root" || exit 2
# Every later `cd` is root-relative, which an exported CDPATH would redirect.
unset CDPATH
nl='
'
deadline=${CHECK_DEADLINE:-}
# The run's scratch directory: `edit` and `turn` reuse one log, check by check,
# and under `full` each slot (see spawn) has its own; <log>.x is the watchdog's
# expiry mark.
tmp=$(mktemp -d) || exit 2
trap 'rm -rf "$tmp"' EXIT
log=$tmp/log
names='' statuses='' expired='' skips=''
record() { names="$names$1$nl" statuses="$statuses$2$nl"; }

# <name> <dir> <command> [<tries>]: run one check, recording its status; a
# failing check's tail goes to stderr. Two tries for a runner in fix mode: the
# first run's fixes fail it, and only what they leave fails the second. Past
# the deadline a check is skipped unrun; one still running at it is killed,
# with its whole process group, and is over-budget.
check() {
  local name=$1 dir=$2 cmd=$3 tries=${4:-1} rc pid dog now started=''
  case "$nl$skips" in *"$nl$name$nl"*) record "$name" skipped; return ;; esac
  if [ -n "$expired" ]; then record "$name" skipped; return; fi
  while :; do
    if [ -n "$deadline" ]; then
      now=$(date +%s)
      # A retry the deadline cut off follows a try that ran, so it is
      # over-budget, not skipped.
      if [ "$now" -ge "$deadline" ]; then
        expired=1
        [ -n "$started" ] && break
        record "$name" skipped; return
      fi
      started=1
      rm -f "$log.x"
      set -m
      # No stdin: a command reading it would drain the row list the caller
      # loops over, dropping every check after it.
      (cd -- "$dir" && set +f && eval "$cmd") < /dev/null > "$log" 2>&1 &
      pid=$!
      # The mark goes down before the kill, so the verdict never rests on
      # which of the two processes exits first.
      (sleep $((deadline - now)); : > "$log.x"; kill -TERM -- "-$pid" 2>/dev/null) > /dev/null 2>&1 &
      dog=$!
      set +m
      # Bash 3.2 reports each killed job on stderr; the redirects keep that
      # out of the failure tail.
      wait "$pid" 2>/dev/null; rc=$?
      kill -TERM -- "-$dog" 2>/dev/null; wait "$dog" 2>/dev/null
      if [ -e "$log.x" ]; then expired=1; break; fi
    else
      (cd -- "$dir" && set +f && eval "$cmd") < /dev/null > "$log" 2>&1
      rc=$?
    fi
    tries=$((tries - 1))
    { [ "$rc" -ne 0 ] && [ "$rc" -ne 127 ] && [ "$tries" -gt 0 ]; } || break
  done
  if [ -n "$expired" ]; then record "$name" over-budget; return; fi
  case $rc in
    0) record "$name" pass ;;
    127) record "$name" unavailable; { printf -- '--- %s: unavailable ---\n' "$name"; tail -n 40 "$log"; install_hint; } >&2 ;;
    # A runner hook whose tool is missing fails rather than exiting 127; the
    # match is a hint, kept to the runner so a test's own message cannot fire it.
    *) record "$name" fail
       { printf -- '--- %s ---\n' "$name"; tail -n 40 "$log"
         [ "$name" != runner ] || ! grep -qiE 'not found|no such file or directory' "$log" || install_hint; } >&2 ;;
  esac
}

# The line naming what installs a missing tool: the cloud setup's `--local` run,
# from the harness profile's `Setup:` under `## Cloud`. A local-only repo
# (`Setup: None.`) has no cloud setup, but setup-harness writes it the script for
# `--local` alone; one set up before that lacks the script, and gets no line.
install_hint() {
  local setup
  setup=$(awk '{ sub(/\r$/, "") } /^## / { c = ($0 == "## Cloud"); next } c && sub(/^Setup: /, "") { print; exit }' docs/agents/harness.md 2>/dev/null)
  if [ "$setup" = None. ] && [ -e .claude/hooks/cloud-setup.sh ]; then setup=.claude/hooks/cloud-setup.sh; fi
  case $setup in '' | None.) ;; *) printf 'a missing tool installs with: %s --local\n' "$setup" ;; esac
}

# The files, shell-quoted and space-joined, for a {files} placeholder; a name
# starting with `-` gains `./`, so no tool reads it as an option.
quoted() { local f p q=''; for f; do case $f in -*) f=./$f ;; esac; printf -v p '%q' "$f"; q+=" $p"; done; printf '%s' "${q# }"; }

matches() { # <file> <globs>: 0 when one of the globs matches the file name
  local g
  for g in $2; do
    # shellcheck disable=SC2254 # the globs are patterns by design
    case ${1##*/} in $g) return 0 ;; esac
  done
  return 1
}

# <file>: 0 when the file sits under an EXCLUDED prefix, or under .claude/skills/:
# installed skills, which detection and the runner config skip with no line. The
# project-native skills are written here, so they stay checked, as the runner
# config's `exclude:` has it.
excluded() {
  local p
  case $1 in
    .claude/skills/merge-gate/* | .claude/skills/live-e2e/* | .claude/skills/audit-crm-skill/* | .claude/skills/delete-comment/*) ;;
    .claude/skills/*) return 0 ;;
  esac
  while IFS= read -r p; do
    [ -n "$p" ] || continue
    case $1 in "$p"*) return 0 ;; esac
  done <<EOF
$EXCLUDED
EOF
  return 1
}

# <file>: the file relative to the root, through its directory's real path, so
# no `..` or link leads outside; status 1 when it resolves outside the root or
# its directory is gone.
inside() {
  local d=${1%/*}
  case $1 in */*) d=${d:-/} ;; *) d=. ;; esac
  d=$(cd -- "$d" 2>/dev/null && pwd -P) || return 1
  case $d in "$root") d='' ;; "$root"/*) d=${d#"$root"/}/ ;; *) return 1 ;; esac
  printf '%s' "$d${1##*/}"
}

# Each DEPS_ROWS root whose present test fails, installed. An install the
# deadline or a hook's timeout kills leaves a partial tree its present test
# passes, so a mark in this checkout's own git directory, removed only once
# the install passes, makes the next call install again.
install_deps() {
  local name present cmd marks
  [ -n "$DEPS_ROWS" ] || return 0
  marks=$(git rev-parse --absolute-git-dir)/check-deps
  while IFS='|' read -r name present cmd; do
    [ -n "$name" ] || continue
    [ ! -e "$marks/$name" ] && (set +f && eval "$present") < /dev/null > /dev/null 2>&1 && continue
    mkdir -p "$(dirname "$marks/$name")" && : > "$marks/$name"
    check "deps:$name" . "$cmd"
    case $statuses in *"pass$nl") rm -f "$marks/$name" ;; esac
  done <<EOF
$DEPS_ROWS
EOF
}

rung_edit() {
  local f files=''
  for f; do
    f=$(inside "$f") || continue
    [ -f "$f" ] && matches "$f" "$EDIT_GLOBS" && ! excluded "$f" && files+="$f$nl"
  done
  if [ -z "$files" ] || [ -z "$EDIT_RUN" ]; then record runner skipped; return; fi
  local IFS=$nl
  # shellcheck disable=SC2086 # the list splits on newlines only
  set -- $files
  unset IFS
  check runner . "${EDIT_RUN//\{files\}/$(quoted "$@")}" 2
}

# <file>: the TURN_ROWS row owning the file, else nothing. Prints `new-root`
# for a file some row's globs match under no row's prefix, nothing for one
# under an EXCLUDED prefix, and `workspace` for a WORKSPACE_FILES file.
owner() {
  local row prefix member globs best='' blen=-1 kind=''
  excluded "$1" && return
  case " $WORKSPACE_FILES " in *" $1 "*) printf workspace; return ;; esac
  while IFS= read -r row; do
    [ -n "$row" ] || continue
    prefix=${row%%|*} member=${row#*|}; globs=${member#*|}; globs=${globs%%|*}
    matches "$1" "$globs" || continue
    kind=1
    case $1 in "$prefix"*) ;; *) continue ;; esac
    [ "${#prefix}" -gt "$blen" ] && best=$row blen=${#prefix}
  done <<EOF
$TURN_ROWS
EOF
  if [ -n "$best" ]; then printf '%s' "$best"; elif [ -n "$kind" ]; then printf new-root; fi
}

# <row> [<files, relative to the root>]: the row's typecheck and tests.
# `full` passes no files and gets the member's whole suite.
run_row() {
  local row=$1 prefix member typecheck tests affected dir f q rel=''
  shift
  IFS='|' read -r prefix member _ typecheck tests affected <<EOF
$row
EOF
  dir=${prefix:-.}
  [ -n "$typecheck" ] && check "typecheck:$member" "$dir" "$typecheck"
  if [ "$#" -gt 0 ] && [ -n "$affected" ]; then
    for f; do rel+="${f#"$prefix"}$nl"; done
    local IFS=$nl
    # shellcheck disable=SC2086 # the list splits on newlines only
    set -- $rel
    unset IFS
    q=$(quoted "$@"); affected=${affected//\{files\}/$q}
    check "tests:$member" "$dir" "${affected//\{paths\}/$q}"
  elif [ -n "$tests" ]; then
    check "tests:$member" "$dir" "$tests"
  fi
}

# <row>: append the row to `rows` (rung_turn's) unless it is already there.
add_row() {
  case $nl$rows in *"$nl$1$nl"*) ;; *) rows="$rows$1$nl" ;; esac
}

rung_turn() {
  local f o rows='' pairs='' row files pair tab='	' new='' rec p ws=''
  local -a list; list=()
  if [ "$#" -eq 0 ]; then
    # Every uncommitted change, untracked files included. NUL-separated, so
    # no path comes back quoted; a rename's second record is its old path,
    # which counts as deleted, and a copy's is a file that has not changed.
    # A list grown per file appends in place, here and below: `x="$x$f"` copies
    # the whole string each time, which took 20 s at 5,000 paths.
    while IFS= read -r -d '' rec; do
      case $rec in
        R*) IFS= read -r -d '' p; list+=("$p") ;;
        C*) IFS= read -r -d '' _ ;;
      esac
      list+=("${rec#???}")
    done < <(git status --porcelain -z --untracked-files=all)
    # Bash 3.2 calls an empty array unbound under `set -u`.
    set -- ${list[@]+"${list[@]}"}
  fi
  for f; do
    # Each file costs a few forks, so a large change set (an untracked package
    # store) can pass the deadline here, before any check starts.
    if [ -n "$deadline" ] && [ "$(date +%s)" -ge "$deadline" ]; then
      expired=1; record "changed-files:$#" over-budget; return
    fi
    # A file deleted with its directory has no real path: bounded by its name,
    # where a `..` is the only way out.
    if p=$(inside "$f"); then f=$p
    else
      case /$f/ in */../*) continue ;; esac
      case $f in "$root"/*) f=${f#"$root"/} ;; /*) continue ;; esac
    fi
    o=$(owner "$f")
    case $o in
      '') ;;
      new-root) new="$new ${f%/*}" ;;
      # Every member's suite: no file is handed to its affected tests.
      workspace) ws=1
        while IFS= read -r row; do
          [ -n "$row" ] && add_row "$row"
        done <<EOF
$TURN_ROWS
EOF
        ;;
      # A deleted file still selects its member, whose typecheck may now
      # break, but is an argument to affected tests only in a row naming
      # {paths}, whose selector maps a path to tests by name.
      *) add_row "$o"
         case ${o#*|*|*|*|*|} in *'{paths}'*) ;; *) [ -e "$f" ] || continue ;; esac
         pairs+="$o$tab$f$nl" ;;
    esac
  done
  [ -n "$ws" ] && pairs=''
  if [ -n "$new" ]; then
    record new-root unavailable
    printf -- '--- new-root: unavailable ---\nnew root %s: re-run setup-harness\n' "${new# }" >&2
  fi
  if [ -z "$rows" ] && [ -z "$new" ]; then record turn skipped; return; fi
  while IFS= read -r row; do
    [ -n "$row" ] || continue
    files=''
    while IFS= read -r pair; do
      [ "${pair%%"$tab"*}" = "$row" ] && files+="${pair#*"$tab"}$nl"
    done <<EOF
$pairs
EOF
    local IFS=$nl
    # shellcheck disable=SC2086 # the list splits on newlines only
    set -- $files
    unset IFS
    run_row "$row" "$@"
  done <<EOF
$rows
EOF
}

# <label> <command> [<args>...]: run the command in a slot of its own, in the
# background: a subshell with its own log, writing its records and its failure
# tails to its own files, so rows running beside each other never share a log
# or interleave a tail. Call it only while nothing is recorded: each slot
# inherits names, statuses and expired, and collect appends every slot's copy.
# The slot's `done` file goes down last, so a slot that ended without its
# records is told apart from one that recorded nothing.
slots=0
spawn() {
  slots=$((slots + 1))
  local s=$tmp/$slots
  printf '%s' "$1" > "$s.label"
  shift
  (
    log=$s.log
    "$@"
    printf '%s' "$names" > "$s.names" &&
      printf '%s' "$statuses" > "$s.statuses" &&
      { [ -z "$expired" ] || : > "$s.expired"; } &&
      : > "$s.done"
  ) < /dev/null 2> "$s.err" &
}

# Wait for every slot, then take each one's records and tails in slot order,
# which is the declared order whatever order the slots finished in. A slot with
# no `done` file is its label, unavailable: its records are not to be trusted.
collect() {
  local i=0 s x
  # Bash reports a killed slot on stderr; the slot's own tail says it instead.
  wait 2>/dev/null
  while [ "$i" -lt "$slots" ]; do
    i=$((i + 1)) s=$tmp/$i
    cat "$s.err" >&2
    if [ ! -e "$s.done" ]; then
      IFS= read -r -d '' x < "$s.label"
      record "$x" unavailable
      printf -- '--- %s: unavailable ---\nits slot ended without recording a result\n' "$x" >&2
      continue
    fi
    IFS= read -r -d '' x < "$s.names"; names=$names$x
    IFS= read -r -d '' x < "$s.statuses"; statuses=$statuses$x
    [ ! -e "$s.expired" ] || expired=1
  done
}

# [--skip <check>]... A name no check carries is refused: a renamed check would
# otherwise run here while its caller counts it as left to CI.
rung_full() {
  local row name
  while [ "$#" -gt 0 ]; do
    case $1:${2:-} in --skip:?*) ;; *) echo 'check.sh: full takes --skip <check>, once per check' >&2; exit 2 ;; esac
    skips="$skips$2$nl"; shift 2
  done
  [ -n "$DEPS_ROWS" ] && { spawn deps install_deps; wait; }
  # The runner first and alone: a hook in fix mode rewrites files the rows read.
  [ -n "$FULL_RUN" ] && { spawn runner check runner . "$FULL_RUN"; wait; }
  while IFS= read -r row; do
    [ -n "$row" ] || continue
    name=${row#*|}
    spawn "${name%%|*}" run_row "$row"
  done <<EOF
$TURN_ROWS
EOF
  while IFS= read -r row; do
    [ -n "$row" ] || continue
    name=${row%%|*}
    if [ "${CLAUDE_CODE_REMOTE:-}" = true ]; then
      case " $LOCAL_ONLY " in *" $name "*) spawn "$name" record "$name" skipped; continue ;; esac
    fi
    spawn "$name" check "$name" . "${row#*|}"
  done <<EOF
$FULL_ROWS
EOF
  collect
  while IFS= read -r name; do
    case "$nl$names" in *"$nl$name$nl"*) ;; *) echo "check.sh: --skip $name: full has no such check" >&2; exit 2 ;; esac
  done < <(printf '%s' "$skips")
  [ -n "$names" ] || record full skipped
}

# A direct dispatch, not a call through a name built from $rung: ShellCheck
# reads a function called only indirectly as never invoked (SC2317, SC2329),
# and a repo that lints this file at ShellCheck's default severity fails on it.
case $rung in
  edit) install_deps; rung_edit "$@" ;;
  turn) install_deps; rung_turn "$@" ;;
  full) rung_full "$@" ;;
  deps) install_deps; [ -n "$names" ] || record deps skipped ;;
esac

# One JSON line. A real failure outranks every other outcome, so it still
# reaches the caller when the deadline also hit; a passed deadline is exit 3
# even when no check was running at it.
json='' seen='' i=0
while IFS= read -r n; do
  [ -n "$n" ] || continue
  i=$((i + 1))
  s=$(printf '%s' "$statuses" | sed -n "${i}p")
  n=${n//\\/\\\\}; n=${n//\"/\\\"}
  json="$json,\"$n\":\"$s\"" seen="$seen $s"
done <<EOF
$names
EOF
case $seen in
  *fail*) verdict=fail code=1 ;;
  *) if [ -n "$expired" ]; then verdict=over-budget code=3
     else
       case $seen in
         *unavailable*) verdict=unavailable code=2 ;;
         *pass*) verdict=pass code=0 ;;
         *) verdict=skipped code=0 ;;
       esac
     fi ;;
esac
printf '{"rung":"%s","verdict":"%s","checks":{%s}}\n' "$rung" "$verdict" "${json#,}"
exit $code
