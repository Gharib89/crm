#!/usr/bin/env bash
# The one thing CI cannot answer: has this branch seen every commit on its base?
# A leg that checks out the PR head never runs with the base's newer commits, so
# a branch that predates a merge still goes green; and whatever ref CI tests,
# every "does this already exist in the repo?" answer taken from this worktree
# was pre-merge. Pure git, host-neutral, run inline before the local gate and
# after every conflict resolution.
#
#   base-fresh [--base <ref>]
#
# The base is origin/HEAD, the repo's default branch, unless --base names one:
# an audit of a PR into another branch passes origin/<base_ref>, its own base.
#
# stdout: {fresh, base, behind, ahead, fetched, branch}   the newest 39 behind commits on stderr
#   branch: the current branch name, null on a detached HEAD
# exit: 0 fresh · 1 behind (catch up, then re-run) · 2 the base could not be resolved
#   (an unknown --base included), or HEAD is the base branch itself (run from the
#   worktree: there HEAD is the base, so "fresh" would answer nothing about the
#   run's own branch)
#   Catching up is always a merge of the base, never a rebase: phase 5 runs
#   before `open-pr`, so the branch is not on origin yet, and a rebase would
#   rewrite the commit SHAs the Run file already cites (Reverted-fix, Stop). A
#   merge also keeps the plain push `open-pr` makes (and any later push) a
#   fast-forward; the squash merge lands one commit on the base either way.
#   An unresolvable base fails: a check that could not ask its question must
#   not answer "fresh". Offline is fine (the last-known ref still compares).
set -uo pipefail
source "$(dirname "${BASH_SOURCE[0]}")/_lib.sh" || { printf '{"error":"cannot source _lib.sh"}\n'; exit 2; }
usage='usage: base-fresh [--base <ref>]'
ship_help "$usage" "$@"
base=
while [ $# -gt 0 ]; do
  case $1 in
    --base) ship_flag_value "$usage" "${2:-}"; base=$2; shift 2 ;;
    *) ship_tooling "$usage" ;;
  esac
done
git rev-parse --is-inside-work-tree >/dev/null 2>&1 || ship_tooling "not inside a git checkout"

fetched=true
git fetch -q origin >/dev/null 2>&1 || { fetched=false; echo "fetch failed; comparing against the last-known base" >&2; }
[ -n "$base" ] || base=$(ship_base_ref) || ship_tooling "cannot resolve origin/HEAD"
git rev-parse --verify -q "$base" >/dev/null || ship_tooling "base $base is not a known ref"

branch=$(git symbolic-ref -q --short HEAD) || branch=
[ "$branch" != "${base#origin/}" ] || ship_tooling "HEAD is the base branch ${base#origin/}; run from the worktree"

behind=$(git rev-list --count "HEAD..$base") || ship_tooling "cannot compare HEAD with $base"
ahead=$(git rev-list --count "$base..HEAD")
fresh=true; [ "$behind" -eq 0 ] || fresh=false
if ! $fresh; then
  # The header plus the newest 39 commits: 40 lines in all, the size the
  # mechanics cap their stderr evidence at. `behind` in the JSON stays the full count.
  { echo "branch has not seen these commits on $base; merge $base in, which keeps cited commit SHAs reachable, and re-run:"; git log --oneline -39 "HEAD..$base"; } >&2
fi
jq -cn --argjson f "$fresh" --arg b "$base" --argjson behind "$behind" --argjson ahead "$ahead" --argjson fe "$fetched" --arg br "$branch" \
  '{fresh: $f, base: $b, behind: $behind, ahead: $ahead, fetched: $fe, branch: (if $br == "" then null else $br end)}'
$fresh
