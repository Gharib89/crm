#!/usr/bin/env bash
# audit-ledger: the recipe verb, running the profile's audit isolation recipe.
# Sourced by ../audit-ledger.sh, never run.
# shellcheck disable=SC2034,SC2154 # variables the sourcing script sets and reads

recipe_run() {
  [ "$(jq '.before != null' <<<"$ledger")" = true ] || ship_fail "no before snapshot: run \`audit-ledger before\` first, so the next snapshot tells what the recipe started"
  [ "$(jq '.isolated == true' <<<"$ledger")" = false ] || ship_fail "the isolation recipe already ran for this audit: a second run would create a second database"
  profile=$wt/$SHIP_PROFILE_REL
  [ -f "$profile" ] || ship_fail "no profile at $profile"
  recipe=$(ship_profile_line Worktree "Audit isolation" "$profile") || ship_tooling "cannot read $profile"
  case $recipe in ''|None.) jq -cn '{recipe: null, added: []}'; return ;; esac
  ! why=$(bad_exe "$recipe") || ship_fail "Audit isolation: $why"
  log=$(mktemp) || ship_tooling "cannot create a temp file"  # mktemp-checked: the EXIT trap in ../audit-ledger.sh removes $log
  out=$( cd "$wt" && "./$recipe" 2>"$log" ) \
    || ship_fail "the audit isolation recipe $recipe failed: $(printf '%s\n' "$out" | cat - "$log" | tail -n 5 | tr '\n' ' ')"
  ledger=$(jq -c '.isolated = true' <<<"$ledger")
  add_new "$(items "$out" isolation isolation "isolation recipe")"
  jq -cn --arg r "$recipe" --argjson a "$added" '{recipe: $r, added: $a}'
}
