#!/usr/bin/env bash
# The claim: the assignee is the claim, in every repo.
#
#   manage-issue <issue> take [--fresh]       assign me; no-op if already me,
#                                             refused under --fresh
#   manage-issue <issue> release              unassign me
#   manage-issue <issue> handback "<reason>"  -ready-for-agent (read back gone),
#                                             then unassign, +ready-for-human,
#                                             comment the reason
#   manage-issue <issue> close                close it; no-op if already closed
#
# take posts one claim comment, carrying its nonce. A false success here would let a
# concurrent run double-pick, so an issue held by someone else fails loudly and
# every write is re-read before it is reported. A read-back holding another
# identity is `contested`: two runs passed preflight together, so this one gives
# its own assignment back and fails. `--fresh` is a run that began at preflight,
# which read the issue unassigned, so finding it already this identity's means
# another run of this identity took it since: `held` is then a refusal. A rework
# or resumed run holds the claim already and calls take bare.
#
# Two runs of one identity can both read the issue unassigned and both assign,
# and the assignee cannot tell them apart. So the claim comment carries a
# per-run nonce. After posting, take re-reads the comments and keeps the claim
# when the earliest claim comment by this identity that its first read had not
# seen is its own (or none shows yet); only then does it write the nonce to
# this checkout's git dir (`ship-claim-<n>`, unique per worktree and per
# clone), the mark going down last. A loser posts a yield comment withdrawing
# its claim, leaves the nonce file alone (two takes in one checkout share it)
# and answers `held` with `error`. The comments are read before the issue, so
# a claim posted before that first read belongs to a run that had already
# assigned, which the issue read then shows. The current claim is this
# identity's latest claim comment no yield withdrew. release and handback
# answer `claim: held` and write nothing when this identity holds the issue and
# this checkout's nonce is not the current claim's, so neither a race's loser
# nor a checkout left with a stale nonce releases a newer claim. A bare take
# on an issue this identity holds adopts the claim the same way, a new claim
# comment then its nonce, unless this checkout already holds the current one.
# Logins compare through `norm` (lib/jq.sh): `az` and the tracker can spell one
# Entra login in different case.
#
# A hand-back takes the agent label off and reads it back gone before it
# unassigns: an unassigned issue still labelled ready-for-agent is one an
# unattended selection can take. A removal that failed or went unconfirmed keeps
# the claim (`claim: held`, exit 1, `error` saying so). A hand-back whose later
# label edit did not land exits 1 even though the claim is gone: the caller is
# stopping and must say the issue is unlabelled rather than report a clean stop.
#
# close is the only verb that is not about the claim: it closes any open issue,
# claimed or not, which is how a verification disposes of the scratch issue it
# created. `merge` still owns closing the issue a merge resolved.
#
# stdout: {issue, identity, claim: taken|held|contested|released, others?,
#          error?, handed_back?, labels?}; `held` exits 0 bare and 1 with
#          `error` under --fresh, from a release or handback in a checkout
#          not holding the current claim, or from a handback whose
#          ready-for-agent removal went unconfirmed (`released` with `error` there when it held no claim;
#          neither carries `handed_back` or `labels`), `contested` exits 1 with
#          `others` and `error`.
#         {issue, identity, closed: true, already} for close
# exit: 0 done · 1 not done (JSON says which step) · 2 usage or tooling
set -uo pipefail
source "$(dirname "${BASH_SOURCE[0]}")/_lib.sh" || { printf '{"error":"cannot source _lib.sh"}\n'; exit 2; }
usage='usage: manage-issue <issue> take [--fresh]|release|handback "<reason>"|close'
ship_help "$usage" "$@"
ship_args "$usage" "issue arg" "$@"
n=$1; op=$2
# `ship_args` leaves $3 unchecked: handback's reason is free text, not an id.
reason=${3:-}
fresh=false
case $op in
  take) case $# in
          2) ;;
          3) [ "$3" = --fresh ] || ship_tooling "unknown flag: $3"; fresh=true ;;
          *) ship_tooling "take takes no argument beyond --fresh" ;;
        esac ;;
  release|close) [ $# -eq 2 ] || ship_tooling "$op takes no further argument" ;;
  handback) [ -n "$reason" ] || ship_tooling 'handback needs a "<reason>"' ;;
  *) ship_tooling "unknown subcommand: $op" ;;
esac
ship_load_host

# Both reads precede every verb's first write, so a failure here leaves the claim
# exactly as it was, and the error says so.
me=$(host_identity) || ship_tooling "cannot read the signed-in identity: nothing was written, so the claim is as it was"
nonce_file=$(ship_claim_nonce_file "$n") || ship_tooling "not inside a git checkout: nothing was written, so the claim is as it was"
if [ "$op" != close ]; then
  before=$(host_issue_comments "$n") || ship_tooling "cannot read the comments of issue #$n: nothing was written, so the claim is as it was"
fi
issue=$(host_issue_get "$n") || ship_tooling "cannot read issue #$n: nothing was written, so the claim is as it was"
# Functions, not values: a verb that re-reads $issue after a write sees the
# new state through them.
assigned() { jq -e --arg m "$me" "$SHIP_HOLDS"'holds($m)' <<<"$issue" >/dev/null; }
new_nonce() { od -An -N6 -tx1 /dev/urandom | tr -d ' \n'; }
claim_text='Claimed by a ship run'
yield_text='Ship run claim yielded'
# nonces <comments-json> <text>: the nonces this identity's marked comments
# carry after <text>, oldest first; sort_by is stable, so comments in one
# second keep the host's order.
nonces() {
  jq -c --arg me "$me" --arg mk "$SHIP_COMMENT_MARKER" --arg t "$2" "$SHIP_LOGIN_NORM"'[sort_by(.created_at)[]
    | select((.author // "" | norm) == ($me | norm) and (.body // "" | contains($mk)))
    | .body | capture($t + " \\(claim (?<n>[0-9a-f]+)\\)")? | .n]' <<<"$1"
}
claims() { nonces "$1" "$claim_text"; }
# current <comments-json>: the claim this identity holds now, its latest claim
# that no yield comment withdrew; empty when there is none.
current() {
  jq -rn --argjson c "$(claims "$1")" --argjson y "$(nonces "$1" "$yield_text")" '($c - $y) | last // ""'
}
# This checkout holds the claim when its nonce file names the current claim.
mine() { [ -f "$nonce_file" ] && [ "$(cat "$nonce_file")" = "$(current "$before")" ]; }
post_claim() { host_issue_comment "$n" "$(ship_mark "🤖 $claim_text (claim $1): implementation in progress.")" >/dev/null; }
state()    { jq -r .state <<<"$issue"; }

case $op in
  take)
    if assigned; then
      if $fresh; then
        e="held: another run of this identity holds it"
        jq -cn --argjson n "$n" --arg m "$me" --arg e "$e" '{issue: $n, identity: $m, claim: "held", error: $e}'
        echo "$e; this run yields, leaving the claim to it" >&2; exit 1
      fi
      if ! mine; then
        # Adopt: a claim of record for this checkout, then its mark.
        nonce=$(new_nonce)
        post_claim "$nonce" || ship_fail "cannot post the claim comment that adopts #$n: this checkout holds no nonce"
        printf '%s\n' "$nonce" > "$nonce_file" || ship_fail "cannot write $nonce_file to adopt the claim"
      fi
      jq -cn --argjson n "$n" --arg m "$me" '{issue: $n, identity: $m, claim: "held"}'; exit 0
    fi
    others=$(jq -r '.assignees | join(", ")' <<<"$issue")
    [ -z "$others" ] || ship_fail "already claimed: $others"
    nonce=$(new_nonce)
    host_issue_assign "$n" "$me" || ship_fail "assign call failed"
    issue=$(host_issue_get "$n") || ship_fail "cannot re-read issue #$n after assigning"
    others=$(jq -c --arg m "$me" "$SHIP_LOGIN_NORM"'[.assignees[] | select(norm != ($m | norm))]' <<<"$issue") \
      || ship_fail "cannot read the assignees of issue #$n after assigning"
    if [ "$others" != '[]' ]; then
      # Only an assignment this run holds is given back: Azure DevOps' field
      # holds one identity, so an unassign there would clear the other's claim.
      if assigned; then
        host_issue_unassign "$n" "$me" || ship_fail "contested, and the unassign call failed: this run may still hold the issue beside $others"
      fi
      e="contested: $(jq -r 'join(", ")' <<<"$others")"
      jq -cn --argjson n "$n" --arg m "$me" --argjson o "$others" --arg e "$e" '{issue: $n, identity: $m, claim: "contested", others: $o, error: $e}'
      echo "$e; this run gave its own assignment back" >&2; exit 1
    fi
    assigned || ship_fail "assignment did not land"
    post_claim "$nonce" || ship_fail "claim comment did not post: the issue is assigned with no claim of record; a bare take adopts it"
    after=$(host_issue_comments "$n") \
      || ship_fail "cannot re-read the comments of issue #$n after claiming: whether another run of this identity claimed it first is unknown"
    first=$(jq -rn --argjson a "$(claims "$after")" --argjson b "$(claims "$before")" '($a - $b)[0] // ""')
    if [ -n "$first" ] && [ "$first" != "$nonce" ]; then
      # The yield comment withdraws this run's claim of record, so `current`
      # names the winner; the nonce file is the winner's, so it is left alone.
      host_issue_comment "$n" "$(ship_mark "🤖 $yield_text (claim $nonce): another run of this identity claimed first.")" >/dev/null \
        || echo "the yield comment did not post: release the winner's claim by hand if its run cannot" >&2
      e="held: another run of this identity holds it"
      jq -cn --argjson n "$n" --arg m "$me" --arg e "$e" '{issue: $n, identity: $m, claim: "held", error: $e}'
      echo "$e: its claim comment came first; this run yields, leaving the claim to it" >&2; exit 1
    fi
    # The mark goes down last, once the claim is this run's.
    printf '%s\n' "$nonce" > "$nonce_file" || ship_fail "cannot write $nonce_file: the claim is this run's but unmarked; a bare take adopts it"
    jq -cn --argjson n "$n" --arg m "$me" '{issue: $n, identity: $m, claim: "taken"}' ;;

  close)
    if [ "$(state)" = closed ]; then
      jq -cn --argjson n "$n" --arg m "$me" '{issue: $n, identity: $m, closed: true, already: true}'; exit 0
    fi
    host_issue_close "$n" || ship_fail "close call failed"
    issue=$(host_issue_get "$n") || ship_fail "cannot re-read issue #$n after closing"
    [ "$(state)" = closed ] || ship_fail "close did not land"
    jq -cn --argjson n "$n" --arg m "$me" '{issue: $n, identity: $m, closed: true, already: false}' ;;

  release|handback)
    if assigned && ! mine; then
      e="held: this checkout does not hold the current claim on #$n; the run of this identity that does holds it"
      jq -cn --argjson n "$n" --arg m "$me" --arg e "$e" '{issue: $n, identity: $m, claim: "held", error: $e}'
      echo "$e; nothing was written" >&2; exit 1
    fi
    if [ "$op" = handback ]; then
      rfa=$(ship_triage_label ready-for-agent); rfh=$(ship_triage_label ready-for-human)
      if ! { host_issue_remove_label "$n" "$rfa" && ship_issue_lacks_label "$n" "$rfa"; }; then
        c=released; e="could not remove $rfa and confirm it is gone: nothing was unassigned"
        if assigned; then c=held; e="could not remove $rfa and confirm it is gone: the claim was kept"; fi
        jq -cn --argjson n "$n" --arg m "$me" --arg c "$c" --arg e "$e" '{issue: $n, identity: $m, claim: $c, error: $e}'
        echo "$e; re-read the issue before reporting it" >&2; exit 1
      fi
    fi
    already=true
    if assigned; then
      already=false
      host_issue_unassign "$n" "$me" || ship_fail "unassign call failed: the claim may still be held; re-read the issue before reporting it"
      issue=$(host_issue_get "$n") || ship_fail "cannot re-read issue #$n after unassigning: the release is unconfirmed; re-read the issue before reporting it"
      ! assigned || ship_fail "unassign did not land: the claim is still held"
    fi
    rm -f "$nonce_file"
    if [ "$op" = release ]; then
      jq -cn --argjson n "$n" --arg m "$me" --argjson a "$already" '{issue: $n, identity: $m, claim: "released", already: $a}'; exit 0
    fi
    removed=true; added=false; commented=false
    host_issue_add_label "$n" "$rfh" && ship_issue_has_label "$n" "$rfh" && added=true
    host_issue_comment "$n" "$(ship_mark "🤖 Handed back by a ship run: $reason")" >/dev/null && commented=true
    handed=false; [ "$removed" = true ] && [ "$added" = true ] && handed=true
    jq -cn --argjson n "$n" --arg m "$me" --argjson a "$already" --argjson h "$handed" \
      --argjson rm "$removed" --argjson ad "$added" --argjson c "$commented" --arg rfa "$rfa" --arg rfh "$rfh" \
      '{issue: $n, identity: $m, claim: "released", already: $a, handed_back: $h,
        labels: {removed: (if $rm then $rfa else null end), added: (if $ad then $rfh else null end)}, commented: $c}'
    $handed || echo "the claim is released but the hand-back is incomplete: report the labels left null under labels, not a clean stop" >&2
    $handed ;;
esac
