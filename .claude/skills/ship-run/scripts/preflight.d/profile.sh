#!/usr/bin/env bash
# preflight: the profile read, its headings, Schema, Host, reviewer and ruleset checks. Sourced by ../preflight.sh, never run.
# shellcheck disable=SC2034,SC2154 # variables the sourcing script sets and reads

# Profile: presence, the fourteen headings in order, the Schema line, and the
# Host cross-check. `ship_profile_path` carries which checkout it is read from,
# and why.
here=$(ship_project_root)
profile=$(ship_profile_path)
ship_skill="$SHIP_SCRIPTS/../SKILL.md"
if [ ! -f "$profile" ]; then
  reasons+=("profile missing: $profile; run /setup-skills")
else
  expected=$'Host\nWorktree\nLocal gate\nCI\nReviewers\nCoding standards\nVerification\nVersioning and changelog\nPR\nPublic surface\nTriage\nDocs sync\nCurrent docs\nCloud lane'
  actual=$(grep -E '^## ' "$profile" | sed 's/^## //; s/ *$//')
  if [ "$actual" != "$expected" ]; then
    detail=$(diff <(printf '%s\n' "$expected") <(printf '%s\n' "$actual") | grep -E '^[<>]' | sed 's/^< /missing or misplaced: /; s/^> /unexpected: /' | paste -sd';')
    reasons+=("profile invalid: headings; $detail")
  fi
  reads=$(ship_frontmatter "$ship_skill" profile-schema)
  schema=$(awk '/^## /{exit} /^Schema: /{print $2; exit}' "$profile")
  case $schema in
    '') reasons+=("profile invalid: no Schema line; run /setup-skills") ;;
    "$reads") ;;
    *) if [ "$schema" -lt "$reads" ] 2>/dev/null; then
         reasons+=("profile invalid: schema $schema, ship expects $reads; run /setup-skills")
       else
         reasons+=("profile invalid: schema $schema, ship $shipv reads $reads; refresh ship")
       fi ;;
  esac
  declared=$(ship_profile_line Host Host "$profile" | tr -d ' `')
  [ "$declared" = "$SHIP_HOST" ] || reasons+=("profile invalid: Host mismatch (profile says '${declared:-nothing}', remote is $SHIP_HOST)")

  # The run-wide counts under `## Reviewers`, above its first `###` block: the
  # phase-4 loop's bound and the minutes a subagent call may run (#1458). Each
  # is optional so a profile without the line keeps running. A value that is
  # not a count is refused rather than read as the default: a typo there would
  # silently change how many rounds or minutes a run spends.
  # reviewers_count <var> <label> <default> <unit> [<max>]: sets <var> to the
  # count, or leaves it null and adds a reason.
  reviewers_count() {
    local line
    line=$(ship_section Reviewers "$profile" | awk -v l="$2:" '/^### / { done = 1 }
      !done && index($0, l) == 1 { v = substr($0, length(l) + 1); sub(/^[ \t]+/, "", v); sub(/[ \t\r]+$/, "", v); print "=" v; done = 1 }')
    if [ -z "$line" ]; then printf -v "$1" '%s' "$3"
    elif [[ ${line#=} =~ ^[1-9][0-9]*$ ]] && { [ -z "${5:-}" ] || { [ "${#line}" -le 4 ] && [ "${line#=}" -le "$5" ]; }; }; then printf -v "$1" '%s' "${line#=}"
    else reasons+=("profile invalid: $2: ${line#=} is not a whole number of $4, 1 or more${5:+ and at most $5}"); fi
  }
  reviewers_count self_review_cap "Self-review cap" 3 rounds
  # At most 119: the background shell call that times it runs 120 minutes at most.
  reviewers_count subagent_limit "Subagent limit" 30 minutes 119

  # The optional cloud-lane merge line, which `merge` reads as yes or no. Any
  # other word is refused rather than read as the default no: a typo there would
  # silently keep a sandbox from merging.
  line=$(ship_sandbox_merge "$(cat "$profile")")
  case $line in
    '' | yes | no) ;;
    *) reasons+=("profile invalid: Sandbox merge: $line is not yes or no") ;;
  esac

  # Who may rule on a merge-gate hold (#1562): the owner alone where the line is
  # absent, or the super agent as well. Any other word is refused rather than
  # read as owner, so a typo cannot silently keep the delegation off.
  line=$(ship_profile_line PR "Merge-gate ruler" "$profile")
  case $line in
    '') merge_gate_ruler='"owner"' ;;
    owner | super-agent) merge_gate_ruler="\"$line\"" ;;
    *) reasons+=("profile invalid: Merge-gate ruler: $line is not owner or super-agent") ;;
  esac

  # The reviewer blocks, through the one parser. Refused here rather than at
  # phase 7 because a run that reaches phase 7 has already spent itself, and
  # because a fallback naming nobody would sit there unfired: the loop would
  # read as healthy while no second reviewer ever ran. A read loop, not
  # mapfile, for the Bash 3.2 reason the composed-skills loop in ../preflight.sh
  # gives.
  rows=$(ship_reviewers "$(cat "$profile")")
  while IFS= read -r reason; do
    [ -z "$reason" ] || reasons+=("$reason")
  done < <(ship_reviewer_reasons "$rows" "$here")

  # The one reviewer fact the host can settle. Every other check above reads the
  # block against itself; this one reads it against the setting that actually
  # drives the loop, because a `Trigger:` the ruleset disagrees with is what let
  # #182 spend nine rounds against `Cap: 3`.
  #
  # Scoped to the Copilot login, because `copilot_code_review` governs that
  # reviewer alone. An unreadable answer warns and continues: preflight refuses a
  # profile that is wrong, and admits one it could not check.
  copilot_row=$(ship_copilot_row "$(host_copilot_login)" "$rows")
  copilot_name=${copilot_row%%	*}
  copilot_trigger=${copilot_row#*	}
  review_on_push=""
  if [ -n "$copilot_trigger" ]; then
    if review_on_push=$(host_copilot_review_on_push); then
      reason=$(ship_copilot_trigger_reason "$copilot_name" "$copilot_trigger" "$review_on_push")
      [ -z "$reason" ] || reasons+=("$reason")
    else
      echo "warning: could not read the copilot_code_review ruleset; $copilot_name Trigger: $copilot_trigger is unchecked" >&2
    fi
  fi
  reviewers=$(jq -c --arg n "$copilot_name" --arg r "$review_on_push" \
    'map({name, review_on_push: (if .name == $n and ($r == "true" or $r == "false") then ($r == "true") else null end)})' <<<"$rows")
fi
