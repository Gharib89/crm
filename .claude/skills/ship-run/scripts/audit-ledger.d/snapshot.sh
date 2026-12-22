#!/usr/bin/env bash
# audit-ledger: the machine's listings and the snapshot built from them.
# Sourced by ../audit-ledger.sh, never run.
# shellcheck disable=SC2034,SC2154 # variables the sourcing script sets and reads

# The pids never to record: this script, every shell above it and every
# subshell below it, all with the worktree as their cwd. `ours <pid>` is true
# for one of those: its own chain reaches this script, or this script's reaches it.
self=" $$ "
p=$$
while p=$(ps -o ppid= -p "$p" 2>/dev/null | tr -d ' ') && [ -n "$p" ] && [ "$p" -gt 1 ]; do self="$self$p "; done
ours() {
  local q=$1
  case $self in *" $q "*) return 0 ;; esac
  while q=$(ps -o ppid= -p "$q" 2>/dev/null | tr -d ' ') && [ -n "$q" ] && [ "$q" -gt 1 ]; do
    [ "$q" != $$ ] || return 0
  done
  return 1
}

# lsof -F p/c/n records as `<pid>\t<command>\t<name>` lines. lsof exits 1 when
# it matches nothing, so an empty answer with exit 1 is an empty listing.
lsof_rows() {
  local out rc
  out=$(lsof -nP "$@" -F pcn 2>/dev/null); rc=$?
  [ "$rc" -eq 0 ] || { [ "$rc" -eq 1 ] && [ -z "$out" ]; } || return 1
  awk '/^p/ { p = substr($0, 2) } /^c/ { c = substr($0, 2) } /^n/ { print p "\t" c "\t" substr($0, 2) }' <<<"$out"
}
# <listing> as a JSON array of {name, detail, pid}, or `null` when it failed.
listing() {
  local out
  case $1 in
    containers) out=$(docker ps -a --no-trunc --format '{{.ID}}\t{{.Names}}' 2>/dev/null) || { echo null; return; }
      jq -Rsc '[split("\n")[] | select(. != "") | split("\t") | {name: .[0], detail: (.[1] // "")}]' <<<"$out" ;;
    volumes|networks) out=$(docker "${1%s}" ls --format '{{.Name}}' 2>/dev/null) || { echo null; return; }
      jq -Rsc '[split("\n")[] | select(. != "") | {name: ., detail: ""}]' <<<"$out" ;;
    ports) out=$(lsof_rows -iTCP -sTCP:LISTEN) || { echo null; return; }
      jq -Rsc '[split("\n")[] | select(. != "") | split("\t")
        | {name: (.[2] | sub(".*:"; "")), detail: "pid \(.[0]) (\(.[1]))", pid: .[0]}] | unique_by(.name)' <<<"$out" ;;
    processes) out=$(lsof_rows -d cwd) || { echo null; return; }
      while IFS=$'\t' read -r pid _ dir; do
        [ -n "$pid" ] || continue
        case $dir/ in "$wt"/*) ;; *) continue ;; esac
        ! ours "$pid" || continue
        args=$(ps -o args= -p "$pid" 2>/dev/null) || continue
        jq -cn --arg p "$pid" --arg a "$args" '{name: $p, detail: $a}'
      done <<<"$out" | jq -sc . ;;
    emulators) out=$(adb devices 2>/dev/null) || { echo null; return; }
      jq -Rsc '[split("\n")[] | select(startswith("emulator-")) | split("\t")[0] | {name: ., detail: ""}]' <<<"$out" ;;
    # Piped, not captured: a command substitution drops the NUL separators.
    files) { git -C "$wt" ls-files --others --directory -z 2>/dev/null || echo FAILED; } \
        | jq -Rsc 'if endswith("FAILED\n") then null else [split("\u0000")[] | select(. != "") | {name: ., detail: ""}] end' ;;
  esac
}
listings="containers volumes networks ports processes emulators files"
snapshot() {
  local k s='{}'
  for k in $listings; do s=$(jq -c --arg k "$k" --argjson v "$(listing "$k")" '.[$k] = $v' <<<"$s"); done
  printf '%s' "$s"
}
