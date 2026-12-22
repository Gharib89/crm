#!/usr/bin/env bash
# Reflect the PR on its issue, so a human reading the issue sees the PR.
#
#   reflect <issue> <pr|url>
#
# Phase 6 passes the `url` that `open-pr --verify` answered with, which reads no
# PR; a bare number costs the read that finds its URL. Only the URL's shape is
# checked, not its repo: the host's URL for a renamed repo differs from origin's.
#
# stdout: {issue, pr, url, reflected, posted}   reflected=true on every exit 0: the issue carries the link; posted=false when it already did, a success with nothing written
# exit: 0 · 1 comment failed · 2 usage or tooling
set -uo pipefail
source "$(dirname "${BASH_SOURCE[0]}")/_lib.sh" || { printf '{"error":"cannot source _lib.sh"}\n'; exit 2; }
usage='usage: reflect <issue> <pr|url>'
ship_help "$usage" "$@"
ship_args "$usage" "issue arg" "$@"
n=$1; pr=$2; url=""
[ $# -eq 2 ] || ship_tooling "unknown flag: $3"
if [[ $pr =~ ^https://[^[:space:]]+/(pull|pullrequest)/([0-9]+)$ ]]; then
  url=$pr; pr=${BASH_REMATCH[2]}
fi
[[ $pr =~ ^[0-9]+$ ]] || ship_tooling "$usage"
ship_load_host
if [ -z "$url" ]; then
  url=$(host_pr_get "$pr" | jq -r .url) || ship_tooling "cannot read PR $pr"
  [ -n "$url" ] && [ "$url" != null ] || ship_tooling "cannot read PR $pr"
fi
line="PR: $url"
marked=$(ship_mark "$line")
posted=false
# A read that failed is no verdict on the line: posting on it could post twice.
comments=$(host_issue_comments "$n" ungraded) || ship_tooling "cannot read issue #$n's comments: nothing was posted"
# The bare line and the marker-only form too: comments posted before the marker,
# or before the visible line, existed are the same line.
jq -e --arg l "$line" --arg m "$marked" --arg o "$line"$'\n'"$SHIP_COMMENT_MARKER" 'any(.[]; .body == $l or .body == $m or .body == $o)' <<<"$comments" >/dev/null; found=$?
[ "$found" -le 1 ] || ship_tooling "cannot read issue #$n's comments: nothing was posted"
if [ "$found" -eq 1 ]; then
  host_issue_comment "$n" "$marked" >/dev/null || ship_fail "comment on issue #$n failed"
  posted=true
fi
jq -cn --argjson n "$n" --argjson pr "$pr" --arg u "$url" --argjson p "$posted" '{issue: $n, pr: $pr, url: $u, reflected: true, posted: $p}'
