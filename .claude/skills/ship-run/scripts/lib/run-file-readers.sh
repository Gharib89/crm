#!/usr/bin/env bash
# run-file: readers of Run-file evidence that both the close gates and the
# clean gate apply. Sourced by ../run-file.sh, never run.

# The rest of a `Round: <name> ` line, close 4's self-review and close 7's
# reviewers alike: a positive round number, then the outcome.
round_re='^[1-9][0-9]*: [[:space:]]*[^[:space:]]'

# The reviewers the phase 7 row names, one per line, nothing where it names none.
reviewer_names() { # reviewer_names <phase 7 row>
  local list
  case $1 in *", one bounded pass each"*) ;; *) return 0 ;; esac
  list=${1#*"Reviewers: "}; list=${list%%", one bounded pass each"*}
  case $list in "" | None | None. | none | none.) return 0 ;; esac
  printf '%s\n' "$list" | tr ',' '\n' | sed 's/^[[:space:]]*//; s/[[:space:]]*$//'
}

# The self-review loop, in close 7's vocabulary: a round, then the stop, read
# from the Run file or <text>. Prints what is missing, one line each, nothing
# when the loop is recorded: `close 4` refuses on it and the clean gate holds
# on it. Every round line must be well formed, since no other label starts
# `self-review `; close 7 cannot ask that, its `claude` prefix also reading
# `claude code`'s.
self_review_gaps() { # self_review_gaps [<text>]
  local r ok=false
  while IFS= read -r r; do
    if [[ $r =~ $round_re ]]; then
      ok=true
    else
      ok=false; break
    fi
  done <<EORESTS
$(rests "Round: self-review " "$@")
EORESTS
  [ "$ok" = true ] || echo "no Round line for self-review: add \`Round: self-review <n>: <text>\`, one per self-review round, each in that shape"
  r=$(trim_end "$(rests "Stop: self-review: " "$@" | tail -n 1)")
  case $r in
    "tree unchanged" | cap) ;;
    "cap at "*) [[ ${r#"cap at "} =~ ^[0-9a-f]{7,64}$ ]] ||
      echo "Stop line for self-review has reason '$r', whose head is not a commit sha" ;;
    "") echo "no Stop line for self-review: add \`Stop: self-review: <tree unchanged|cap at <sha>>\`" ;;
    *) echo "Stop line for self-review has reason '$r', which is not one of tree unchanged, cap at <sha>, cap" ;;
  esac
}

# Phase 4 closed, not skipped, with its self-review loop recorded, read from
# <text>: what `close 4` reads, so no lane reaches a clean merge without the
# review. Prints each hold, one line each, nothing when phase 4 is settled.
phase4_held() { # phase4_held <text>
  local p4
  p4=$(phase_row 4 "$1") && p4=${p4#*:}
  case $p4 in
    "") echo "no checklist row" ;;
    *" skipped ("*) echo "skipped" ;;
    "- [x] "*) ;;
    *) echo "not closed" ;;
  esac
  self_review_gaps "$1"
}

# gate_record_last <text>: the last `## Local gate` line of the Run file <text>,
# `- HH:MM <sha> <verdict>[ <gates JSON>]`, into rhead, rverdict and rgates (the
# JSON object, empty where the line has none). The JSON may hold spaces, so it is
# cut by position rather than split into words. 1 with no record, 2 when the
# gates are not an object of string results.
gate_record_last() { # gate_record_last <text>
  local rec
  rhead='' rverdict='' rgates=''
  rec=$(ship_section "Local gate" <<<"$1" | awk '/^- [0-9][0-9]:[0-9][0-9] [0-9a-f]+ [^ ]+( .*)?$/' | tail -n 1)
  [ -n "$rec" ] || return 1
  rec=${rec#- ??:?? }; rhead=${rec%% *}; rec=${rec#"$rhead"}; rec=${rec# }
  rverdict=${rec%% *}; rgates=${rec#"$rverdict"}; rgates=${rgates# }
  [ -z "$rgates" ] || jq -e 'type == "object" and all(.[]; type == "string")' >/dev/null 2>&1 <<<"$rgates" || return 2
}
