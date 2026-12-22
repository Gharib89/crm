#!/usr/bin/env bash
# ship phase 8: the expected head, then the conflict check (a conflicted PR has
# no merge ref, so its checks sit pending forever), then a wait until one leg
# check on the head has failed or every one has completed. The wait is bounded
# twice: by --timeout, the window, and by SHIP_CALL_CAP seconds (540), the
# longest one call holds the tool. A window longer than the cap is a chain of
# calls: the call that would pass the cap answers `pending` with a cursor, and
# `--cursor` resumes it. The cursor carries the window's deadline, the expected
# head only where --sha fixed it, and the no-checks grace's clock with the head
# it started for: a resumed call, like any pass, that finds another head starts
# that clock over. Each host read is cut off at the time left in the window and
# in the call, so a slow host cannot carry a call past either: a read cut at the
# window's deadline is `timeout`, one cut at the call cap is `pending`, and a
# cursor whose window has closed is `timeout` with no read.
#
#   ci-wait <pr> [--sha <sha>] [--timeout <s>, at least the no-checks grace the
#           profile leaves standing] [--interval <s>] [--rerun-failed]
#           [--cursor <c>, not with --timeout] [--save <issue|slug>]
#           [--scratchpad <dir>]
#
# --save writes each settled answer (any but `pending`) as `ci-wait.json` beside
# the run's Run file, `<record root>/ship-<issue|slug>/run.md`, the root the
# `--scratchpad` names as `run-file` takes it, the file `run-file gate summary`
# reads; a pending answer's cursor carries the save and its root, so the
# resumed call saves without the flags. No Run file there is refused before
# any host read: a save with nowhere to land would leave the gate reading an
# older answer.
#
# The expected head is `--sha`, else the local HEAD of a checkout of the PR's head
# branch, read afresh on every pass so a push made while the wait runs moves it:
# while the host shows another head the wait grades nothing, and a window that
# closes first is `timeout` carrying the host's head_sha.
#
# Only the profile's Legs: grade the PR. A check belongs to a leg when its name
# is the leg's or starts `<leg> (`, a matrix job. Checks no leg names are
# listed, and one that is red is named, but neither holds the wait nor fails it.
# A profile with no Legs: line leaves every check a leg.
#
# stdout: {status: green | no-checks | conflict | checks-failed | timeout | pending,
#          head_sha, checks: [{name, status}], legs: [names] | null,
#          missing_legs: [leg names no check matches],
#          pending_legs: [leg check names not completed],
#          failing: [leg check names], non_leg_failing: [names], unlisted: [names],
#          waited_s, settled_at (UTC, every answer but pending), cursor (pending only), rerun (--rerun-failed on checks-failed)}
#   checks-failed answers at the first failed leg check, so a leg in pending_legs
#   can still fail; with --rerun-failed it answers once no leg check is pending,
#   because GitHub refuses a re-run while the workflow run is in progress.
#   rerun: [{name, rerun: bool, attempt, log_tail}] or "unavailable". Each
#   workflow run holding a failing leg check on its first attempt has its failed
#   jobs re-run, once; a later attempt is the re-run already made on this head, so
#   it is not repeated and the run reads log_tail. rerun false on attempt 1 is a
#   re-run the host refused, as while a job no leg names, or a leg job with no
#   check yet, still holds the workflow run open: it is not spent, and stderr
#   says to call again.
#   no-checks is legal only where the profile's No-checks legal: says so.
# exit: 0 green or no-checks · 1 conflict, a failed check, the window closed, or
#       pending (resume with the cursor) · 2 tooling
set -uo pipefail
source "$(dirname "${BASH_SOURCE[0]}")/_lib.sh" || { printf '{"error":"cannot source _lib.sh"}\n'; exit 2; }
# The no-checks grace: how long the host is given to register a check before an
# empty list is believed. A --timeout under it can only report `timeout` where
# this mechanic answers `no-checks` a minute later, so it is refused rather than
# honoured, and the usage line carries the number the refusal names. The profile
# can drop it to zero, below; the constant is what stands where it does not.
# SHIP_CI_WAIT_GRACE replaces the constant for the test suite, which proves the
# grace's start in seconds rather than minutes; no run sets it.
grace=${SHIP_CI_WAIT_GRACE:-120}
usage="usage: ci-wait <pr> [--sha <sha>, the head to wait for, default the local HEAD when on the PR head branch, else none; a window closing first is timeout] [--timeout <s>, at least the no-checks grace (${grace}s, 0 where the profile has Legs: None. and No-checks legal: yes)] [--interval <s>] [--rerun-failed, wait out the pending leg checks, then re-run each failing one once] [--cursor <c>, the cursor a pending answer carried, to resume that window; not with --timeout] [--save <issue|slug>, write each settled answer as ci-wait.json beside the Run file of that issue or slug] [--scratchpad <dir>, the record root run-file init took, with --save]"
ship_help "$usage" "$@"
ship_args "$usage" pr "$@"
pr=$1; shift
timeout=1800; interval=30; want=""; cursor=""; rerun=0; timeout_set=0; save_id=""; save_root=""
while [ $# -gt 0 ]; do
  case $1 in
    --timeout) ship_flag_value "$usage" "${2:-}"; timeout=$2; timeout_set=1; shift 2 ;;
    --interval) ship_flag_value "$usage" "${2:-}"; interval=$2; shift 2 ;;
    --sha) case ${2:-} in ''|-*) ship_tooling "$usage" ;; esac; want=$2; shift 2 ;;
    --cursor) ship_flag_value "$usage" "${2:-}"; cursor=$2; shift 2 ;;
    --rerun-failed) rerun=1; shift ;;
    --save) ship_flag_value "$usage" "${2:-}"; save_id=$2; shift 2 ;;
    --scratchpad) ship_flag_value "$usage" "${2:-}"; save_root=$2; shift 2 ;;
    *) ship_tooling "unknown flag: $1" ;;
  esac
done
case $timeout in ''|*[!0-9]*) ship_tooling "$usage" ;; esac
# Taken before the window's own start, so a fresh call's wait never exceeds it.
call_end=$(( $(date +%s) + SHIP_CALL_CAP ))
# A repo whose profile declares no legs and legal no-checks has already said an
# empty list is its answer, so there is nothing for the grace to wait out and no
# floor left to hold: the window the floor protects is the grace itself. No
# checkout, or no profile in it, leaves the constant standing.
profile=$(ship_profile_path)
body=""; [ -n "$profile" ] && [ -f "$profile" ] && body=$(cat "$profile")
if [ -n "$body" ] && ship_no_checks_expected "$body"; then grace=0; fi
# The legs the profile names: a JSON array, or null where it names none to read
# (no profile, or no Legs: line), which leaves every check a leg. A missing leg
# stops holding the wait only where the profile calls an empty list legal, so a
# path-filtered leg cannot stall a PR the filter skips.
legs_json=$(ship_legs_json "$body"); legal_yes=0
[ -n "$body" ] && ship_no_checks_legal "$body" && legal_yes=1
if [ -n "$cursor" ]; then
  # The cursor holds the window's own deadline, so a flag that sets another
  # window beside it has no answer to give.
  [ "$timeout_set" -eq 0 ] || ship_tooling "--cursor resumes its own window: not with --timeout"
  cur=$(ship_cursor_read "$cursor") \
    && jq -e '(.deadline | type) == "number" and (.start | type) == "number"' <<<"$cur" >/dev/null \
    || ship_tooling "--cursor does not read: pass the cursor a pending answer carried"
  deadline=$(jq -r .deadline <<<"$cur"); start=$(jq -r .start <<<"$cur")
  head_at=$(jq -r '.head_at // ""' <<<"$cur"); head_seen=$(jq -r '.head_sha // ""' <<<"$cur")
  [ -n "$want" ] || want=$(jq -r '.want // ""' <<<"$cur")
  [ -n "$save_id" ] || save_id=$(jq -r '.save // ""' <<<"$cur")
  [ -n "$save_root" ] || save_root=$(jq -r '.save_root // ""' <<<"$cur")
else
  [ "$timeout" -ge "$grace" ] || ship_tooling \
    "--timeout below the ${grace}s no-checks grace: a shorter window reports timeout where this mechanic answers no-checks"
  start=$(date +%s); deadline=$((start + timeout)); head_at=""; head_seen=""
fi
save_to=""
if [ -n "$save_id" ]; then
  ship_run_record --save "$save_id" "$save_root"
  save_to=$root/ship-$save_id/ci-wait.json
elif [ -n "$save_root" ]; then
  ship_tooling "--scratchpad names the record root of a --save"
fi
ship_load_host

# The poll's reads go through ship_poll_read, which tells a host that refused
# (an HTTP status: exit 2 at once) from one that gave no answer (a dropped
# connection: poll again). The status file is per run, so one call's refusal
# cannot read as the next call's.
SHIP_HTTP_STATUS_FILE=$(mktemp); prf=$(mktemp); ckf=$(mktemp)
save_tmp=""
trap 'rm -f "$SHIP_HTTP_STATUS_FILE" "$prf" "$ckf" ${save_tmp:+"$save_tmp"}' EXIT
sha=""; checks='[]'; waited=0; fails=0; rerun_json=""

# view: the legs' reading of $checks, in $view.
view() {
  view=$(jq -nc --argjson c "$checks" --argjson legs "$legs_json" "$SHIP_LEGS"'
    ($c | map(select(isleg($legs)))) as $lc | ($c | map(select(isleg($legs) | not))) as $nl
    | {checks: $c, legs: $legs,
       missing_legs: ($c | missing($legs)),
       pending_legs: ([$lc[] | select(.status == "pending") | .name] | unique),
       failing: ([$lc[] | select(.status == "failure") | .name] | unique),
       non_leg_failing: ([$nl[] | select(.status == "failure") | .name] | unique),
       unlisted: ([$nl[].name] | unique),
       leg_n: ($lc | length)}')
}
emit() { # <status> [<cursor>]
  local out
  out=$(jq -cn --arg s "$1" --arg sha "$sha" --argjson v "$view" --argjson w "$waited" --argjson st "$start" --arg cur "${2:-}" --arg rr "$rerun_json" '
    {status: $s, head_sha: $sha} + ($v | del(.leg_n)) + {waited_s: $w}
    + (if $s == "pending" then {cursor: $cur} else {settled_at: ($st + $w | todateiso8601)} end)
    + (if $rr != "" then {rerun: ($rr | fromjson)} else {} end)')
  # A temp file of its own beside the target, so two waits on one run never
  # share it, renamed into place last; the EXIT trap removes one a failed
  # write or an interrupt leaves.
  if [ -n "$save_to" ] && [ "$1" != pending ]; then
    save_tmp=$(mktemp "$save_to.XXXXXX") && printf '%s\n' "$out" > "$save_tmp" \
      && mv "$save_tmp" "$save_to" || ship_tooling "--save: cannot write $save_to"
    save_tmp=""
  fi
  printf '%s\n' "$out"
}
# The window's deadline has passed: the answer is `timeout`, and the call ends.
# Also stamps $waited, which the answers carry.
window_closed() {
  local now
  now=$(date +%s); waited=$((now - start))
  if [ "$now" -ge "$deadline" ]; then view; emit timeout; exit 1; fi
}
pend() {
  view
  emit pending "$(ship_cursor_make "$(jq -cn --argjson d "$deadline" --argjson s "$start" --arg h "$head_at" --arg hs "$head_seen" --arg w "$want" \
    --arg sv "$save_id" --arg sr "$save_root" \
    '{deadline: $d, start: $s, head_at: (if $h == "" then null else ($h | tonumber) end), head_sha: $hs, want: $w, save: $sv, save_root: $sr}')")"
  exit 1
}
# The window is open and nothing is final. Sleep, unless the sleep would pass
# this call's cap: then the answer is `pending` with the cursor, which carries
# the deadline and the grace's start so the next call is the same window.
again() {
  local now step
  window_closed
  now=$(date +%s)
  step=$((deadline - now)); [ "$step" -le "$interval" ] || step=$interval
  if [ $((now + step)) -gt "$call_end" ]; then pend; fi
  sleep "$step"
}
cut_off() { window_closed; pend; }
# A host read is bounded by the time left in the window and in this call: set
# before each read, and a read cut off by the bound ends the call the way the
# bound would have, `timeout` at the window's deadline, else `pending`.
bounded_read() { # <out-file> <fn> <args...>
  local now lim rc
  now=$(date +%s)
  lim=$((deadline < call_end ? deadline : call_end)); lim=$((lim - now))
  # A bound spent before the read, by the clock ticking over or a call cap used
  # up, still allows one second: the answer then carries the head it saw. A
  # resumed cursor's closed window never gets here, it is answered before the loop.
  [ "$lim" -gt 0 ] || lim=1
  SHIP_READ_LIMIT=$lim ship_poll_read "$@"; rc=$?
  [ "$rc" -ne 4 ] || cut_off
  return "$rc"
}
# A read with no answer: three in a row, or the window closing on one, is the
# host being down, which is a tooling error and not a status of the PR.
unread() { # <what>
  fails=$((fails + 1))
  if [ "$fails" -ge 3 ] || [ "$(date +%s)" -ge "$deadline" ]; then ship_tooling "cannot read $1"; fi
  again
}
# --rerun-failed: each failing leg check's job is read first, so a host that
# cannot answer for one writes nothing for any. The write re-runs a workflow
# run's failed jobs together, once per run: re-running one job moves the whole
# run to its next attempt, which would leave its other failed jobs reading as
# re-run when they were not.
rerun_failed() {
  local name job jobs='[]' run done_runs='[]'
  while IFS= read -r name; do
    [ -n "$name" ] || continue
    job=$(host_check_job "$pr" "$sha" "$name" 2>/dev/null </dev/null) && jq -e 'type == "object"' <<<"$job" >/dev/null \
      || { rerun_json='"unavailable"'; return; }
    jobs=$(jq -c --arg n "$name" --argjson j "$job" '. + [$j + {name: $n}]' <<<"$jobs")
  done < <(jq -r '.failing[]' <<<"$view")
  while IFS= read -r run; do
    [ -n "$run" ] || continue
    host_check_rerun "$run" >/dev/null 2>&1 </dev/null && done_runs=$(jq -c --argjson r "$run" '. + [$r]' <<<"$done_runs")
  done < <(jq -r '[.[] | select(.attempt == 1 and .run_id != null) | .run_id] | unique[]' <<<"$jobs")
  rerun_json=$(jq -c --argjson d "$done_runs" \
    'map({name, rerun: (.attempt == 1 and (.run_id | IN($d[]))), attempt, log_tail})' <<<"$jobs")
  jq -r '[.[] | select(.attempt == 1 and (.rerun | not)) | .name] | select(. != [])
    | "re-run refused for " + join(", ") + ": the workflow run may still be in progress; call again with --rerun-failed once it ends."' <<<"$rerun_json" >&2
}
# A resumed cursor whose window has closed is `timeout` without a read, naming
# the head its last call saw.
[ -z "$cursor" ] || { sha=$head_seen; window_closed; }
while :; do
  bounded_read "$prf" host_pr_get "$pr"; rc=$?
  [ "$rc" -ne 1 ] || ship_tooling "cannot read PR $pr"
  [ "$rc" -ne 3 ] || { unread "PR $pr"; continue; }
  prj=$(<"$prf"); sha=$(jq -r .head_sha <<<"$prj")
  # An answer that arrives past the deadline is `timeout`, never graded: a read's
  # bound is whole seconds, so it can run a fraction over the window. The checks
  # held are another head's when this head is new.
  [ "$sha" = "$head_seen" ] || checks='[]'
  window_closed
  waited=$(( $(date +%s) - start ))
  if ship_head_stale "$prj" "$want"; then checks='[]'; fails=0; again; continue; fi
  # The grace counts from the expected head's arrival, so a late push cannot
  # spend it on the previous head: a head other than the one the clock was
  # stamped for, a cursor's included, restarts it.
  if [ -z "$head_at" ] || [ "$sha" != "$head_seen" ]; then head_at=$(date +%s); head_seen=$sha; fi
  if [ "$(jq -r .mergeable <<<"$prj")" = conflict ]; then
    checks='[]'; view; emit conflict
    echo "PR $pr conflicts with its base: fetch, merge the base in, resolve, re-run base-fresh and the local gate, push." >&2
    exit 1
  fi
  bounded_read "$ckf" host_pr_checks "$pr" "$sha"; rc=$?
  [ "$rc" -ne 1 ] || ship_tooling "cannot read checks"
  [ "$rc" -ne 3 ] || { unread checks; continue; }
  checks=$(jq -c . "$ckf") && ship_checks_valid "$checks" || ship_tooling "malformed check rows on $sha: $(head -c 400 "$ckf")"
  fails=0
  window_closed
  view
  read -r ln lp nf nm <<<"$(jq -r '[.leg_n, (.pending_legs | length), (.failing | length), (.missing_legs | length)] | @tsv' <<<"$view")"
  now=$(date +%s); waited=$((now - start))
  # A path-filtered repo can legitimately report no checks for a docs-only PR;
  # give the host a grace window to register them before believing that. A
  # profile that expects none set the grace to zero above, and the first empty
  # poll is the answer.
  passed=0; [ $((now - head_at)) -ge "$grace" ] && passed=1
  held=0; [ "$nm" -gt 0 ] && [ "$legal_yes$passed" != 11 ] && held=1
  # One failed leg check settles the answer: the head cannot turn green without
  # a push or a re-run. A re-run waits the pending legs out: GitHub refuses one
  # while any job of the workflow run is in progress.
  if [ "$nf" -gt 0 ] && { [ "$rerun" -eq 0 ] || [ "$lp" -eq 0 ]; }; then
    [ "$rerun" -eq 0 ] || rerun_failed
    emit checks-failed; exit 1
  fi
  if [ "$lp" -eq 0 ] && [ "$held" -eq 0 ]; then
    if [ "$ln" -gt 0 ]; then emit green; exit 0; fi
    if [ "$passed" -eq 1 ]; then emit no-checks; exit 0; fi
  fi
  again
done
