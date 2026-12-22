#!/usr/bin/env bash
# Run-file mechanic: the tasks and summary verbs. Sourced by ../run-file.sh, never run.
# shellcheck disable=SC2154,SC2034 # shares the globals of run-file.sh (file, verb, usage)
#
#   run-file tasks <where>
#   run-file summary <where>
#
# The record's two displays, read from it and never from the run's memory
# (#1657). Both write nothing and reach no host.
#
# `tasks` is the ten checklist rows as the harness tasks that show them: `item`
# the wording `init` returned, `mirror` the state its last flip returned, and on
# an open phase `read`, the reference that flip named. A record missing a row is
# refused as every flip refuses it. Beside them, `self_review_cap` and
# `subagent_limit` are the counts preflight answered, read again from the
# checkout's ship profile, so a compacted run recovers them from this one call;
# each is null where preflight's is.
#
# `summary` is what the merge summary and the PR body restate from the record,
# each value the text after its tag, tagged lines read anywhere in the file as
# the gates read them, fenced lines left out:
#   grade, lane     the last `Grade:` and `Lane:` word, null with none
#   deviations      `## Deviations log`, one entry per line
#   verification    `## Verification results`, one `<name>: <result>` each, then
#                   `## Verification`: suites, and an audit's noted results
#   self_review     {rounds[], stop}, the last `Stop:` deciding
#   reviewers       [{name, rounds[], stop, local_review[]}], one per name on
#                   the phase 7 row; local_review its `Past-cap:` and
#                   `Docs-only:` lines, the name dropped
#   evidence        the `## Evidence` lines no other field carries and no verb
#                   produced: the findings' dispositions, denied calls,
#                   `Correction:` lines, and a review line no gate reads (off
#                   form, or naming a reviewer not on the phase 7 row)
#   overrides, filed, noted, ship_defects, ship_notes
#                   the `Override:`, `Filed:`, `Noted:`, `Ship-defect:` and
#                   `Ship-note:` lines
#   local_gate      the last gate record, {head, verdict, gates}, or null
#   direct_calls    `## Direct calls`
#   timing          `timing`'s row
# The criteria and what holds the gate are `gate summary`'s, which needs the PR.

parse_file "$@"
no_extra
if [ "$verb" = tasks ]; then
  cap=null limit=null
  if profile=$(ship_profile_path) && [ -f "$profile" ]; then
    cap=$(ship_reviewers_count "Self-review cap" "$profile") || cap=null
    limit=$(ship_reviewers_count "Subagent limit" "$profile") || limit=null
  fi
  rows=""
  for n in 0 1 2 3 4 5 6 7 8 9; do
    take_row "$n"
    mirror=pending rd=""
    if is_open "$line"; then mirror=in_progress rd=$(phase_read "$n"); else case $line in "- [x] "*) mirror=completed ;; esac; fi
    # `item` keeps the ranges a re-open appends after; the task never had them.
    text=$(item "$line" | sed -E 's/( \([0-9]{2}:[0-9]{2}→[0-9]{2}:[0-9]{2}(\+1d)?\))+$//')
    rows+="$n"$'\t'"$mirror"$'\t'"$rd"$'\t'"$text"$'\n'
  done
  printf '%s' "$rows" | jq -cRn --arg f "$file" --argjson cap "$cap" --argjson limit "$limit" \
    '{run_file: $f, self_review_cap: $cap, subagent_limit: $limit, tasks: [inputs | split("\t")
    | {phase: (.[0] | tonumber), item: (.[3:] | join("\t")), mirror: .[1]} + if .[2] == "" then {} else {read: .[2]} end]}'
  exit
fi

lines=$(ship_unfenced_lines "$file") || ship_tooling "cannot read Run file evidence at $file"
take_row 7
gate_record_last "$lines"
case $? in
  0) gate=$(jq -cn --arg h "$rhead" --arg v "$rverdict" --argjson g "${rgates:-null}" '{head: $h, verdict: $v, gates: $g}') ;;
  1) gate=null ;;
  *) ship_fail "the gates on the last gate record in $file are not a JSON object of gate results" ;;
esac
timing=$(source "$SHIP_SCRIPTS/lib/run-file-verb-timing.sh" --file "$file" | jq -r .row) || ship_tooling "cannot read the timing of $file"
jq -cn --arg f "$file" --arg text "$lines" --arg names "$(reviewer_names "$line")" --argjson gate "$gate" --arg timing "$timing" \
  --arg deviations "$(ship_section "Deviations log" <<<"$lines")" --arg verification "$(ship_section "Verification results" <<<"$lines")" \
  --arg suites "$(ship_section Verification <<<"$lines")" --arg round_re "$round_re" --argjson reviewers '[]' \
  --arg section "$(ship_section Evidence <<<"$lines")" --arg calls "$(ship_section "Direct calls" <<<"$lines")" '
  def entries: split("\n") | map(sub("^- "; "") | sub("[ \\t\\r]+$"; "") | select(. != "" and . != "(none yet)"));
  ($text | entries) as $evidence | ["self-review", ($names | entries[])] as $loops
  | '"$SHIP_REVIEW_GRAMMAR"'
    def loop($n): {rounds: rests("Round: " + $n + " ") | map(select(test($round_re))),
      stop: (last_stop($n) | if . == "" then null else . end)};
    def in_loop: . as $l | any($loops[]; . as $n
      | ($l | startswith("Round: \($n) ") and (ltrimstr("Round: \($n) ") | test($round_re)))
        or ($l | startswith("Stop: \($n): "))
        or ($n != "self-review" and ($l | startswith("Past-cap: \($n): ") or startswith("Docs-only: \($n): "))));
    {run_file: $f, grade: (rests("Grade: ") | last), lane: (rests("Lane: ") | last),
     deviations: ($deviations | entries), verification: ($verification + "\n" + $suites | entries),
     self_review: loop("self-review"),
     reviewers: [$names | entries[] | . as $n | {name: $n} + loop($n)
       + {local_review: [("Past-cap", "Docs-only") as $k | rests("\($k): \($n): ")[] | "\($k): " + .]}],
     evidence: [$section | entries[] | select((in_loop or test("^(Criterion [0-9]+|Reverted-fix|Ran|Ran-retracted|Probe|Override|Filed|Noted|Ship-defect|Ship-note|Lane|Grade): ")) | not)],
     overrides: overrides, local_gate: $gate,
     filed: rests("Filed: "), noted: rests("Noted: "),
     ship_defects: rests("Ship-defect: "), ship_notes: rests("Ship-note: "),
     direct_calls: ($calls | entries), timing: $timing}' \
  || ship_tooling "cannot build the summary of $file"
