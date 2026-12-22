#!/usr/bin/env bash
# ship phases 6 and 7: the PR in one normalized payload, the read-back after a
# title or body write.
#
#   read-pr <pr>
#
# stdout: {number, url, title, body, head_sha, head_ref, base_ref, draft,
#          state, mergeable, headings[], missing[] | null,
#          outline_missing[] | null}
#   The adapter's PR object: the same fields on both hosts. Comments, review
#   threads and checks come from poll-pr. headings: the body's `## ` section
#   headings, in order (the rule `update-pr-body` reports with). missing: the
#   headings of the profile's `## PR` `Template:` file, read from the checkout
#   root, that the body lacks; [] where there is no profile or the Template: is
#   `None.`, null where the profile or its file cannot be read (null is no
#   answer, not a body that lacks nothing). outline_missing: the paths this
#   branch changes against the base (the three-dot diff to HEAD) that the
#   body's `## Change outline` section does not mention, [] when it mentions
#   each. A path is mentioned by its full path or its basename, which a derived
#   copy under a runtime's project skill folder shares with its source; a
#   vendored skill's files (lock `source` not `.`) are also mentioned by their
#   folder, `<skill folder>/<name>/`. `skills-lock.json`, `CHANGELOG.md` and a
#   path any profile `Baselines:` glob matches are not expected, and a body
#   with no such section misses every path. null where the paths cannot be known: the
#   checkout is not on the PR's head branch, the base does not resolve, or a
#   folder mention meets a lock that cannot be read (no answer, not an outline
#   that misses nothing).
# exit: 0 · 2 the PR could not be read
set -uo pipefail
source "$(dirname "${BASH_SOURCE[0]}")/_lib.sh" || { printf '{"error":"cannot source _lib.sh"}\n'; exit 2; }
usage='usage: read-pr <pr>'
ship_help "$usage" "$@"
ship_args "$usage" pr "$@"
pr=$1
[ $# -eq 1 ] || ship_tooling "unknown flag: $2"
ship_load_host

pull=$(host_pr_get "$pr") || ship_tooling "cannot read PR $pr"
ship_pr_readback "$pull"
