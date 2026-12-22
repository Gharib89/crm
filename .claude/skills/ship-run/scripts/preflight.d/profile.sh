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

  # The run-wide counts under `## Reviewers`: the phase-4 loop's bound and the
  # minutes a subagent call may run (#1458). A value that is not a count, or a
  # profile that cannot be read, stops the run here, its field null.
  # reviewers_count <var> <label>: sets <var> to the count, or leaves it null
  # and adds a reason.
  reviewers_count() {
    local answer
    if answer=$(ship_reviewers_count "$2" "$profile"); then printf -v "$1" '%s' "$answer"
    else reasons+=("profile invalid: $2: $answer"); fi
  }
  reviewers_count self_review_cap "Self-review cap"
  reviewers_count subagent_limit "Subagent limit"

  # The optional cloud-lane merge line, which `merge` reads as yes or no. Any
  # other word is refused rather than read as the default no: a typo there would
  # silently keep a sandbox from merging.
  line=$(ship_sandbox_merge "$(cat "$profile")")
  case $line in
    '' | yes | no) ;;
    *) reasons+=("profile invalid: Sandbox merge: $line is not yes or no") ;;
  esac

  # The `Disposable:` patterns `cleanup` refuses (#1624): refused here, before
  # the merge, rather than as a kept worktree after it.
  while IFS= read -r line; do
    if ship_disposable_refused "$line"; then
      reasons+=("profile invalid: Disposable pattern '$line'; write a directory name/ or dir/name/, or a basename glob")
    fi
  done < <(ship_disposable_patterns "$(cat "$profile")")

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
  # A reviewer a comment triggers refuses an account it is not connected to, and
  # the host's recent comments already hold that refusal: one read, no request.
  # No evidence, or a host that cannot answer, warns of nothing.
  if [ "$(jq -r '[.[] | select(.unserved_reply != null)] | length' <<<"$rows" 2>/dev/null)" -gt 0 ] 2>/dev/null \
     && recent=$(host_repo_recent_comments); then
    while IFS= read -r row; do
      needle=$(ship_reviewer_unserved "$recent" "$row" "$me")
      [ -z "$needle" ] || reviewer_warnings+=("$(jq -r --arg me "$me" --arg n "$needle" \
        '"\(.name): unserved for \($me), the reply to its latest request was the refusal \"\($n)\"; the round is skipped"' <<<"$row")")
    done < <(jq -c '.[] | select(.unserved_reply != null)' <<<"$rows")
  fi
  reviewers=$(jq -c --arg n "$copilot_name" --arg r "$review_on_push" \
    'map({name, review_on_push: (if .name == $n and ($r == "true" or $r == "false") then ($r == "true") else null end)})' <<<"$rows")
fi
