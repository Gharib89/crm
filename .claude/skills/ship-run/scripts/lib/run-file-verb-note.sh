#!/usr/bin/env bash
# Run-file mechanic: the note verb. Sourced by ../run-file.sh, never run.
# shellcheck disable=SC2154,SC2034 # shares the globals of run-file.sh (file, usage)
#
#   run-file note <section> <line> [<section> <line>]... <where>
#
# Appends each <line> under `## <section>`, creating the section at the end of
# the file when the record has none: the one way a run writes its `Round:`,
# `Stop:`, `Criterion` and evidence lines, since a heredoc edit of the record
# from a worktree-isolated session is refused (#787). The pairs of one call are
# one write (#1657): they are applied in order to a working copy beside the
# record, renamed over it once every one is valid, so an invalid pair leaves the
# record as it was. A record another call changed meanwhile is refused rather
# than overwritten: that call answered success for the line this rename would drop.
#
# <section> is the heading's name without its `## `, and <line> is one line that
# opens on neither `-` nor `#`, so it is never a flag and never a heading. A
# <line> opening on `Criterion` that is not `Criterion <n>: met: <proof>` or
# `Criterion <n>: not met: <reason>` is refused (exit 1) naming both forms, since
# `gate clean` reads any other as unmet (#853: `met at <sha>:`). A `Past-cap` or
# `Docs-only` line is refused unless in the form close 7 and `gate clean` read,
# its Report file non-empty, and a `Suite` line always. Under
# `Criteria`, a <line> not opening on `Criterion <n>: ` is written `- <n>:
# <line>`, <n> the number after the highest entry, the new criterion a phase-1
# rewrite owes (#863), with `Added: <n>`, the mark `retract criterion` needs.

pairs=()
while [ $# -gt 0 ]; do case $1 in -*) break ;; esac; pairs+=("$1"); shift; done
[ ${#pairs[@]} -ge 2 ] && [ $((${#pairs[@]} % 2)) -eq 0 ] || ship_tooling "$usage"
for word in "${pairs[@]}"; do
  case $word in '' | '#'* | *$'\n'*) ship_tooling "$usage" ;; esac
done
parse_file "$@"
no_extra
record=$file notes='[]'
work=$(mktemp "$record.XXXXXX") || ship_tooling "cannot write beside $record"
trap 'rm -f "$work"' EXIT
file=$work
cp -p -- "$record" "$file" && before=$(cat "$file") || ship_tooling "cannot write beside $record"
# A Criterion line in any other form reads as unmet to `gate clean` (#853).
crit='^Criterion [1-9][0-9]*: (met|not met): .*[^[:space:]]'
# Under `## Criteria` any line but a `Criterion <n>: ` attestation is an entry
# the gate holds, so it takes the number after the highest entry (#863); its
# text may itself open on the word `Criterion`.
attest='^Criterion [1-9][0-9]*: '
for ((i = 0; i < ${#pairs[@]}; i += 2)); do
  sect=${pairs[i]} text=${pairs[i + 1]} added=""
  if [ "$sect" = Criteria ] && ! [[ $text =~ $attest ]]; then
    added=$(ship_section Criteria "$file" | awk '/^- [1-9][0-9]*: / { v = substr($0, 3) + 0; if (v > m) m = v } END { print m + 1 }')
    text="- $added: $text"
  fi
  case $text in
    Criterion*) [[ $text =~ $crit ]] || ship_fail "a Criterion line is \`Criterion <n>: met: <proof>\` or \`Criterion <n>: not met: <reason>\`, the form gate clean reads: $text" ;;
    # A Suite line is a measurement: only `suite`, which ran it, writes one (#1601).
    Suite:*) ship_fail "a Suite line is written by run-file suite, which runs the suite: $text" ;;
    # The local review a run takes past a reviewer's cap, or after a docs-only end
    # before it: a line of its own, so the reviewer's `Round:` lines still read
    # 1..Cap (#880, #1034), naming the review that ran (#1248).
    Past-cap:* | Docs-only:*)
      kind=${text%%:*}
      local_review_ok "$text" || ship_fail "a $kind line is \`$kind: <reviewer>: tree unchanged at <sha>: local review <report file>: <result>\`, its Report file non-empty, the form close 7 and gate clean read: $text" ;;
  esac
  append_to_section "## $sect" "$text"
  # Marks the entry as one a run added, the only kind `retract` withdraws.
  [ -z "$added" ] || append_to_section "## Criteria" "Added: $added"
  notes=$(jq -c --arg s "$sect" --arg l "$text" '. + [{section: $s, line: $l}]' <<<"$notes") || ship_tooling "cannot build note's answer"
done
[ "$(cat "$record")" = "$before" ] || ship_fail "$record changed while this note was checked, so nothing was written: send it again, one run-file call at a time"
mv -- "$work" "$record" || ship_tooling "cannot write $record"
file=$record
jq -c --arg f "$file" '{run_file: $f} + if length == 1 then .[0] else {notes: .} end' <<<"$notes"
