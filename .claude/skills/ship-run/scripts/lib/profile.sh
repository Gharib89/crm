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
# `pending` while a leg check runs or a leg has no check the profile does not
# excuse, `checks-failed` for a red leg, `green` with a leg check and all of
# them passing, else `no-checks`. `merge` grades a clean admission with it.
ship_ci_answer() { # <checks-json> <profile-body> <head>
  local legs legal=false
  legs=$(ship_legs_json "$2") || return 2
  [ -n "$2" ] && ship_no_checks_legal "$2" && legal=true
  jq -c --argjson legs "$legs" --argjson legal "$legal" --arg h "$3" "$SHIP_LEGS"'
    . as $c | [$c[] | select(isleg($legs))] as $lc
    | (if $legal then [] else $c | missing($legs) end) as $missing
    | {status: (if any($lc[]; .status == "pending") or $missing != [] then "pending"
                elif any($lc[]; .status != "success") then "checks-failed"
                elif $lc != [] then "green" else "no-checks" end),
       head_sha: $h, checks: $c}' <<<"$1"
}
