#!/usr/bin/env bash
# The audit ledger: what an audit run started or created on the machine, and
# the cleanup that removes it. Run from the audit's worktree, which is the
# worktree the snapshot reads and the teardown commands run in.
#
#   audit-ledger before|after|recipe|list|teardown <verification>|keep <entry>|lock <resource> [--wait <seconds>]|unlock <resource>|clean [--closes <issue>] --issue <slug> [--scratchpad <dir>]
#
# before   snapshots the machine before the audit's first start: containers,
#          volumes and networks (`docker`), TCP listeners and the processes
#          whose working directory is inside the worktree (`lsof`), running
#          emulators (`adb devices`), and the worktree's untracked files
#          (`git ls-files --others --directory`, so an untracked directory is
#          one entry, and an ignored file such as an env file is one too). A second `before` is refused: it would reset the baseline.
# after    snapshots again, after each live check, and adds each item the
#          baseline lacked as an entry. A listing that failed at the baseline,
#          or fails now (no `docker`, a daemon that is down), adds nothing and is
#          named in `unavailable`, since everything would read as new. The
#          ledger script and the shells it runs under are never entries.
# teardown adds the items of a Verification's `Teardown:` line in the
#          worktree's profile, `<what> = <executable>[, <what>...]`: an item's
#          executable is a path from the worktree root, taking no arguments,
#          that undoes what the check created; a bare `<what>` has nothing that
#          undoes it. A Verification without the line adds nothing.
# recipe   runs the profile's audit isolation recipe, the `Audit isolation:
#          <executable>` line under `## Worktree` (a path from the worktree root,
#          taking no arguments), once, after `before`: it starts a database and
#          ports of the audit's own, points the worktree at them, and prints
#          what it created, one item per line or comma in the `Teardown:`
#          grammar, each added as an entry.
#          What it started that a snapshot sees (a container, a listener) the
#          next `after` adds too. No line, or `None.`: nothing runs, and the
#          audit takes a lock on each shared resource it uses instead. A
#          second run is refused: it would create a second database.
# lock     takes this machine's lock on a shared resource (a local database
#          stack, an emulator), named by a plain word, before the audit uses
#          it, and adds it as an entry. The lock is the directory
#          <ship state>/locks/<resource> (lib/repo.sh's ship_state_dir), made
#          by mkdir, so one take wins; its holder.json names the audit's run,
#          worktree and session, the first process above this script that is
#          no shell, with that process's start time. This audit holding it
#          already takes it again. Held by another audit whose session is
#          alive, it waits, up to --wait seconds (default 300), then refuses
#          naming the holder, for the run to ask the owner. Held by a session
#          that is gone (a dead pid, or the pid now another process), the lock
#          is stale: it is broken and taken, and the answer names whom it broke.
#          A breaker's `<resource>.break` left by a dead breaker is cleared
#          once a minute old, as is a lock left with no holder file.
# unlock   releases a lock this audit holds, once it is done with the resource;
#          a lock it does not hold is refused.
# keep     marks an entry kept, at the owner's choice (a secret saved to an env
#          file, a database the owner wants to keep): cleanup leaves it.
# list     prints the ledger.
# clean    removes every entry neither kept nor removed already: teardown
#          commands first (they may need the database still up), then
#          processes (only one still running the command line it was recorded
#          with), emulators, containers, networks, volumes and files, then
#          the isolation recipe's items' executables (once nothing uses the
#          database they drop); a listener is removed when it is no longer
#          listening once those are gone, and a lock still held is released
#          last. A container, network, volume or emulator its listing no longer
#          shows counts removed, when an undo already took it. With `--closes <issue>`, the issue the PR closed: every
#          assignee is unassigned (the contributor run's claim) and the triage
#          role labels (ready-for-agent, ready-for-human, needs-triage,
#          needs-info) come off, read back after. The worktree and its branch
#          are `cleanup`'s, which runs after this.
#
# The ledger is `ledger.json` beside the Run file of `--issue`, under the root
# `--scratchpad` names as `run-file` takes it; no Run file there is a usage
# error. Each change is saved as it lands, so a clean cut short repeats no
# removal that already landed.
#
# stdout: before: {unavailable: [listing]}
#         after: {added: [entry id], unavailable: [listing]}
#         teardown: {added: [entry id]}
#         recipe: {recipe: <executable> | null, added: [entry id]}
#         lock: {resource, taken: true, waited: <seconds>, broke: null | <holder>}
#           refused past --wait: {error, holder: null | {resource, run, worktree, session_pid, session_start, taken_at}}
#         unlock: {resource, released: true}
#         keep: {id, kept: true}
#         list: {entries: [{id, kind, name, detail, undo, source, kept, removed}]}
#         clean: {removed: [entry id, by this clean or an earlier one], kept: [entry id],
#                 cannot_undo: [{id, why}],
#                 issue: null | {number, unassigned: [login], labels_removed: [label], released,
#                                error: null | "<each failed read or write, with the host's answer>"}}
#   an entry id is `<kind>:<name>`: container:<id>, volume:<name>,
#   network:<name>, port:<port>, process:<pid>, emulator:<serial>,
#   file:<path from the worktree root>, teardown:<verification>:<what>,
#   isolation:<what>, lock:<resource>
#   cannot_undo holds a bare teardown item (why: "no undo command") and each
#   removal that did not land, with its evidence
# exit: 0 done (clean: every removal landed and the issue read back released) · 1 refused, or a clean removal or issue step that did not land · 2 usage or tooling
set -uo pipefail
source "$(dirname "${BASH_SOURCE[0]}")/_lib.sh" || { printf '{"error":"cannot source _lib.sh"}\n'; exit 2; }
usage='usage: audit-ledger before|after|recipe|list|teardown <verification>|keep <entry>|lock <resource> [--wait <seconds>]|unlock <resource>|clean [--closes <issue>] --issue <slug> [--scratchpad <dir>]'
ship_help "$usage" "$@"
ship_args "$usage" arg "$@"
verb=$1; shift
arg=
case $verb in
  teardown|keep|lock|unlock) ship_args "$usage" arg "$@"; arg=$1; shift ;;
  before|after|recipe|list|clean) ;;
  *) ship_tooling "$usage" ;;
esac
id=; scratch=; closes=; wait=300
while [ $# -gt 0 ]; do
  case $1 in
    --issue) ship_flag_value "$usage" "${2:-}"; id=$2; shift 2 ;;
    --scratchpad) ship_flag_value "$usage" "${2:-}"; scratch=$2; shift 2 ;;
    --closes) [ "$verb" = clean ] || ship_tooling "$usage"
      ship_flag_value "$usage" "${2:-}"; [[ $2 =~ ^[0-9]+$ ]] || ship_tooling "$usage"; closes=$2; shift 2 ;;
    --wait) [ "$verb" = lock ] || ship_tooling "$usage"
      ship_flag_value "$usage" "${2:-}"; [[ $2 =~ ^[0-9]+$ ]] || ship_tooling "$usage"; wait=$2; shift 2 ;;
    *) ship_tooling "$usage" ;;
  esac
done
case $verb in lock|unlock)
  [[ $arg =~ ^[A-Za-z0-9][A-Za-z0-9._-]*$ ]] || ship_tooling "a resource is a plain word (letters, digits, dot, dash, underscore), not $arg" ;;
esac
[ -n "$id" ] || ship_tooling "$usage"
ship_run_record --issue "$id" "$scratch"
file=$root/ship-$id/ledger.json
tmp=; log=
trap 'rm -f ${tmp:+"$tmp"} ${log:+"$log"}' EXIT
wt=$(git rev-parse --show-toplevel 2>/dev/null) && wt=$(cd "$wt" && pwd -P) || ship_tooling "not inside a git checkout"

[ -f "$file" ] && { ledger=$(cat "$file") || ship_tooling "cannot read $file"; } || ledger='{"before": null, "entries": []}'
jq -e 'type == "object" and has("before") and (.entries | type == "array")' <<<"$ledger" >/dev/null 2>&1 \
  || ship_tooling "$file is not an audit ledger: want an object with before and entries"
# A jq step that failed leaves `ledger` empty or broken: never write that over
# the file.
save() {
  jq -e 'type == "object"' <<<"$ledger" >/dev/null 2>&1 || ship_tooling "a ledger update failed: $file left as it was"
  tmp=$(mktemp "$file.XXXXXX") && printf '%s\n' "$ledger" > "$tmp" && mv "$tmp" "$file" || ship_tooling "cannot write $file"
}

# shellcheck source=audit-ledger.d/snapshot.sh
source "$(dirname "${BASH_SOURCE[0]}")/audit-ledger.d/snapshot.sh" || ship_tooling "cannot source audit-ledger.d/snapshot.sh"
# The singular kind an entry id opens with.
kind_of() { case $1 in processes) echo process ;; *) echo "${1%s}" ;; esac; }
# items <text> <kind> <id prefix> <source>: the entries of a `<what> =
# <executable>[, <what>...]` list, an item per comma or line; a bare `<what>`
# has no undo.
items() {
  jq -Rsc --arg k "$2" --arg p "$3" --arg s "$4" '[splits("[,\n]") | gsub("^\\s+|\\s+$"; "") | select(. != "")
    | (if test(" = ") then (split(" = ") | {what: (.[0] | gsub("\\s+$"; "")), undo: (.[1:] | join(" = ") | gsub("^\\s+"; ""))}) else {what: ., undo: null} end)
    | {id: "\($p):\(.what)", kind: $k, name: .what, detail: "", pid: null, undo, source: $s, kept: false, removed: false}]' <<<"$1"
}
mark_removed() { ledger=$(jq -c --arg i "$1" '.entries |= map(if .id == $i then .removed = true else . end)' <<<"$ledger"); save; }
# add_new <entries>: adds each entry the ledger lacks and saves; `added` holds
# their ids.
add_new() {
  local new
  new=$(jq -c --argjson i "$1" '. as $l | [$i[] | .id as $x | select(any($l.entries[]; .id == $x) | not)]' <<<"$ledger")
  ledger=$(jq -c --argjson n "$new" '.entries += $n' <<<"$ledger"); save
  added=$(jq -cn --argjson n "$new" '[$n[].id]')
}
# bad_exe <path>: why <path> is no executable from the worktree root taking no
# arguments, or nothing (exit 1) when it is one.
bad_exe() {
  case /$1/ in //*|*/../*) echo "$1 is not a path inside the worktree"; return 0 ;; esac
  [ -x "$wt/$1" ] || { echo "$1 is not an executable in the worktree (an item names one, with no arguments)"; return 0; }
  return 1
}
# shellcheck source=audit-ledger.d/recipe.sh
source "$(dirname "${BASH_SOURCE[0]}")/audit-ledger.d/recipe.sh" || ship_tooling "cannot source audit-ledger.d/recipe.sh"
# shellcheck source=audit-ledger.d/lock.sh
source "$(dirname "${BASH_SOURCE[0]}")/audit-ledger.d/lock.sh" || ship_tooling "cannot source audit-ledger.d/lock.sh"

case $verb in
before)
  [ "$(jq '.before != null' <<<"$ledger")" = false ] || ship_fail "the ledger already has its before snapshot: a second would reset the baseline"
  snap=$(snapshot)
  ledger=$(jq -c --argjson s "$snap" '.before = $s' <<<"$ledger"); save
  jq -c '{unavailable: [to_entries[] | select(.value == null) | .key]}' <<<"$snap" ;;
after)
  [ "$(jq '.before != null' <<<"$ledger")" = true ] || ship_fail "no before snapshot: run \`audit-ledger before\` before the audit's first start"
  snap=$(snapshot); added='[]'
  for k in $listings; do
    kd=$(kind_of "$k")
    new=$(jq -c --arg k "$k" --arg kd "$kd" --argjson now "$snap" '. as $l
      | if $l.before[$k] == null or $now[$k] == null then []
        else [$now[$k][] | .name as $n | select(any($l.before[$k][]; .name == $n) | not)
              | {id: "\($kd):\(.name)", kind: $kd, name, detail, pid: (.pid // null)}
              | .id as $i | select(any($l.entries[]; .id == $i) | not)] end' <<<"$ledger")
    ledger=$(jq -c --argjson n "$new" '.entries += [$n[] | . + {undo: null, source: "after", kept: false, removed: false}]' <<<"$ledger")
    added=$(jq -c --argjson n "$new" '. + [$n[].id]' <<<"$added")
  done
  save
  jq -cn --argjson a "$added" --argjson s "$snap" --argjson b "$(jq -c .before <<<"$ledger")" \
    '{added: $a, unavailable: [($s, $b) | to_entries[] | select(.value == null) | .key] | unique}' ;;
teardown)
  profile=$wt/$SHIP_PROFILE_REL
  [ -f "$profile" ] || ship_fail "no profile at $profile"
  verifs=$(ship_verifications "$profile") || ship_tooling "cannot read $profile"
  jq -e --arg v "$arg" 'any(.[]; .name == $v)' <<<"$verifs" >/dev/null || ship_fail "no Verification named $arg in $SHIP_PROFILE_REL"
  block=$(jq -r --arg v "$arg" 'first(.[] | select(.name == $v)) | .teardown // ""' <<<"$verifs")
  add_new "$(items "$block" teardown "teardown:$arg" "teardown $arg")"
  jq -cn --argjson a "$added" '{added: $a}' ;;
recipe) recipe_run ;;
lock) lock_take ;;
unlock) lock_release ;;
keep)
  jq -e --arg i "$arg" 'any(.entries[]; .id == $i)' <<<"$ledger" >/dev/null || ship_fail "no ledger entry $arg"
  ledger=$(jq -c --arg i "$arg" '.entries |= map(if .id == $i then .kept = true else . end)' <<<"$ledger"); save
  jq -cn --arg i "$arg" '{id: $i, kept: true}' ;;
list)
  jq -c '{entries: [.entries[] | del(.pid)]}' <<<"$ledger" ;;
clean)
  # The host loads before anything is removed, so a tooling failure touches nothing.
  [ -z "$closes" ] || ship_load_host
  failed=false; cannot='[]'
  log_tail() { tail -n 5 "$log" | tr '\n' ' '; }
  # ps, not kill -0: kill -0 also fails (EPERM) on a live process this user cannot signal.
  alive() { ps -p "$1" >/dev/null 2>&1; }
  undone() { cannot=$(jq -c --arg i "$1" --arg w "$2" '. + [{id: $i, why: $w}]' <<<"$cannot"); [ "${3:-}" = bare ] || failed=true; }
  todo() { jq -r --arg k "$1" '.entries[] | select(.kind == $k and (.kept | not) and (.removed | not)) | [.id, .name, (.undo // ""), .detail] | join("\u001f")' <<<"$ledger"; }
  log=$(mktemp) || ship_tooling "cannot create a temp file"
  undo_items() { # <kind>: runs each item's executable
    while IFS=$'\x1f' read -r i name undo _; do
      [ -n "$i" ] || continue
      if [ -z "$undo" ]; then undone "$i" "no undo command" bare; continue; fi
      if why=$(bad_exe "$undo"); then undone "$i" "undo command $why"; continue; fi
      if ( cd "$wt" && "./$undo" ) >"$log" 2>&1; then mark_removed "$i"
      else undone "$i" "$undo failed: $(log_tail)"; fi
    done < <(todo "$1")
  }
  undo_items teardown
  while IFS=$'\x1f' read -r i name _ detail; do
    [ -n "$i" ] || continue
    if ! alive "$name"; then mark_removed "$i"; continue; fi
    [ "$(ps -o args= -p "$name" 2>/dev/null)" = "$detail" ] \
      || { undone "$i" "pid $name now runs another command; left running"; continue; }
    # A process that exited between the check and the kill is gone, not unsignalable.
    if ! kill "$name" 2>"$log"; then
      if alive "$name"; then undone "$i" "cannot signal pid $name: $(log_tail)"; else mark_removed "$i"; fi
      continue
    fi
    for _ in 1 2 3 4 5 6 7 8 9 10; do alive "$name" || break; sleep 0.5; done
    if alive "$name"; then undone "$i" "pid $name did not stop on SIGTERM"; else mark_removed "$i"; fi
  done < <(todo process)
  # A failed removal of what its listing reads without: an undo took it already.
  rm_one() { # <listing> <id> <name> <command...>
    local l=$1 i=$2 n=$3 now; shift 3
    if "$@" >"$log" 2>&1; then mark_removed "$i"
    elif now=$(listing "$l") && [ "$now" != null ] && ! jq -e --arg n "$n" 'any(.[]; .name == $n)' <<<"$now" >/dev/null; then mark_removed "$i"
    else undone "$i" "$(kind_of "$l") removal failed: $(log_tail)"; fi
  }
  while IFS=$'\x1f' read -r i name _; do [ -z "$i" ] || rm_one emulators "$i" "$name" adb -s "$name" emu kill; done < <(todo emulator)
  while IFS=$'\x1f' read -r i name _; do [ -z "$i" ] || rm_one containers "$i" "$name" docker rm -f "$name"; done < <(todo container)
  while IFS=$'\x1f' read -r i name _; do [ -z "$i" ] || rm_one networks "$i" "$name" docker network rm "$name"; done < <(todo network)
  while IFS=$'\x1f' read -r i name _; do [ -z "$i" ] || rm_one volumes "$i" "$name" docker volume rm "$name"; done < <(todo volume)
  while IFS=$'\x1f' read -r i name _; do
    [ -n "$i" ] || continue
    rm -rf -- "${wt:?}/$name" 2>"$log"
    if [ -e "$wt/$name" ] || [ -L "$wt/$name" ]; then undone "$i" "could not remove $name: $(log_tail)"; else mark_removed "$i"; fi
  done < <(todo file)
  undo_items isolation
  if [ -n "$(todo port)" ]; then
    if now=$(listing ports) && [ "$now" != null ]; then
      while IFS=$'\x1f' read -r i name _; do
        [ -n "$i" ] || continue
        held=$(jq -r --arg n "$name" '.[] | select(.name == $n) | .detail' <<<"$now")
        if [ -n "$held" ]; then undone "$i" "still listening, held by $held"; else mark_removed "$i"; fi
      done < <(todo port)
    else
      while IFS=$'\x1f' read -r i _; do [ -z "$i" ] || undone "$i" "cannot read the listeners"; done < <(todo port)
    fi
  fi
  lock_clean
  save
  issue=null
  if [ -n "$closes" ]; then
    err=null; unread=false
    # Each failed read or write joins `error` with the host's answer.
    note_err() { err=$(jq -cn --argjson p "$err" --arg e "$1" 'if $p == null then $e else "\($p); \($e)" end'); }
    # A failed read writes nothing: the report still prints, naming the read.
    got=$(host_issue_get "$closes" 2>"$log") || { note_err "cannot read issue $closes: $got $(log_tail)"; unread=true; got='{"assignees": [], "labels": []}'; }
    roles=(); for r in ready-for-agent ready-for-human needs-triage needs-info; do roles+=("$(ship_triage_label "$r")"); done
    rolesj=$(printf '%s\n' "${roles[@]}" | jq -Rsc 'split("\n") | map(select(. != ""))')
    unassigned='[]'; stripped='[]'
    while IFS= read -r a; do
      [ -n "$a" ] || continue
      if out=$(host_issue_unassign "$closes" "$a" 2>&1); then unassigned=$(jq -c --arg a "$a" '. + [$a]' <<<"$unassigned")
      else note_err "cannot unassign $a: $out"; fi
    done < <(jq -r '.assignees[]' <<<"$got")
    while IFS= read -r l; do
      [ -n "$l" ] || continue
      if out=$(host_issue_remove_label "$closes" "$l" 2>&1); then stripped=$(jq -c --arg l "$l" '. + [$l]' <<<"$stripped")
      else note_err "cannot remove label $l: $out"; fi
    done < <(jq -r --argjson r "$rolesj" '.labels[] | select(IN($r[]))' <<<"$got")
    released=false
    if [ "$unread" = false ]; then
      if ! back=$(host_issue_get "$closes" 2>"$log"); then note_err "cannot read issue $closes back: $back $(log_tail)"
      elif jq -e --argjson r "$rolesj" '(.assignees | length) == 0 and ([.labels[] | select(IN($r[]))] | length) == 0' <<<"$back" >/dev/null; then released=true
      fi
    fi
    [ "$err" = null ] || jq -r . <<<"$err" >&2
    [ "$released" = true ] || failed=true
    issue=$(jq -cn --argjson n "$closes" --argjson u "$unassigned" --argjson s "$stripped" --argjson r "$released" --argjson e "$err" \
      '{number: $n, unassigned: $u, labels_removed: $s, released: $r, error: $e}')
  fi
  # removed and kept are read from the ledger, so a rerun after a clean cut
  # short still reports what the first attempt removed.
  jq -c --argjson c "$cannot" --argjson i "$issue" \
    '{removed: [.entries[] | select(.removed) | .id], kept: [.entries[] | select(.kept) | .id], cannot_undo: $c, issue: $i}' <<<"$ledger"
  [ "$failed" = false ] ;;
esac
