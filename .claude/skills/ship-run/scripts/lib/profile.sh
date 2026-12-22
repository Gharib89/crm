#!/usr/bin/env bash
# Ship library: where the ship profile lives and what its lines say. Sourced by
# ../_lib.sh, never run.

# ship_profile_path: the ship profile in the checkout the caller runs in, rather
# than the main one: a run inside a worktree is governed by the profile on its
# own branch, and a repo's first profile lands on a branch before it ever
# reaches main. Fails outside a checkout. Whether the file is there is the
# caller's own question, because the two that ask it answer differently: for
# preflight an absent profile is a stop, and for `ci-wait` it is the default
# grace standing.
# The profile's path from the checkout root, which the clean gate also reads
# at a commit.
SHIP_PROFILE_REL=docs/agents/ship.md
ship_profile_path() {
  local here
  here=$(ship_project_root) || return 1
  printf '%s/%s' "$here" "$SHIP_PROFILE_REL"
}

# ship_reviewers_count <label> <profile>: a run-wide count under `## Reviewers`,
# above its first `###` block, which preflight and `run-file tasks` both answer:
# `Self-review cap` or `Subagent limit`, its default where the line is absent, so
# a profile without the line keeps running. A profile that cannot be read, or a
# value that is not a count, prints why and returns 1, never the default: a typo
# there would silently change how many rounds or minutes a run spends.
ship_reviewers_count() { # <label> <profile>
  local section line default unit max=""
  case $1 in
    "Self-review cap") default=3 unit=rounds ;;
    # At most 119: the background shell call that times it runs 120 minutes at most.
    "Subagent limit") default=30 unit=minutes max=119 ;;
    *) echo "no such count"; return 1 ;;
  esac
  section=$(ship_section Reviewers "$2") || { echo "the profile cannot be read"; return 1; }
  line=$(awk -v l="$1:" '/^### / { done = 1 }
    !done && index($0, l) == 1 { v = substr($0, length(l) + 1); sub(/^[ \t]+/, "", v); sub(/[ \t\r]+$/, "", v); print "=" v; done = 1 }' <<<"$section")
  if [ -z "$line" ]; then echo "$default"
  elif [[ ${line#=} =~ ^[1-9][0-9]*$ ]] && { [ -z "$max" ] || { [ "${#line}" -le 4 ] && [ "${line#=}" -le "$max" ]; }; }; then echo "${line#=}"
  else echo "${line#=} is not a whole number of $unit, 1 or more${max:+ and at most $max}"; return 1; fi
}

# ship_body_check_path: the repo's own body checker, the path from the checkout
# root on the profile's `## PR` `Body-check:` line, which `open-pr` and
# `update-pr-body` run through `ship_require_body_check` on the body they would
# publish. Prints nothing for no profile, no line or `None.`: a repo with no
# checker publishes as it always did. A line inside a fenced block is example
# text, not the setting; a profile that exists and cannot be read returns 1,
# which the caller reads as tooling, not as no checker.
ship_body_check_path() {
  local profile text
  profile=$(ship_profile_path) && [ -f "$profile" ] || return 0
  text=$(cat "$profile") || return 1
  text=$(ship_profile_line PR Body-check <<<"$text")
  [ -z "$text" ] || [ "$text" = None. ] || printf '%s\n' "$text"
}

# ship_no_checks_expected <profile-body>: true when the profile's `## CI` block
# says both that no leg runs on a PR (`Legs: None.`) and that an empty check list
# is legal (`No-checks legal: yes`). That pair answers, up front, the question
# `ci-wait`'s no-checks grace exists to ask, so a run in such a repo waits
# nothing instead of two minutes for a check the profile says never comes
# (#218). Either fact alone keeps the grace: a repo with no legs that still
# calls an empty list illegal is waiting for a leg nobody named, and a repo with
# a leg has a check coming whatever the second line says.
#
# Read inside `## CI` and nowhere else, the way every profile fact is read from
# its own section: `Legs:` is that section's word, and a line of the same shape
# under another heading is prose. Both values are matched as the profile spells
# them, lower case: one function reading its own section two ways is the drift
# a second spelling starts.
ship_no_checks_expected() { # <profile-body>
  local ci
  ci=$(ship_section CI <<<"$1")
  grep -Eq '^Legs:[[:space:]]*None\.[[:space:]]*$' <<<"$ci" || return 1
  ship_no_checks_legal "$1"
}
# ship_no_checks_legal <profile-body>: true when the profile's `## CI` block says
# `No-checks legal: yes`, read in that section only like every profile fact.
ship_no_checks_legal() { # <profile-body>
  local ci
  ci=$(ship_section CI <<<"$1")
  grep -Eq '^No-checks legal:[[:space:]]*yes([^[:alnum:]]|$)' <<<"$ci"
}

# ship_profile_legs <profile-body>: the leg names the profile's `Legs:` names
# under `## CI`, one per line, the text before each entry's first colon. An
# entry is a `Legs: <name>: <what>` line, repeated or not, or a line below a
# bare `Legs:`, up to a blank line or the section's next label. `Legs: None.`
# prints nothing; a section with no `Legs:` line fails, which is "unknown", not
# "none". An entry that yields no name (no colon, or nothing before it) fails
# the same way: printed as nothing it would read as `Legs: None.`, and a red
# check no leg names would then pass as no-checks.
ship_profile_legs() { # <profile-body>
  ship_section CI <<<"$1" | awk 'function emit(  n) { sub(/^[ \t]+/, ""); n = index($0, ":"); if (n > 1) print substr($0, 1, n - 1); else bad = 1 }
    /^Legs:/ { seen = 1; on = 1; sub(/^Legs:[ \t]*/, ""); sub(/[ \t\r]+$/, "")
               if ($0 != "" && $0 != "None.") emit(); next }
    on && (/^[ \t\r]*$/ || /^(No-checks legal|Push policy):/) { on = 0; next }
    on { sub(/[ \t\r]+$/, ""); emit() }
    END { exit (!seen || bad) }'
}

# ship_sandbox_merge <profile-body>: the `Sandbox merge:` value under `## Cloud
# lane`, one word, empty where the line is absent; a fenced example is not the
# line. `merge` reads `yes` as the profile saying a cloud sandbox may merge;
# absent or any other word is no.
ship_sandbox_merge() { # <profile-body>
  ship_profile_line "Cloud lane" "Sandbox merge" <<<"$1"
}

# ship_skip_label <profile-body>: the `Skip label:` value under `## Cloud lane`,
# the label `select` passes over in a cloud sandbox, kept whole since a label
# name can hold spaces, less the backticks an author may wrap it in; empty where
# the line is absent or `None.`.
ship_skip_label() { # <profile-body>
  local label
  label=$(ship_profile_line "Cloud lane" "Skip label" <<<"$1" | tr -d '`')
  [ "$label" = None. ] || printf '%s\n' "$label"
}

# ship_merge_handoff <profile-body>: succeeds where this run cannot merge from
# where it runs, printing two lines, the stop reason and its remedy: a cloud
# sandbox whose profile has no `Sandbox merge: yes`, or a Codex run. `merge`
# refuses with them, and `gate summary` answers them first, so nobody is asked
# for a merge word that cannot land.
ship_merge_handoff() { # <profile-body>
  if ship_cloud_sandbox && [ "$(ship_sandbox_merge "$1")" != yes ]; then
    printf '%s\n' "cloud-sandbox: $SHIP_CLOUD_SANDBOX_MARKER and the profile's Cloud lane has no 'Sandbox merge: yes'; this lane does not merge" \
      "post the summary and stop: a human merges"
  elif ! ship_runtime_merges; then
    printf '%s\n' "codex-runtime: a Codex run stops at the merge gate; this runtime does not merge" \
      "post the summary and stop: a human, or a Claude Code session the owner hands the PR to, merges"
  else return 1; fi
}

# ship_disposable_patterns <profile-body>: the `Disposable:` patterns under
# `## Worktree`, trimmed, one per line; nothing where the line is absent or
# `None.`. ship_disposable_refused <pattern> succeeds for a pattern `cleanup`
# cannot apply: empty, a leading `!` or `/`, an inner `/` in a pattern not
# ending in `/`, or a nested `dir/name/` with an empty, `.` or `..` segment,
# which no path git lists starts with, or with a glob character, which cleanup
# would read literally where the author meant a glob. Preflight and cleanup
# both refuse through it (#1624),
# so a profile cleanup would refuse after the merge stops the run before it.
ship_disposable_patterns() { # <profile-body>
  local line p; local -a disp=()
  line=$(ship_profile_line Worktree Disposable <<<"$1")
  [ "$line" = None. ] || IFS=',' read -r -a disp <<<"$line"
  for p in ${disp[@]+"${disp[@]}"}; do
    p="${p#"${p%%[![:space:]]*}"}"; printf '%s\n' "${p%"${p##*[![:space:]]}"}"
  done
}
ship_disposable_refused() { # <pattern>
  case $1 in
    ''|'!'*|/*) return 0 ;;
    */*/) case /$1 in *//*|*/./*|*/../*|*[\*\?\[]*) return 0 ;; esac ;;
    */) ;;
    */*) return 0 ;;
  esac
  return 1
}

# ship_legs_json <profile-body>: the legs the profile names as a JSON array, or
# `null` where it names none to read (no profile, or no `Legs:` line), which
# leaves every check a leg.
ship_legs_json() { # <profile-body>
  local names
  if [ -n "$1" ] && names=$(ship_profile_legs "$1"); then jq -Rn '[inputs | select(. != "")]' <<<"$names"
  else printf 'null\n'; fi
}

# ship_unsettled_checks <checks-json> <profile-body>: why the head's checks do
# not admit a merge, one `<check>: <state>` line each, nothing when they do:
# SHIP_LEGS's `unsettled`, a leg with no check `missing` unless `No-checks
# legal: yes`, and a profile with no legs to read grading every check. A check
# that is not `success` is its own state: `pending` is queued or running,
# `failure` includes a cancelled run no newer run of that check replaced (the
# adapter's `host_pr_checks` decides that).
ship_unsettled_checks() { # <checks-json> <profile-body>
  local legs legal=false
  legs=$(ship_legs_json "$2") || return 2
  [ -n "$2" ] && ship_no_checks_legal "$2" && legal=true
  jq -r --argjson legs "$legs" --argjson legal "$legal" "$SHIP_LEGS"'unsettled($legs; $legal)[]' <<<"$1"
}

# ship_ci_answer <checks-json> <profile-body> <head>: the checks read just now,
# in the shape `ci-wait` answers and `run-file gate clean` grades: `status`
# `checks-failed` for a red leg, `pending` while a leg check runs or a leg has no
# check the profile does not excuse, `green` with a leg check and all of them
# passing, else `no-checks`. `merge` grades a clean admission with it.
ship_ci_answer() { # <checks-json> <profile-body> <head>
  local legs legal=false
  legs=$(ship_legs_json "$2") || return 2
  [ -n "$2" ] && ship_no_checks_legal "$2" && legal=true
  jq -c --argjson legs "$legs" --argjson legal "$legal" --arg h "$3" "$SHIP_LEGS"'
    . as $c | [$c[] | select(isleg($legs))] as $lc
    | (if $legal then [] else $c | missing($legs) end) as $missing
    | {status: (if any($lc[]; .status == "failure") then "checks-failed"
                elif any($lc[]; .status == "pending") or $missing != [] then "pending"
                elif $lc != [] then "green" else "no-checks" end),
       head_sha: $h, checks: $c}' <<<"$1"
}
