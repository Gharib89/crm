#!/usr/bin/env bash
# Run-file mechanic: the merge-gate summary. Sourced by run-file-verbs-gate.sh for
# `gate summary` alone, after ../run-file.sh has sourced gate_clean; never run.
# shellcheck disable=SC2154 # shares the globals of run-file.sh (file, head)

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
gate_summary() { # gate_summary <pr>, with file already parsed
  local pr=$1 ci_file pull answer rc lines entries recorded=false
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
  jq -c --arg head "$head" --argjson recorded "$recorded" --argjson entries "$entries" '
    ([.held_by[] | select(startswith("criterion "))
      | capture("^criterion (?<n>[0-9]+): (?<rest>.*)$") | "criterion " + .n + " (" + ($entries[.n] // "?") + "): " + .rest]) as $unmet
    | {clean, head: $head, held_by,
       criteria_recorded: $recorded,
       unmet_criteria: $unmet,
       unmet_criteria_line: (if $unmet != [] then ($unmet | join("; "))
         elif $recorded then "none"
         else "unverified: the Run file has no ## Criteria, so the gate read none" end),
       clean_gate_held_by_line: (if .clean then "none" else (.held_by | join("; ")) end),
       # A hold on the merge policy alone leaves the evidence clean: the
       # human who merges is what that policy asks for.
       closing_line: (if .clean or all(.held_by[]; startswith("merge policy: ")) then "Ready to merge: a human merges from the PR."
         else "Not ready: the clean gate holds; settle or waive each item under Clean gate held by, then merge." end)}' <<<"$answer"
  # What `gate clean` writes for a held gate: the reasons, on stderr.
  [ "$rc" -eq 0 ] || jq -r '.held_by[]' <<<"$answer" | tail -n 40 >&2
  return "$rc"
}
