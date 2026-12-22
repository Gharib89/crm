#!/usr/bin/env bash
# audit-ledger: the lock on a shared machine resource: its take, its release
# and the release clean makes. Sourced by ../audit-ledger.sh, never run.
# shellcheck disable=SC2034,SC2154 # variables the sourcing script sets and reads

locks=$(ship_state_dir)/locks
# holder <resource>: the lock's holder.json, or `null` while it is unreadable
# (being written, just released, or never written by a taker that died).
holder() { jq -ce 'select(type == "object")' "$locks/$1/holder.json" 2>/dev/null || echo null; }
mine() { jq -e --arg r "$id" --arg w "$wt" '.run == $r and .worktree == $w' <<<"$1" >/dev/null 2>&1; }
# The session is the first process above this script that is no shell: the
# agent runtime whose tool call ran it, alive for as long as the audit is.
# BSD ps names a command by its path and a login shell with a leading `-`.
session() {
  local p=$$ c q
  while [ "$p" -gt 1 ]; do
    c=$(ps -o comm= -p "$p" 2>/dev/null) || break
    c=${c##*/}; c=${c#-}
    case $c in bash|sh|zsh|dash|ksh|mksh|fish|timeout) ;; *) break ;; esac
    q=$(ps -o ppid= -p "$p" 2>/dev/null | tr -d ' ') && [ -n "$q" ] || break
    p=$q
  done
  printf '%s' "$p"
}
# started <pid>: the process's start time, in one locale and zone for every
# reader, since lstart prints local time and two sessions may differ in TZ.
started() { LC_ALL=C TZ=UTC ps -o lstart= -p "$1" 2>/dev/null; }
# aged <path>: the path exists and is more than a minute old.
aged() { [ -n "$(find "$1" -maxdepth 0 -mmin +1 2>/dev/null)" ]; }
# stale <holder> <lock dir>: the lock's session is gone (a dead pid, or the pid
# now another process), or it has had no holder file for a minute, its taker
# dead between the mkdir and the write.
stale() {
  local pid start
  if [ "$1" = null ]; then aged "$2"; return; fi
  pid=$(jq -r '.session_pid // empty' <<<"$1"); [ -n "$pid" ] || return 0
  start=$(started "$pid") || return 0
  [ "$start" != "$(jq -r .session_start <<<"$1")" ]
}

lock_take() {
  mkdir -p "$locks" || ship_tooling "cannot create $locks"
  dir=$locks/$arg; t0=$SECONDS; broke=null
  # stale() reads a failed start-time read as a dead holder: prove the read
  # works here first, so a broken ps never breaks a live lock.
  [ -n "$(started "$$")" ] || ship_tooling "ps cannot read a process start time"
  while :; do
    made=
    if { mkdir "$dir" 2>/dev/null && made=1; } || mine "$(holder "$arg")"; then
      # An empty start would make every waiter judge a live session stale.
      s=$(session); st=$(started "$s") && [ -n "$st" ] \
        || { [ -z "$made" ] || rmdir "$dir"; ship_tooling "cannot read the start time of session $s"; }
      jq -cn --arg r "$arg" --arg run "$id" --arg w "$wt" --arg p "$s" --arg st "$st" \
        '{resource: $r, run: $run, worktree: $w, session_pid: $p, session_start: $st, taken_at: (now | todate)}' > "$dir/holder.json.$$" \
        && mv "$dir/holder.json.$$" "$dir/holder.json" || ship_tooling "cannot write $dir/holder.json"
      break
    fi
    h=$(holder "$arg")
    # A stale lock: one breaker at a time, re-judging the holder under its own
    # mkdir, so a lock a waiter just took (holder file not yet written
    # included) is never the one broken. A breaker at work leaves this one to
    # the bound; one that died there leaves a `.break` cleared once a minute
    # old. It is moved aside first and judged again, a rename keeping its
    # mtime, so a live breaker's fresh `.break` is put back, never removed.
    if aged "$dir.break" && mv "$dir.break" "$dir.break.$$" 2>/dev/null; then
      aged "$dir.break.$$" && rmdir "$dir.break.$$" \
        || { [ -e "$dir.break" ] || mv "$dir.break.$$" "$dir.break"; rmdir "$dir.break.$$" 2>/dev/null; }
    fi
    if stale "$h" "$dir" && mkdir "$dir.break" 2>/dev/null; then
      h2=$(holder "$arg")
      if [ "$h2" = "$h" ] && stale "$h2" "$dir"; then rm -rf "$dir"; broke=$h; fi
      rmdir "$dir.break"
      continue
    fi
    waited=$((SECONDS - t0))
    if [ "$waited" -ge "$wait" ]; then
      msg="lock $arg is held by $(jq -r 'if . == null then "a session whose holder file is unreadable" else "audit \(.run) in \(.worktree) (session pid \(.session_pid), since \(.taken_at))" end' <<<"$h"): waited ${waited}s; ask the owner"
      jq -cn --arg e "$msg" --argjson h "$h" '{error: $e, holder: $h}'; printf '%s\n' "$msg" >&2; exit 1
    fi
    sleep $(( wait - waited < 2 ? wait - waited : 2 ))
  done
  ledger=$(jq -c --arg r "$arg" --arg d "$dir" '.entries |= map(select(.id != "lock:\($r)"))
    + [{id: "lock:\($r)", kind: "lock", name: $r, detail: $d, pid: null, undo: null, source: "lock", kept: false, removed: false}]' <<<"$ledger"); save
  jq -cn --arg r "$arg" --argjson w "$((SECONDS - t0))" --argjson b "$broke" '{resource: $r, taken: true, waited: $w, broke: $b}'
}

lock_release() {
  mine "$(holder "$arg")" || ship_fail "this audit holds no lock on $arg"
  rm -rf "${locks:?}/$arg" || ship_tooling "cannot remove $locks/$arg"
  mark_removed "lock:$arg"
  jq -cn --arg r "$arg" '{resource: $r, released: true}'
}

# lock_clean: releases each lock entry still this audit's; one no longer its
# own (released, or broken as stale) is done.
lock_clean() {
  while IFS=$'\x1f' read -r i name _; do
    [ -n "$i" ] || continue
    mine "$(holder "$name")" && ! rm -rf "${locks:?}/$name" 2>"$log" && { undone "$i" "could not release lock $name: $(log_tail)"; continue; }
    mark_removed "$i"
  done < <(todo lock)
}
