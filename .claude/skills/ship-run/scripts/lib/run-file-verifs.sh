#!/usr/bin/env bash
# Run-file mechanic: the phase 3 verification names, results and their settling. Sourced by ../run-file.sh, never run.
# shellcheck disable=SC2154,SC2034 # shares the globals of run-file.sh (file, head, verb, usage)

# --- Phase 3's verifications ---------------------------------------------------
# The names a comma list names, one per line; nothing for `None.`, `None
# applicable` or prose that is not a list of names, so a free-text slot still
# works and simply has no results section to settle.
verif_names() { # verif_names <verifications>
  local names n
  case $1 in "" | "None applicable" | "None." | None | none) return 0 ;; esac
  names=$(printf '%s\n' "$1" | tr ',' '\n' | sed 's/^[[:space:]]*//; s/[[:space:]]*$//')
  while IFS= read -r n; do
    [[ $n =~ ^[A-Za-z0-9][A-Za-z0-9._-]*$ ]] || return 0
  done <<EONAMES
$names
EONAMES
  printf '%s\n' "$names"
}
result_words='pass|fail|deferred-to-ci|unavailable|unexercised|n/a'
# A recorded word, `close 3` stamping it with the head it was recorded on.
result_re="($result_words)( at [0-9a-f]+)?"
# The section's entries, `- <name>: <what>` each. A note after the word may
# itself end in `: pending`, so pending is matched on the whole line.
results_lines() { ship_section "Verification results" "$file" | awk '/^- [^:]+: /'; }
# A name may hold a colon, so an entry is pending when the line ends `: pending`
# with no result word as a field before it (`- name: pass: waiting: pending` is a
# result whose note ends so), not when a colon-free name precedes it.
pending_verifs() {
  results_lines | w="$result_re" awk '
    $0 ~ /: pending$/ && $0 !~ ("^- .*: (" ENVIRON["w"] ")(:|$)") { sub(/^- /, ""); sub(/: pending$/, ""); print }'
}
# An awk test for the results entry of ENVIRON["nm"]: a profile name may hold a
# colon, so the entry is its prefix followed by `pending` or a result word
# (ENVIRON["w"]), which keeps `lint` off `- lint: strict: pending`.
entry_of='index($0, "- " ENVIRON["nm"] ": ") == 1 && substr($0, length(ENVIRON["nm"]) + 5) ~ ("^(pending|" ENVIRON["w"] ")(: |$)")'
# One `--result <name>=<word>[: <note>]`, checked against the names `init`
# recorded, then the checkout profile's Verification headings; sets rname,
# rword, rnote and radd, true for a name only the profile holds.
parse_result() { # parse_result <arg>
  local rest path
  case $1 in *=*) ;; *) ship_tooling "--result takes <name>=<word>[: <note>], word one of ${result_words//|/, }" ;; esac
  rname=${1%%=*}; rest=${1#*=}; rword=${rest%%:*}
  case $rest in *:*) rnote=${rest#*:}; rnote=${rnote# } ;; *) rnote="" ;; esac
  case $rword in
    pass | fail | deferred-to-ci | unavailable | unexercised | n/a) ;;
    *) ship_tooling "--result word '$rword' is not one of ${result_words//|/, }" ;;
  esac
  [ "${rnote%%$'\n'*}" = "$rnote" ] || ship_tooling "a result note is one line"
  radd=false
  results_lines | nm=$rname w="$result_re" awk "$entry_of { f = 1 } END { exit !f }" && return 0
  # `gate clean` judges the profile's headings, not init's list, so a heading
  # the PR adds after init owes a result that only this fallback can record
  # (#621).
  if path=$(ship_profile_path) && [ -r "$path" ] &&
    profile_headings Verification "$(cat "$path")" | nm=$rname awk '$0 == ENVIRON["nm"] { f = 1 } END { exit !f }'; then
    refuse_bad_headings "$rname"; radd=true; return 0
  fi
  ship_tooling "--result names '$rname', which neither the Run file's Verification results nor the profile's Verification headings name"
}
# Every result is checked before any is written, so a bad one leaves the record
# as it was.
check_results() {
  local r
  while IFS= read -r r; do
    [ -n "$r" ] || continue
    parse_result "$r"
  done <<EORESULTS
$results
EORESULTS
}
record_results() {
  local r text at ran
  while IFS= read -r r; do
    [ -n "$r" ] || continue
    parse_result "$r"
    # The head the verification ran at, where `ran` marked it, outranks the head
    # the record is written on; a `--head` is the caller's own word and outranks
    # both (#933).
    at=$head
    if [ -z "$head_given" ]; then
      ran=$(rests "Ran: $rname at " | tail -n 1)
      [[ $ran =~ ^[0-9a-f]{7,64}$ ]] && at=$ran
    fi
    text="$rword at $at"; [ -z "$rnote" ] || text="$text: $rnote"
    if [ "$radd" = true ]; then
      # After the section's last line, or a new section at the end when init
      # named no Verification and so wrote none.
      nm=$rname tx=$text awk "$SHIP_AWK_FENCE$SHIP_AWK_HEADING"'NR == FNR { t = ship_heading($0); if (_inert) next; if (/^## /) f = (t == "Verification results"); if (f && (/^## / || /^- /)) last = FNR; next }
        { print } FNR == last { print "- " ENVIRON["nm"] ": " ENVIRON["tx"] }
        END { if (!last) printf "\n## Verification results\n\n- %s: %s\n", ENVIRON["nm"], ENVIRON["tx"] }' \
        "$file" "$file" > "$file.t.$$"
    else
      nm=$rname tx=$text w="$result_re" awk "$SHIP_AWK_FENCE$SHIP_AWK_HEADING"'{ t = ship_heading($0) } !_inert && /^## / { f = (t == "Verification results") }
        f && !_inert && '"$entry_of"' { print "- " ENVIRON["nm"] ": " ENVIRON["tx"]; next } { print }' \
        "$file" > "$file.t.$$"
    fi && mv "$file.t.$$" "$file" || { rm -f "$file.t.$$"; ship_tooling "cannot write $file"; }
  done <<EORECORD
$results
EORECORD
}
# A skipped phase 3 has no close to take a result, so the skip settles each
# verification still pending as n/a with its reason. The entry is matched as the
# whole `- <name>: pending` line, not by prefix, so a name that begins another
# (`lint` beside `lint: strict`) settles only its own entry.
settle_skipped() { # settle_skipped <reason>
  local pend
  pend=$(pending_verifs) || ship_tooling "cannot read the verification results in $file"
  [ -n "$pend" ] || return 0
  ps=$pend tx="n/a: $1" awk "$SHIP_AWK_FENCE$SHIP_AWK_HEADING"'
    BEGIN { n = split(ENVIRON["ps"], p, "\n"); for (i = 1; i <= n; i++) want["- " p[i] ": pending"] = p[i] }
    { t = ship_heading($0) } !_inert && /^## / { f = (t == "Verification results") }
    f && !_inert && ($0 in want) { print "- " want[$0] ": " ENVIRON["tx"]; next } { print }' \
    "$file" > "$file.t.$$" && mv "$file.t.$$" "$file" || { rm -f "$file.t.$$"; ship_tooling "cannot write $file"; }
}
# Phase 3 closes only once every named verification has a result.
refuse_pending() {
  local pend
  pend=$(pending_verifs | tr '\n' ',' | sed 's/,$//; s/,/, /g')
  [ -z "$pend" ] || ship_fail "phase 3 cannot close with verifications pending: $pend; record each with \`run-file close 3 --result <name>=<$result_words>\`"
}
# Every `###` heading under one `## ` section of a profile, one per line.
profile_headings() { # profile_headings <section> <profile-body>
  ship_section "$1" <<<"$2" | awk '/^### / { h = substr($0, 5); sub(/[ \t\r]+$/, "", h); print h }'
}
# A heading is a name whatever it holds, so profile names skip the name-shape
# test a hand-passed list gets; `=` is the one character `--result` cannot take
# in one, and a result word as a later field is the one shape the pending test
# reads as settled (`- Build: pass: pending`).
refuse_bad_headings() { # refuse_bad_headings <names, one per line>
  local bad
  case $1 in *=*) ship_tooling "a Verification heading cannot carry '=': --result splits the name from the word on it" ;; esac
  bad=$(w="$result_re" awk '$0 ~ (": (" ENVIRON["w"] ")(:|$)") { print; exit }' <<<"$1") ||
    ship_tooling "could not read the Verification headings for result words"
  [ -z "$bad" ] || ship_tooling "a Verification heading cannot carry a result word as a later field: '$bad' would read as a settled result while pending; rename it"
}
join_names() { awk '{ out = out (NR > 1 ? ", " : "") $0 } END { print out }'; }
