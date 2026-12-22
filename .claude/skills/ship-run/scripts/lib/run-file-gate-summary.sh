#!/usr/bin/env bash
# Run-file mechanic: the merge-gate summary. Sourced by run-file-verbs-gate.sh for
# `gate summary` alone, after ../run-file.sh has sourced gate_clean; never run.
# shellcheck disable=SC2154 # shares the globals of run-file.sh (file, head)
#
#   run-file gate summary <pr> <where>
#
# `gate clean`'s evaluation of the head `read-pr <pr>` returns and the
# `ci-wait.json` `ci-wait --save` wrote beside the Run file. The merge summary's
# `Unmet criteria` and `Clean gate held by` lines are its two `_line` fields, the
# unattended hand-back's last line its `closing_line`.
#
# stdout: {clean, head, held_by[], criteria_recorded, unmet_criteria[],
#   unmet_criteria_line (`unverified: ...` where no `## Criteria` was read),
#   clean_gate_held_by_line, handoff, audit, closing_line}; {error, closing_line}
#   on exit 2. held_by lists every hold; its `_line` reads the local checks one
#   CI cause holds as one entry. handoff is {reason, remedy} on an open PR that
#   `merge` would refuse this run `cloud-sandbox` or `codex-runtime`, else null.
#   audit is null except on an audit's Run file (`ship-audit-pr-<pr>`), where it
#   is the verdict's audit section: {blockers[], weigh[], stays[], blockers_line,
#   weigh_line, stays_line}, from the `## Audit` lines `Blocker:`, `Weigh:` and
#   `Stays:`, each suite flaky at the head added to weigh; a `_line` is `none` on
#   an empty list.
# exit: 0 clean · 1 held · 2 the saved ci-wait answer, the head or the main
#   checkout's ship profile cannot be read, the error naming the step to run

# The merge-gate summary's two gate-derived lines, from the clean gate's own
# evaluation of the PR's head: the final `ci-wait` JSON the run saved beside the
# Run file, and the head `read-pr` returns. Neither is the caller's to supply,
# so the summary cannot claim what the gate never read (#894). `closing_line` is
# the unattended hand-back's last line, which follows `clean` so a held gate is
# never posted as ready (#1483); an exit 2 still prints it, beside the error.
summary_unavailable() { # <msg>: ship_tooling's exit-2 shape, with the unavailable closing line
  jq -cn --arg e "$1" '{error: $e, closing_line: "Not ready: the gate could not read its evidence (the error above); a run re-reads it before anyone merges."}'
  printf '%s\n' "$1" >&2; exit 2
}
# An audit run's verdict section (#1604), null on any other run: what the
# owner reads before saying "merge". Its lists come from the `## Audit` lines
# `Blocker:`, `Weigh:` and `Stays:`, plus each suite whose last line is flaky
# at the head, which the merge carries; each renders as a `_line`, `none` when
# empty. The audit is known by its Run file's directory, `ship-audit-pr-<pr>`.
gate_summary_audit() { # <unfenced Run file lines>, with head set
  [[ $(basename "$(dirname "$file")") =~ ^ship-audit-pr-[1-9][0-9]*$ ]] || { echo null; return 0; }
  { ship_section Audit <<<"$1"; echo '#--suites'; ship_section Verification <<<"$1"; } | jq -Rn --arg head "$head" '
    [inputs | sub("[ \t\r]+$"; "")] | (index("#--suites") // length) as $cut
    | .[:$cut] as $audit | .[$cut + 1:] as $verif
    | '"$SHIP_SUITES"'
      def tagged($t): [$audit[] | select(startswith($t + ": ")) | ltrimstr($t + ": ")];
      def line: if . == [] then "none" else join("; ") end;
      ([$verif[] | select(startswith("Suite: ")) | ltrimstr("Suite: ")] | suites_last
       | map(select(.w == "flaky" and at_head($head))) | map("suite " + .t)) as $flaky
    | {blockers: tagged("Blocker"), weigh: (tagged("Weigh") + $flaky), stays: tagged("Stays")}
    | . + {blockers_line: (.blockers | line), weigh_line: (.weigh | line), stays_line: (.stays | line)}'
}
gate_summary() { # gate_summary <pr>, with file already parsed
  local pr=$1 ci_file pull answer rc lines entries audit recorded=false main profile handoff
  ci_file="$(dirname "$file")/ci-wait.json"
  # Exit 2, not the exit 1 of a held gate: a read that failed is no verdict.
  [ -f "$ci_file" ] || summary_unavailable "no saved ci-wait answer at $ci_file: run \`ci-wait $pr --save <issue|slug>\`, then re-run"
  pull=$("$SHIP_SCRIPTS/read-pr.sh" "$pr" 2>/dev/null) && head=$(jq -r '.head_sha // empty' <<<"$pull" 2>/dev/null) && [ -n "$head" ] \
    || summary_unavailable "cannot read the head of PR $pr: run \`read-pr $pr\` and fix what it reports, then re-run"
  answer=$(gate_clean "$ci_file" 2>/dev/null)
  rc=$?
  [ "$rc" -le 1 ] || summary_unavailable "$(jq -r '.error // "cannot evaluate clean gate evidence"' <<<"$answer")"
  # The same unfenced Run file text the gate read: a fenced example is no entry.
  lines=$(ship_unfenced_lines "$file") || summary_unavailable "cannot read Run file evidence at $file"
  # With no `## Criteria` the gate read none, so "none" would be a claim it never
  # checked: the line says so (a numbered issue's criteria also hold the gate).
  criteria_recorded "$lines" && recorded=true
  # Each entry's text, so an unmet criterion reads as the requirement a human is
  # asked to waive and not only its number.
  entries=$(ship_section Criteria <<<"$lines" | jq -Rn '[inputs | sub("[ \\t\\r]+$"; "") | select(test("^- [1-9][0-9]*: "))
      | {key: (sub("^- "; "") | sub(":.*"; "")), value: sub("^- [1-9][0-9]*: "; "")}] | from_entries') \
    || summary_unavailable "cannot read the criteria entries"
  audit=$(gate_summary_audit "$lines") || summary_unavailable "cannot read the audit entries"
  # Named before anyone is asked for a merge word, from the main checkout's
  # profile, as `merge` reads it. Only an open PR is handed off: `merge` finishes
  # the steps after a merged one from any runtime, and refuses a closed one first.
  handoff=""
  if [ "$(jq -r .state <<<"$pull")" = open ]; then
    main=$(ship_main_checkout) && profile=$(cat "$main/$SHIP_PROFILE_REL") \
      || summary_unavailable "cannot read the ship profile in the main checkout"
    handoff=$(ship_merge_handoff "$profile") || handoff=""
  fi
  jq -c --arg handoff "$handoff" --arg head "$head" --argjson recorded "$recorded" --argjson entries "$entries" --argjson audit "$audit" "$SHIP_HELD_LINE"'
    ([.held_by[] | select(startswith("criterion "))
      | capture("^criterion (?<n>[0-9]+): (?<rest>.*)$") | "criterion " + .n + " (" + ($entries[.n] // "?") + "): " + .rest]) as $unmet
    | {clean, head: $head, held_by,
       criteria_recorded: $recorded,
       unmet_criteria: $unmet,
       unmet_criteria_line: (if $unmet != [] then ($unmet | join("; "))
         elif $recorded then "none"
         else "unverified: the Run file has no ## Criteria, so the gate read none" end),
       clean_gate_held_by_line: (if .clean then "none" else (.held_by | held_line) end),
       handoff: (if $handoff == "" then null else $handoff | split("\n") | {reason: .[0], remedy: .[1]} end),
       audit: $audit,
       # A hold on the merge policy alone leaves the evidence clean: the
       # human who merges is what that policy asks for.
       closing_line: (if .clean or all(.held_by[]; startswith("merge policy: ")) then "Ready to merge: a human merges from the PR."
         else "Not ready: the clean gate holds; settle or waive each item under Clean gate held by, then merge." end)}' <<<"$answer"
  # What `gate clean` writes for a held gate: the reasons, on stderr.
  [ "$rc" -eq 0 ] || jq -r '.held_by[]' <<<"$answer" | tail -n 40 >&2
  return "$rc"
}
