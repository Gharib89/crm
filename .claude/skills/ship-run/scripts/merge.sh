#!/usr/bin/env bash
# ship phase 9, after explicit "merge" or a clean opted-in gate: squash-merge
# with the PR title as the subject, re-verify merged, confirm the issue closed (close it
# explicitly if the link did not fire), delete the remote branch and PROVE the
# deletion, fast-forward the local base branch from the checkout that holds it,
# release the claim and strip ready-for-agent so a reopened issue goes back
# through triage instead of being refused forever. Worktree teardown is
# `cleanup`, run after this.
#
#   merge <pr> <issue|none> <head> [--worktree <path>, the feature checkout to
#     run the main-checkout lookup and the base freshness check from, and whose
#     claim nonce a release removes, default the current directory; teardown
#     is cleanup, run after this] [--run
#     <issue|slug>, the run whose Run file holds the admission record; default
#     the issue, required for `none`]
#
# `none` as the issue argument is the task-spec run: there is no issue to close
# or release, so those steps are skipped and their fields are absent from the
# JSON. The merge, the branch deletion and the base fast-forward run unchanged.
#
# `<head>` is the `head_sha` the merge gate read from `read-pr`: the merge lands
# that head or nothing. It goes to the host's merge call, which refuses a PR
# whose head has moved, so the binding holds at the host and not only here.
#
# Before any of that, three refusals. A PR that is neither open nor already merged
# is no longer the authorized PR: exit 1 `pr-closed: <state>`, with
# nothing merged, no issue closed and no branch deleted. The host's merge
# endpoint accepts a closed PR, so a run that comes back to a stale PR number
# would otherwise land a branch somebody deliberately closed. Then an open PR
# whose head is not `<head>` carries commits nobody read at the merge gate:
# exit 1 `head-moved: <current> != <gated>`. Then the branch is
# proven fresh against its base: the base can move between phase 5's
# `base-fresh` and merge authorization, and the squash would land a branch blind
# to those commits, which leaves the summary they approved written against a
# different tree than the one that would land. The gated SHA is compared with
# the PR's own base ref after a fetch of that ref; a failed fetch is a tooling
# error (exit 2), since a cached ref is no answer. Refused as exit 1 `stale-base`.
#
# Then three more, each from the merge call's own reading, since a host's merge
# endpoint admits a token that bypasses the repo's required checks and a body edit
# after `ci-wait` re-fires a workflow on the same head (#1204). The sandbox
# marker (ship_cloud_sandbox) with no `Sandbox merge: yes` under the
# profile's `## Cloud lane` is `cloud-sandbox`, and a Codex run
# (ship_runtime_merges) is `codex-runtime`, both handing the open PR to whoever
# merges (#1510), from ship_merge_handoff, which `gate summary` names first;
# every profile line here is read from the main checkout, not the feature
# branch under the gate. A head with no admission record
# in the Run file (`run-file gate admit`: `clean` when the clean gate read that
# head, `human` when the human said "merge", `waiver` with the ruling text when
# a standing waiver or delegated ruling waived the hold) is `no-gate-record`. The record
# is read under the default record root only: a run started with `--scratchpad`
# keeps its record elsewhere and a human merges it. A `clean` record on a PR
# whose base is not the default branch is `base-retargeted`: the clean gate
# compared the ship profile against the default branch, the base `open-pr` gives
# every PR (#1338), so a PR retargeted since is one that gate never judged. A head whose
# checks, read just now through the host seam, are not all settled and passing
# within the profile's `Legs:` and `No-checks legal:` is `checks-unsettled`, for a
# `human` or `waiver` record. A `clean` record is graded instead by `run-file
# gate clean` over those checks, the evaluator that admitted it, so a covering
# check turned red, the merge policy or a record that no longer reads clean is
# `clean-gate-held: <holds>` (#1484). Each is exit 1 with nothing merged,
# closed or deleted. An already-merged PR
# skips all of them.
#
# The remote branch is deleted under a lease on the PR's head, so a branch
# recreated under the same name after the merge keeps its commits: it is noted
# on stderr and left, and `remote_branch_deleted` reads true, since no ref on
# origin still points at the PR's head. A fork's head (`fork` set) deletes
# nothing, its branch being the fork's, and reads true; the merged head is kept
# for cleanup under `audit-pr-<pr>`, the report-only audit's branch.
#
# After the branch deletion, the PR's older screenshot sets are pruned from
# `ship-screenshots`, the newest head's kept (`screenshots`, ADR 0026);
# `screenshots_pruned` reads true where there was nothing to prune.
#
# stdout: {merged, issue_closed, remote_branch_deleted, base_updated,
#          claim_released, ready_for_agent_removed, screenshots_pruned}
#         `merge none` omits issue_closed, claim_released and ready_for_agent_removed.
# exit: 0 every step true · 1 a step is false (re-run merge: an already-merged
#       PR skips straight to the remaining steps), the PR is
#       neither open nor already merged (`{"error": "pr-closed: <state>"}`), its
#       head moved (`{"error": "head-moved: <current> != <gated>"}`), the base
#       moved
#       (`{"error": "stale-base: behind <n> on <base>"}`), or a #1204 refusal
#       (`cloud-sandbox: ...`, `codex-runtime: ...`, `no-gate-record: ...`,
#       `base-retargeted: ...`,
#       `checks-unsettled: ...`, `clean-gate-held: ...`);
#       none merges anything, and each carries `remedy`, how the run comes back
#       to the merge gate
#       · 2 usage or tooling, a failed fetch of the PR's base included
set -uo pipefail
# No `set -e`: the steps below use explicit `|| flag=false`, and
# `git ls-remote --exit-code` returning non-zero is a SUCCESS signal.
source "$(dirname "${BASH_SOURCE[0]}")/_lib.sh" || { printf '{"error":"cannot source _lib.sh"}\n'; exit 2; }
usage='usage: merge <pr> <issue|none> <head> [--worktree <path>, the feature checkout to run the main-checkout lookup and the base freshness check from, and whose claim nonce a release removes, default the current directory; teardown is cleanup, run after this] [--run <issue|slug>, the run whose Run file holds the admission record, default the issue, required for none]'
ship_help "$usage" "$@"
ship_args "$usage" "pr issue|none head" "$@"
pr=$1; issue=$2; gated=$3; shift 3
wt=""; run_id=""
while [ $# -gt 0 ]; do
  case $1 in
    --worktree) ship_flag_value "$usage" "${2:-}"; wt=$2; shift 2 ;;
    --run) ship_flag_value "$usage" "${2:-}"; run_id=$2; shift 2 ;;
    *) ship_tooling "unknown flag: $1" ;;
  esac
done
# The Run file the admission record lives in: the run's own issue or slug.
[ -n "$run_id" ] || run_id=$issue
# A task-spec run has no issue to name the Run file, so `none` must say its slug,
# checked before any refusal whose remedy names the run.
[ "$run_id" != none ] || ship_tooling "merge none needs --run <slug>, the Run file holding the admission record"
ship_load_host
main=$(cd "${wt:-.}" && ship_main_checkout) || ship_tooling "not inside a git checkout"

merged=false; issue_closed=false; remote_deleted=false; base_updated=false; released=false; rfa_removed=false
shots_pruned=false
# A task-spec run has no issue: its steps are skipped, their flags stand true so
# the exit test below reads only the steps that ran, and `finish` drops them.
[ "$issue" != none ] || { issue_closed=true; released=true; rfa_removed=true; }
finish() {
  jq -cn --argjson m "$merged" --argjson i "$issue_closed" --argjson r "$remote_deleted" \
    --argjson b "$base_updated" --argjson c "$released" --argjson l "$rfa_removed" --arg n "$issue" \
    --argjson s "$shots_pruned" \
    '{merged: $m, issue_closed: $i, remote_branch_deleted: $r, base_updated: $b, claim_released: $c, ready_for_agent_removed: $l,
      screenshots_pruned: $s}
     | if $n == "none" then del(.issue_closed, .claim_released, .ready_for_agent_removed) else . end'
  exit "$1"
}

prj=$(host_pr_get "$pr") || ship_tooling "cannot read PR $pr"
state=$(jq -r '.state // ""' <<<"$prj")
# Before anything else the authorized PR itself is read: one that is closed
# no longer admits the merge. Ahead of the
# freshness check because a closed PR's branch has nothing to be fresh against,
# and a stale-base refusal there would name the wrong reason.
closed=$(ship_pr_state_reason "$state")
[ -z "$closed" ] || ship_refuse "$closed" "report it at the merge gate and ask the human; the run reopens no PR"
# The title, branch, base and head decide what is merged, under which subject,
# and what is deleted, so a missing one is a tooling error, never `null`.
title=$(jq -er '.title // empty' <<<"$prj") || ship_tooling "PR $pr has no title"
branch=$(jq -er '.head_ref // empty' <<<"$prj") || ship_tooling "PR $pr has no head_ref"
base=$(jq -er '.base_ref // empty' <<<"$prj") || ship_tooling "PR $pr has no base_ref"
head=$(jq -er '.head_sha // empty' <<<"$prj") || ship_tooling "PR $pr has no head_sha"
# A fork's head (`fork` set) is a branch of the fork, never origin's: its name may
# be the base's own, and there is nothing on origin to delete.
fork=$(jq -c '.fork // null' <<<"$prj")
[ "$fork" != null ] || [ "$branch" != "$base" ] || ship_tooling "PR head is the base branch; refusing"

# 1. Merge, then verify: the read-back is what says the call took.
if [ "$state" = merged ]; then merged=true
else
  [ "$head" = "$gated" ] || ship_refuse "head-moved: $head != $gated" "the approval covered the old head only: read-pr, read the new commits, cite or re-run the local gate for the new head, ci-wait $pr --sha $head --save $run_id, then gate summary and ask again (opted in: decide on it)"
  # The freshness check, in the checkout that holds the run's branch, before
  # anything is squashed: attended, merge the base in, re-run the local gate and
  # come back to the merge gate; unattended, hand back. A PR that is already
  # merged stops short of it: its branch is behind a base its own squash
  # advanced, and the run still owes the cleanup steps below.
  # The gated SHA is what lands, so it is the one compared, against the PR's own
  # target freshly fetched here: the checkout's HEAD may carry unpushed commits
  # the published head lacks, and a failed fetch leaves only a cached ref, which
  # is no answer (#1342).
  git -C "${wt:-.}" fetch -q origin "+refs/heads/$base:refs/remotes/origin/$base" >/dev/null 2>&1 \
    || ship_tooling "cannot fetch origin/$base, so freshness is unknown: restore access to origin and re-run"
  behind=$(git -C "${wt:-.}" rev-list --count "$gated..refs/remotes/origin/$base" 2>/dev/null) \
    || ship_tooling "cannot compare $gated with origin/$base"
  fresh=$(jq -n --argjson n "$behind" --arg b "origin/$base" '{fresh: ($n == 0), behind: $n, base: $b}')
  stale=$(ship_stale_base_reason "$fresh")
  [ -z "$stale" ] || ship_refuse "$stale" "merge the base in, re-run the local gate and ci-wait $pr --save $run_id on the new head, then come back to the merge gate for gate summary"
  # The #1204 refusals, after every cheaper one and just before the host call.
  # The profile is the main checkout's, never the feature branch's: the PR under the
  # gate must not grant its own sandbox merge or drop a leg from `Legs:`.
  profile=""; [ -f "$main/docs/agents/ship.md" ] && profile=$(cat "$main/docs/agents/ship.md")
  handoff=$(ship_merge_handoff "$profile") && ship_refuse "${handoff%%$'\n'*}" "${handoff#*$'\n'}"
  root=$(cd "${wt:-.}" && ship_record_root) || ship_tooling "cannot locate the Run file root"
  record=$(ship_admission_kind "$root/ship-$run_id/run.md" "$gated")
  [ -n "$record" ] || ship_refuse "no-gate-record: no clean gate verdict, merge word or waiver recorded for $gated in $root/ship-$run_id/run.md" "record what admits this head with run-file gate admit, then merge again"
  if [ "$record" = clean ]; then
    dflt=$(cd "${wt:-.}" && ship_base_ref) || ship_tooling "cannot resolve origin/HEAD"
    [ "$base" = "${dflt#origin/}" ] || ship_refuse "base-retargeted: PR $pr targets $base, but the clean gate compared the ship profile against ${dflt#origin/}" "post the summary with the reply line, wait for the human's merge, record it with gate admit human, then merge again"
  fi
  # A PR body or title edit re-fires `edited` workflows, and GitHub registered the new
  # run about 3.5s after the edit returned (measured, #1204), so a read straight after
  # an edit sees only the old success. The grace puts the read past that window.
  sleep "${SHIP_MERGE_CHECKS_GRACE:-6}"
  cks=$(host_pr_checks "$pr" "$gated" 2>/dev/null) && ship_checks_valid "$cks" \
    || ship_tooling "cannot read the checks on $gated"
  if [ "$record" = clean ]; then
    # A clean admission is the clean gate's verdict, so it is re-read over the
    # checks read just now: a check that turned red after the admission, or a
    # policy or record that no longer admits it, holds the merge.
    answer=$(ship_ci_answer "$cks" "$profile" "$gated") || ship_tooling "cannot grade the checks on $gated"
    held=$(cd "${wt:-.}" && bash "$SHIP_SCRIPTS/run-file.sh" gate clean - --head "$gated" --file "$root/ship-$run_id/run.md" <<<"$answer" 2>/dev/null)
    case $? in
      0) ;;
      1) ship_refuse "clean-gate-held: $(jq -r "$SHIP_HELD_LINE"'.held_by | held_line' <<<"$held")" "settle each hold, re-run ci-wait $pr --sha $gated --save $run_id and gate admit clean, then merge again; under a Default merge policy the human's merge is recorded with gate admit human" ;;
      *) ship_tooling "cannot evaluate the clean gate on $gated: $(jq -r '.error // empty' <<<"$held" 2>/dev/null)" ;;
    esac
  else
    unsettled=$(ship_unsettled_checks "$cks" "$profile") || ship_tooling "cannot grade the checks on $gated"
    unsettled=$(paste -sd, - <<<"$unsettled" | sed 's/,/, /g')
    [ -z "$unsettled" ] || ship_refuse "checks-unsettled: $unsettled" "re-run ci-wait $pr --sha $gated --save $run_id and merge again once it settles green; a red check goes back to the fix loop, never to a waiver"
  fi
  host_pr_merge "$pr" "$title (#$pr)" "$gated" >/dev/null 2>&1 || echo "merge call failed; verifying state anyway" >&2
  # Azure DevOps completes asynchronously: the completion PATCH returns the
  # still-active PR and the merge lands a few seconds later, so poll for it.
  for _ in $(seq 1 10); do
    [ "$(host_pr_get "$pr" | jq -r .state)" = merged ] && merged=true && break
    sleep 3
  done
fi
[ "$merged" = true ] || { echo "PR $pr did not reach merged; stopping before any cleanup" >&2; finish 1; }
# Remote deletion removes its tracking ref too. Keep the host-confirmed head so
# cleanup can still distinguish merged commits from later local-only work.
# A fork's head is kept under the report-only audit's own branch, `audit-pr-<pr>`
# (isolate --report-only), the name cleanup is given, since the fork's branch
# name is not one this machine holds.
merged_ref=$branch
[ "$fork" = null ] || merged_ref=audit-pr-$pr
git -C "$main" update-ref "refs/ship/merged/$merged_ref" "$head" \
  || { echo "cannot retain merged head for cleanup; stopping before any branch delete" >&2; finish 1; }

# 2. The linked issue: give the host's automation a beat, then close explicitly.
if [ "$issue" != none ]; then
  for _ in 1 2 3; do
    [ "$(host_issue_get "$issue" | jq -r .state)" = closed ] && issue_closed=true && break
    sleep 2
  done
  if [ "$issue_closed" = false ]; then
    host_issue_close "$issue" >/dev/null 2>&1
    [ "$(host_issue_get "$issue" | jq -r .state)" = closed ] && issue_closed=true
  fi
fi

# 3. Remote branch: delete under a lease on the PR's head, then prove. ls-remote
# --exit-code returns 2 only when no ref matches; 0 at another commit is a branch
# recreated under the name, kept; anything else (0 at the PR's head, 128 transient) is not proof.
# A fork's branch is not on origin, so there is none to delete.
if [ "$fork" != null ]; then at="" rc=2
else
  git -C "$main" push --force-with-lease="refs/heads/$branch:$head" origin --delete "$branch" >/dev/null 2>&1 || true
  at=$(git -C "$main" ls-remote --exit-code origin "refs/heads/$branch" 2>/dev/null); rc=$?
fi
at=${at%%[[:space:]]*}
if [ "$rc" -eq 2 ]; then remote_deleted=true
elif [ "$rc" -eq 0 ] && [ "$at" != "$head" ]; then
  remote_deleted=true
  echo "origin/$branch is at $at, not the PR's head $head: recreated after the merge, so kept" >&2
fi

# 3b. Screenshots: keep the newest head's set on `ship-screenshots`, the one the
# merged body links to, and drop the PR's older sets (lib/screenshots.sh). No
# branch, no set or a host without image hosting is nothing to prune.
if (cd "$main" && ship_screenshots_prune "$pr"); then shots_pruned=true
else echo "screenshots: the PR's older sets on ship-screenshots were not pruned" >&2; fi

# 4. Fast-forward the local base from the checkout that holds it. A plain pull
# from the feature worktree would pull the base INTO the feature branch. A
# transient index.lock from a concurrent `git status` is retried and left in
# place (deleting one is only safe with no git process running, which this script
# cannot prove). A diverged local base is reported and kept. The pull or the ref
# update fetches the base itself, so the merge is fetched once.
holder=$(git -C "$main" worktree list --porcelain | awk -v b="refs/heads/$base" '$1=="worktree"{w=$2} $1=="branch" && $2==b {print w}' | head -1)
if [ -n "$holder" ]; then
  fflog=$(mktemp); trap 'rm -f "$fflog"' EXIT
  for attempt in 1 2 3; do
    git -C "$holder" pull --ff-only origin "$base" >"$fflog" 2>&1 && base_updated=true && break
    grep -q 'index.lock' "$fflog" || break   # only a lock is worth retrying
    sleep "$attempt"
  done
  [ "$base_updated" = true ] || { echo "local $base in $holder could not fast-forward; left untouched:" >&2; ship_tail40 "$fflog"; }
  rm -f "$fflog"
elif git -C "$main" show-ref --verify --quiet "refs/heads/$base"; then
  git -C "$main" fetch origin "$base:$base" >/dev/null 2>&1 && base_updated=true \
    || echo "local $base has diverged from origin/$base; left untouched" >&2
else
  # No local base branch to update: only origin's tracking ref moves.
  git -C "$main" fetch origin "$base" >/dev/null 2>&1
  base_updated=true
fi

# 5. Release the claim and strip ready-for-agent.
if [ "$issue" != none ]; then
  me=$(host_identity) || me=""
  if [ -n "$me" ]; then
    # Through `norm`: `az` and the tracker can spell one Entra login in different case.
    if host_issue_get "$issue" | jq -e --arg m "$me" "$SHIP_HOLDS"'holds($m)' >/dev/null; then
      host_issue_unassign "$issue" "$me" >/dev/null 2>&1
    fi
    host_issue_get "$issue" | jq -e --arg m "$me" "$SHIP_HOLDS"'holds($m) | not' >/dev/null && released=true
    # The claim's nonce (manage-issue) goes with it, so a stale one cannot
    # release a later claim of this identity from this checkout.
    if [ "$released" = true ] && nf=$(ship_claim_nonce_file "$issue" "${wt:-.}"); then rm -f "$nf"; fi
  fi
  rfa=$(ship_triage_label ready-for-agent)
  host_issue_remove_label "$issue" "$rfa" >/dev/null 2>&1
  ship_issue_lacks_label "$issue" "$rfa" && rfa_removed=true
fi

[ "$issue_closed" = true ] && [ "$remote_deleted" = true ] && [ "$base_updated" = true ] \
  && [ "$released" = true ] && [ "$rfa_removed" = true ] && [ "$shots_pruned" = true ] && finish 0
finish 1
