#!/usr/bin/env bash
# The unattended lane's selection rule, the same in every repo: the oldest-created
# open issue labelled ready-for-agent, with no assignee, no open blocker and no
# open sub-issue, walking candidates ascending until one passes. A parent is
# numbered before its children, so one carrying the label would be picked first
# and shipped as one oversized PR; one whose sub-issues are all closed is
# selectable again, so leftover work is not hidden forever. In a cloud sandbox
# (ship_cloud_sandbox) a candidate carrying the profile's `Skip label:` is passed
# over before the host is asked about it: a run there could not verify its change.
#
#   select
#
# stdout: {selected: n, title, url}                        exit 0
#         {selected: null, reason: "nothing-ready"}         exit 1
#         {selected: null, reason: "blockers-unavailable", candidate: n}  exit 1
#   Both hosts have a blocker and a sub-issue query, so a failed query STOPS:
#   shipping a dependent issue out of order builds a PR on unmerged work, and
#   reading a failed sub-issue query as none would ship a parent.
set -uo pipefail
source "$(dirname "${BASH_SOURCE[0]}")/_lib.sh" || { printf '{"error":"cannot source _lib.sh"}\n'; exit 2; }
usage='usage: select'
ship_help "$usage" "$@"
[ $# -eq 0 ] || ship_tooling "select takes no arguments"
ship_load_host
label=$(ship_triage_label ready-for-agent)
candidates=$(host_issues_ready "$label") || ship_tooling "cannot list ready issues"
skip=""
if ship_cloud_sandbox && profile=$(ship_profile_path) && [ -f "$profile" ]; then
  body=$(cat "$profile") || ship_tooling "cannot read $profile"
  skip=$(ship_skip_label "$body")
fi
if [ -n "$skip" ]; then
  # Any casing, as GitHub compares label names.
  candidates=$(jq --arg l "$skip" '($l | ascii_downcase) as $l
    | map(select(any(.labels[]; ascii_downcase == $l) | not))' <<<"$candidates") || ship_tooling "cannot read the ready issues' labels"
fi
while IFS= read -r c; do
  [ -n "$c" ] || continue
  n=$(jq -r .number <<<"$c")
  blockers=$(host_issue_blockers_open "$n") || {
    jq -cn --argjson n "$n" '{selected: null, reason: "blockers-unavailable", candidate: $n}'; exit 1; }
  [ "$(jq length <<<"$blockers")" -eq 0 ] || continue
  children=$(host_issue_subissues_open "$n") || {
    jq -cn --argjson n "$n" '{selected: null, reason: "blockers-unavailable", candidate: $n}'; exit 1; }
  [ "$(jq length <<<"$children")" -eq 0 ] || continue
  issue=$(host_issue_get "$n") || continue
  # The list query already excluded assignees; re-read once so a claim landing
  # between the two calls is not double-picked.
  [ "$(jq '.assignees | length' <<<"$issue")" -eq 0 ] || continue
  jq -cn --argjson n "$n" --argjson i "$issue" '{selected: $n, title: $i.title, url: $i.url}'; exit 0
done < <(jq -c '.[]' <<<"$candidates")
jq -cn '{selected: null, reason: "nothing-ready"}'; exit 1
