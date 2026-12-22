#!/usr/bin/env bash
# One on-request round: request the reviewer, then read the request back off
# the host's own record (an empty requested-reviewers list proves nothing, and
# the login requested and the login recorded can differ).
#
#   request-review <pr> --reviewer <name>
#
# `<name>` is the `### <name>` block under the profile's `## Reviewers`, read
# before any host is reached. The block's `Login:` is the login requested, and
# its `Request:` line picks one of two transports, with the brand left out of
# it. `Request: None.`: the host's own request-a-reviewer call. `Request:
# comment <phrase>`: the phrase is posted as a PR comment, which is how a
# reviewer a comment triggers (a workflow, or a native integration such as
# Codex) is asked for a round. The host
# has no reviewer to add for that one, so there is nothing to read back off a
# requested-reviewers list; `host_pr_comment` posts and verifies, and the
# verified comment is the read-back.
#
# `requested_at` is the ISO-8601 time of the review_requested event the
# read-back found, or, under the comment transport, the host's own creation time
# for that comment. After a comment, and on Azure DevOps, phase 7 passes it to
# `poll-pr --since` so the round counts on whatever head it lands on. The host's
# clock wherever the host keeps one, because a local clock running ahead would
# put `since` in the future and strand the round it asked for; a host that
# records no time for the comment falls back to a wall clock read before the
# post, which is at or before the comment it stands for.
#
# A block's optional `Quota-check: <command>` is run once before any post, from
# the checkout's top, with the PR number as its last argument (stdout's last
# non-empty line is kept as `check.line`, stderr is dropped). Its exit decides
# whether the round is asked for: 0 requests as above, 1 declines (nothing is
# posted and the reviewer is `not reviewed: quota`), and any other exit (127 a
# command that is not there, 2 a missing reading, 143 killed past its limit of
# SHIP_QUOTA_CHECK_SECONDS, 180 by default) fails open and requests anyway,
# because a check that cannot read must not cost a review.
# This script knows no reviewer's quota: the command is the profile's own.
#
# stdout: {pr, name, login, requested, readback[], requested_at}, plus `check`
#         {exit, line} when the block has a Quota-check (`failed_open` true on
#         a fail-open exit); a declined round prints requested false, readback
#         [], requested_at null and `not_reviewed` "quota"; one the host's comments
#         show the reviewer refusing this account prints the same with `not_reviewed`
#         "unserved" and `unserved_reply`, the block's text it matched
# exit: 0 requested and read back · 1 not read back (never-queued after one retry) · 2 usage ·
#       3 the round was declined, nothing posted: the Quota-check (not reviewed: quota) or
#       the host's recent comments, which show the reviewer refusing this account
#       (not reviewed: unserved, from the block's `Unserved-reply:`)
set -uo pipefail
source "$(dirname "${BASH_SOURCE[0]}")/_lib.sh" || { printf '{"error":"cannot source _lib.sh"}\n'; exit 2; }
usage='usage: request-review <pr> --reviewer <name>'
ship_help "$usage" "$@"
ship_args "$usage" pr "$@"
pr=$1; shift
name=
while [ $# -gt 0 ]; do
  case $1 in
    --reviewer) case ${2:-} in ''|-*) ship_tooling "$usage" ;; esac; name=$2; shift 2 ;;
    *) ship_tooling "unknown flag: $1" ;;
  esac
done
[ -n "$name" ] || ship_tooling "$usage"
row=$(ship_reviewer_by_name "$name") || ship_tooling "$row"
# No --since here: the refusal the derivation carries is poll-pr's, and this
# mechanic reads the login and the transport alone.
d=$(ship_reviewer_derive "$row" "")
login=$(jq -r '.login // empty' <<<"$d")
[ -n "$login" ] || ship_tooling "$name has no Login: to request"
phrase=$(jq -r '.phrase // empty' <<<"$d")

# The quota check, before any host is reached: a declined round costs no call.
check=null
cmd=$(jq -r '.quota_check // empty' <<<"$row")
if [ -n "$cmd" ]; then
  top=$(git rev-parse --show-toplevel) || ship_tooling "Quota-check runs from the checkout's top: not inside a git checkout"
  # A hung check must not hang phase 7, and GNU `timeout` is not on every host
  # (Bash 3.2 targets), so a background sleeper kills it past the limit: exit 143.
  # mktemp-checked: its EXIT trap is reset below, after the rm -f that removes it
  out=$(mktemp) || ship_tooling "cannot write the check's output"
  (cd "$top" && exec bash -c "$cmd \"\$1\"" _ "$pr") >"$out" 2>/dev/null </dev/null &
  cpid=$!
  # The watchdog traps TERM to end its own sleep, so `kill "$wpid"` stops both
  # once the check has returned: a bare `(sleep; kill) &` dies without its sleep.
  ( trap 'kill "$s" 2>/dev/null; exit 0' TERM
    sleep "${SHIP_QUOTA_CHECK_SECONDS:-180}" & s=$!; wait "$s"
    kill "$cpid" 2>/dev/null ) >/dev/null 2>&1 &
  wpid=$!
  # Trapped only after both forks: a fork keeps an EXIT trap until it resets its
  # traps, and a TERM in that window ran it, deleting $out before the read (#1409).
  trap 'rm -f "$out"' EXIT
  wait "$cpid"; crc=$?
  kill "$wpid" 2>/dev/null; wait "$wpid" 2>/dev/null
  line=$(awk 'NF { l = $0 } END { print l }' "$out"); rm -f "$out"; trap - EXIT
  check=$(jq -cn --argjson c "$crc" --arg l "$line" \
    '{exit: $c, line: (if $l == "" then null else $l end)} + (if $c == 0 or $c == 1 then {} else {failed_open: true} end)')
  if [ "$crc" -eq 1 ]; then
    jq -cn --argjson pr "$pr" --arg n "$name" --arg l "$login" --argjson check "$check" \
      '{pr: $pr, name: $n, login: $l, requested: false, readback: [], requested_at: null, not_reviewed: "quota", check: $check}'
    exit 3
  fi
fi
addcheck='. + (if $check == null then {} else {check: $check} end)'
ship_load_host

# The unserved check, after the quota check and before any post: a reviewer that
# refused this account's last request, under 24h ago, in the host's recent
# comments would refuse this one too, so nothing is posted (one read, no request).
# No evidence, or a stale refusal, requests.
# A block with no `Unserved-reply:` makes no host call here.
unserved=
# read-checked: $row is ship_reviewer_by_name's parsed block, and a failed jq here reads as no Unserved-reply, which only skips the check
if jq -e '.unserved_reply != null' >/dev/null <<<"$row"; then
  unserved=$(ship_reviewer_unserved "$(host_repo_recent_comments 2>/dev/null)" "$row" "$(host_identity 2>/dev/null)")
fi
if [ -n "$unserved" ]; then
  jq -cn --argjson pr "$pr" --arg n "$name" --arg l "$login" --argjson check "$check" --arg u "$unserved" \
    '{pr: $pr, name: $n, login: $l, requested: false, readback: [], requested_at: null, not_reviewed: "unserved", unserved_reply: $u}
     | . + (if $check == null then {} else {check: $check} end)'
  exit 3
fi

# The comment transport. One post, already verified by the adapter, so there is
# no second attempt to make: a phrase that posted twice would draw two rounds.
if [ -n "$phrase" ]; then
  f=$(mktemp) || ship_tooling "cannot write the request comment"
  trap 'rm -f "$f"' EXIT
  ship_mark "$phrase" > "$f"
  # Read before the post, so the fallback can only be earlier than the comment.
  now=$(date -u +%Y-%m-%dT%H:%M:%SZ)
  c=$(host_pr_comment "$pr" "$f") || ship_fail "comment transport: the request comment did not post" "$c"
  jq -c --argjson pr "$pr" --arg n "$name" --arg l "$login" --arg now "$now" --argjson check "$check" \
    '{pr: $pr, name: $n, login: $l, requested: true, readback: [.url],
      requested_at: (.created_at // $now)} | '"$addcheck" <<<"$c"
  exit 0
fi

out=$(host_pr_request_review "$pr" "$login") || ship_tooling "request call failed"
first_at=$(jq -r '.requested_at // empty' <<<"$out")
if [ "$(jq -r .requested <<<"$out")" != true ]; then
  sleep 5
  out=$(host_pr_request_review "$pr" "$login") || ship_tooling "request call failed"
  # Keep the EARLIER stamp. The first POST may have landed with only its
  # read-back delayed, in which case the retry sees its own event in `before`
  # and falls back to a wall clock later than the request that actually
  # queued. Reporting the later one would make --since wait out a round that
  # arrived in between.
  out=$(jq --arg f "$first_at" '.requested_at = (
          [.requested_at, (if $f == "" then empty else $f end)] | min)' <<<"$out")
fi
jq -c --argjson pr "$pr" --arg n "$name" --arg l "$login" --argjson check "$check" '({pr: $pr, name: $n, login: $l} + .) | '"$addcheck" <<<"$out"
[ "$(jq -r .requested <<<"$out")" = true ]
