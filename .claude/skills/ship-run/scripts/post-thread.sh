#!/usr/bin/env bash
# Audit run, report-only: post one finding as a review thread on a line of the
# PR's diff, for a head the audit cannot push a fix to (a fork's).
#
#   post-thread <pr> <path> <line> --body-file <path>
#
# One call per finding, so each is a thread of its own that the contributor
# answers and resolves, and that poll-pr, reply-thread and resolve-thread reach
# by its id. <path> is repo-relative and <line> a line of the head's version of
# it that the PR's diff shows: GitHub refuses any other line (status 422). The
# PR's head is read first: the thread sits on the commit the audit read.
#
# stdout: {pr, path, line, id, url}; a failure {error, status}, the host's
#         status for the failed post
# exit: 0 posted · 1 post failed · 2 usage, or the PR's head unreadable
set -uo pipefail
source "$(dirname "${BASH_SOURCE[0]}")/_lib.sh" || { printf '{"error":"cannot source _lib.sh"}\n'; exit 2; }
usage='usage: post-thread <pr> <path> <line> --body-file <path>'
ship_help "$usage" "$@"
ship_args "$usage" "pr arg arg" "$@"
pr=$1 path=$2 line=$3; shift 3
[[ $line =~ ^[1-9][0-9]*$ ]] || ship_tooling "$usage"
[ "${1:-}" = --body-file ] && [ $# -eq 2 ] || ship_tooling "$usage"
[ -r "$2" ] || ship_tooling "cannot read $2"
ship_require_no_trigger "$2"
ship_load_host
head=$(host_pr_get "$pr" | jq -er '.head_sha | select(type == "string" and . != "")') \
  || ship_tooling "cannot read the head of PR $pr"
f=$(mktemp) || ship_tooling "cannot write the thread"
trap 'rm -f "$f"' EXIT
ship_mark_file "$2" "$f" || ship_tooling "cannot read $2"
out=$(host_pr_thread_create "$pr" "$head" "$path" "$line" "$f") || ship_fail "thread failed" "$out"
jq -c --argjson pr "$pr" --arg p "$path" --argjson l "$line" '{pr: $pr, path: $p, line: $l, id, url}' <<<"$out"
