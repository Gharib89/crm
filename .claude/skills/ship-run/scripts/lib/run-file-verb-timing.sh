#!/usr/bin/env bash
# Run-file mechanic: the timing verb. Sourced by ../run-file.sh, never run.
# shellcheck disable=SC2154 # shares the globals of run-file.sh (file)
#
#   run-file timing <where>
#
# Its answer is under `timing:` in run-file.sh's header.

parse_file "$@"
no_extra
# The saved ci-wait window, in whole minutes since the epoch, or nothing.
ciw=$(jq -r '(.settled_at | fromdateiso8601) as $e | "\((($e - .waited_s) / 60) | floor) \(($e / 60) | floor)"' \
  "$(dirname "$file")/ci-wait.json" 2>/dev/null) || ciw=""
# Every range on every phase line, in minutes. A `+1d` close crossed midnight
# UTC, so it carries the day; an aggregate whose end lands before its start
# crossed one too. Times are read by splitting on the arrow rather than by
# offset, because it is one character to gawk and three bytes to mawk.
awk -v ciw="$ciw" '
  function mins(t,   hm) { split(t, hm, ":"); return hm[1] * 60 + hm[2] }
  function agg(a, b) { return (b < a) ? b + 1440 - a : b - a }
  # A stamp has no date, so a range is laid on the day the wait settled and
  # on the day before, for one that crossed midnight.
  function overlap(a, b,   w, day, d, lo, hi, sum) {
    split(ciw, w, " "); day = int(w[2] / 1440) * 1440
    for (d = day - 1440; d <= day; d += 1440) {
      lo = (w[1] > d + a) ? w[1] : d + a; hi = (w[2] < d + b) ? w[2] : d + b
      if (hi > lo) sum += hi - lo
    }
    return sum + 0
  }
  /^- \[.\] [0-9][0-9]* · / {
    p = substr($0, 7); sub(/ .*/, "", p)
    if (p in seen) next          # one phase, one line: the first, as a flip reads it
    seen[p] = 1
    s = $0
    skipped = (s ~ / skipped \(.*\)$/)
    sub(/ in_progress \([0-9][0-9]:[0-9][0-9]→\)$/, "", s)
    sub(/ skipped \(.*\)$/, "", s)
    total = 0; found = 0
    # Only the trailing run of ranges is a stamp. A range-shaped substring
    # inside the item text (a profile tail, a reason) is wording, not time,
    # so the scan anchors at the end of the line and stops at the first
    # thing that is not a range.
    while (match(s, / \([0-9][0-9]:[0-9][0-9]→[0-9][0-9]:[0-9][0-9](\+1d)?\)$/)) {
      r = substr(s, RSTART, RLENGTH)
      s = substr(s, 1, RSTART - 1)
      split(r, part, "→")
      st = part[1]; sub(/^ \(/, "", st)
      en = part[2]; day = (en ~ /\+1d/) ? 1440 : 0
      sub(/\+1d/, "", en); sub(/\)$/, "", en)
      total += mins(en) + day - mins(st)
      if (p == 7 && ciw != "") ov += overlap(mins(st), mins(en) + day)
      if (!found) { last[p] = mins(en) + day; found = 1 }
      first[p] = mins(st)        # the scan runs right to left, so this ends leftmost
    }
    phase[p] = skipped ? "skipped" : (found ? total : "unverified")
  }
  END {
    for (p in seen) printf "phase\t%s\t%s\n", p, phase[p]
    stp = (0 in first && 6 in last) ? agg(first[0], last[6]) : "unverified"
    ptg = (6 in last && 8 in last) ? agg(last[6], last[8]) : "unverified"
    printf "agg\tstart_to_pr\t%s\n", stp
    printf "agg\tpr_to_gate\t%s\n", ptg
    printf "agg\tci_overlap\t%s\n", (phase[7] == "skipped") ? "skipped" : (7 in last && ciw != "") ? ov + 0 : "unverified"
  }
' "$file" | jq -cRs --arg f "$file" '
  def num: if . == "unverified" or . == "skipped" then . else tonumber end;
  def m: if . == "unverified" or . == "skipped" then . else tostring + "m" end;
  [split("\n")[] | select(. != "") | split("\t")] as $rows
  | ($rows | map(select(.[0] == "phase") | {(.[1]): (.[2] | num)}) | add // {}) as $phases
  | ($rows | map(select(.[0] == "agg") | {(.[1]): (.[2] | num)}) | add) as $agg
  | {run_file: $f, start_to_pr: $agg.start_to_pr, pr_to_gate: $agg.pr_to_gate, phases: $phases, ci_overlap: $agg.ci_overlap,
     row: ("start→PR \($agg.start_to_pr | m) · PR→gate \($agg.pr_to_gate | m) · per phase: "
           + ([range(0; 9) | "\(.) \($phases[tostring] // "unverified")"] | join(" · "))
           + " · last CI wait during review \($agg.ci_overlap | m)")}'
