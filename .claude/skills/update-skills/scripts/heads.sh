#!/usr/bin/env bash
# The upstream heads `plan` takes: for each GitHub-installed skill in a
# checkout's lock that the source repo does not own, the commit a refresh
# would move it to.
#
#   heads <checkout> [--skip-source <owner/repo>]...
#
# --skip-source leaves that upstream unread: its skills get no head and no
# `unreachable` row, so a plan never moves them. A value that is no
# `owner/repo`, or names no lock entry's source, exits 2. The daily upstream-drift
# check and a Ship run on its issue skip heygen-com/hyperframes, whose 40 to 49
# commits a day would rewrite the drift issue daily; a hand refresh skips
# nothing.
#
# A skill's base is its pin on the checkout's composes lines, else the lock's recorded ref. Its head is the upstream
# default branch's HEAD when it has no base or its folder changed between the
# base and HEAD, and the base itself otherwise: an upstream commit that touches
# only other skills' folders is no drift, and a repo-level comparison would
# report every skill in a busy upstream as drifted on every run. A skill at the
# repo root, or with no skillPath, owns the whole repo; a compare listing 300
# files, GitHub's cap, counts as a folder change, since the list may be cut.
#
# A skill about to move to HEAD whose folder is gone there is a `deleted` row
# and gets no head, since an install at HEAD would find nothing. A folder of the
# same name elsewhere in the upstream is a move, which the skills CLI follows by
# name, so it keeps its head; so does a skill in a tree GitHub truncated.
#
# Read through GitHub's public REST API with curl rather than `gh`, so a
# checkout whose host is Azure DevOps, with no GitHub credentials, still gets
# heads; GH_TOKEN or GITHUB_TOKEN, where set, only raises the rate limit. An
# upstream that does not answer costs only its own skills a head: each is an
# `unreachable` row, and every other upstream is still read.
#
# A GET that fails is tried again, three attempts in all.
#
# stdout: {"heads": {"<skill>": "<sha>"}, "unreachable": [{skill, error}],
#          "deleted": [{skill, head}]}
# exit: 0 · 1 an unreadable lock, or every upstream read failed (the count on
#       stderr, the rows still on stdout) · 2 usage
set -uo pipefail
source "$(dirname "${BASH_SOURCE[0]}")/../../ship-run/scripts/_lib.sh" || { printf '{"error":"cannot source _lib.sh"}\n'; exit 2; }
source "$(dirname "${BASH_SOURCE[0]}")/_lib.sh" || ship_tooling "cannot source update-skills' _lib.sh"

usage='usage: heads <checkout> [--skip-source <owner/repo>]...'
ship_help "$usage" "$@"
[ -n "${1:-}" ] || ship_tooling "$usage"
root=$1; shift
case $root in -*) ship_tooling "$usage" ;; esac
skip='[]'
while [ $# -gt 0 ]; do
  case $1 in
    --skip-source) [[ ${2:-} =~ ^[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+$ ]] || ship_tooling "$usage"
      skip=$(jq -c --arg s "$2" '. + [$s]' <<<"$skip"); shift 2 ;;
    *) ship_tooling "unknown flag: $1" ;;
  esac
done
command -v curl >/dev/null || ship_tooling "curl not installed"

lock=$(jq -ce 'select(type == "object")' "$root/skills-lock.json" 2>/dev/null) || ship_fail "cannot read lock: $root/skills-lock.json"
# A skip that matches no lock source, a typo most likely, would skip nothing.
unmatched=$(jq -r --argjson skip "$skip" '[.skills[]?.source] as $s | $skip[] | select(. as $k | $s | index([$k]) | not)' <<<"$lock" | head -n1)
[ -z "$unmatched" ] || ship_tooling "--skip-source matches no lock source: $unmatched"
token=${GH_TOKEN:-${GITHUB_TOKEN:-}}

api=https://api.github.com
_curl() { curl -fsSL --connect-timeout 10 --max-time 30 -H 'Accept: application/vnd.github+json' "$@"; }
# get <path>: one GET, the body in $body, curl's own error on stderr as
# evidence; on failure $err names the request and get returns 1. Bounded in
# time, so an upstream that accepts and never answers fails here too. A failure
# is tried again, three attempts in all: one flaky route timed out all 15
# upstreams in one run, and every skill of a source repo read as unreachable.
# The token travels as a config on curl's stdin (`-K -`), never as an argument:
# any user on the host reads argv from /proc/<pid>/cmdline.
get() {
  local attempt
  for attempt in 1 2 3; do
    if [ -n "$token" ]; then
      body=$(printf 'header = "Authorization: Bearer %s"\n' "$token" | _curl -K - "$api/$1") && return 0
    else
      body=$(_curl "$api/$1") && return 0
    fi
    [ "$attempt" -eq 3 ] || sleep "$attempt"
  done
  err="cannot read $api/$1"; return 1
}

# One `<skill> <source> <folder> <base>` row per skill to look up, joined by
# the unit separator: tab is whitespace to `read`, which would collapse a root
# skill's empty folder into the next field.
rows=$(jq -r --argjson composed "$(us_composed "$root")" --argjson skip "$skip" "$us_source_repo"'
  ($composed | map({key: .skill, value: .pin}) | from_entries) as $pins
  | .skills | to_entries | sort_by(.key)[]
  | select(.value.sourceType == "github" and (.value | source_repo | not))
  | select(.value.source as $s | $skip | index([$s]) | not)
  | [.key, .value.source, ((.value.skillPath // "") | sub("/?SKILL\\.md$"; "")), ($pins[.key] // .value.ref // "")] | join("\u001f")' <<<"$lock")

# seen maps a source to its HEAD, or to "!<error>" once it failed to answer;
# trees maps one to the SKILL.md paths at its HEAD, null for a truncated tree.
out='{}' miss='[]' gone='[]' seen='{}' trees='{}'
while IFS=$'\037' read -r skill src dir base; do
  [ -n "$skill" ] || continue
  head=$(jq -r --arg s "$src" '.[$s] // ""' <<<"$seen")
  if [ -z "$head" ]; then
    if get "repos/$src/commits/HEAD"; then
      head=$(jq -r '.sha // ""' <<<"$body")
      [ -n "$head" ] || head="!no sha in $api/repos/$src/commits/HEAD"
    else
      head="!$err"
    fi
    seen=$(jq -c --arg s "$src" --arg h "$head" '.[$s] = $h' <<<"$seen")
  fi
  case $head in
    '!'*) miss=$(jq -c --arg k "$skill" --arg e "${head#!}" '. + [{skill: $k, error: $e}]' <<<"$miss"); continue ;;
  esac
  at=$head
  if [ -n "$base" ] && [ "$base" != "$head" ]; then
    if ! get "repos/$src/compare/$base...$head"; then
      miss=$(jq -c --arg k "$skill" --arg e "$err" '. + [{skill: $k, error: $e}]' <<<"$miss"); continue
    fi
    [ "$(jq -r --arg d "${dir:+$dir/}" '(.files | length) >= 300 or any(.files[]? | .filename, .previous_filename // empty; startswith($d))' <<<"$body")" = true ] || at=$base
  elif [ -n "$base" ]; then
    at=$base
  fi
  if [ -n "$dir" ] && [ "$at" != "$base" ]; then
    if ! jq -e --arg s "$src" 'has($s)' <<<"$trees" >/dev/null; then
      if ! get "repos/$src/git/trees/$head?recursive=1"; then
        miss=$(jq -c --arg k "$skill" --arg e "$err" '. + [{skill: $k, error: $e}]' <<<"$miss"); continue
      fi
      trees=$(printf '%s\n%s\n' "$trees" "$body" | jq -sc --arg s "$src" \
        '.[0] + {($s): (.[1] | if .truncated then null else [.tree[].path | select(test("(^|/)SKILL\\.md$"))] end)}') \
        || ship_fail "cannot read the tree of $src at $head"
    fi
    # read-checked: $trees is '{}' or the capture above, which fails the run when its jq does
    if jq -e --arg s "$src" --arg p "/${dir##*/}/SKILL.md" '.[$s] | . != null and all(.[]; "/" + . | endswith($p) | not)' <<<"$trees" >/dev/null; then
      gone=$(jq -c --arg k "$skill" --arg h "$head" '. + [{skill: $k, head: $h}]' <<<"$gone"); continue
    fi
  fi
  out=$(jq -c --arg k "$skill" --arg v "$at" '.[$k] = $v' <<<"$out")
done <<<"$rows"
jq -cn --argjson h "$out" --argjson u "$miss" --argjson g "$gone" '{heads: $h, unreachable: $u, deleted: $g}'
# No head at all, with skills asked for: the plan would read "no drift" off an
# empty `heads`, so the exit says the reads failed. stdout keeps the rows.
if [ "$out" = '{}' ] && [ "$gone" = '[]' ] && [ "$miss" != '[]' ]; then
  printf 'every upstream read failed: %s skills unreachable\n' "$(jq length <<<"$miss")" >&2
  exit 1
fi
