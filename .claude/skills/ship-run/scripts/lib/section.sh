#!/usr/bin/env bash
# Ship library: how a `## ` section of the ship profile or a Run file is read.
# Sourced by ../_lib.sh, never run. Every section reader of either file goes
# through ship_section or ship_profile_line, and every in-place rewrite of a
# Run-file section, or test for one, through SHIP_AWK_HEADING, so a heading one
# of them finds is a heading all of them find: trailing whitespace is ignored,
# and a `## ` line inside a fence is example text, not a heading. A `<details>`
# line is plain text here: that record rule belongs to PR bodies, and a
# Run-file note may quote one.

# SHIP_AWK_HEADING: `ship_heading(line)`, prepended after SHIP_AWK_FENCE and
# called once per line before any other test, returns the text of a `## `
# heading with its trailing whitespace dropped, and "" for any other line. It
# sets `_inert` for the line: 1 for a fence line (opener and closer included),
# which is never a heading and which a reader skips, else 0. A line is a
# heading when `_inert` is 0 and it matches `/^## /`; an empty heading reads
# as "".
# shellcheck disable=SC2016 # awk source, expanded by awk
readonly SHIP_AWK_HEADING='function ship_heading(line,   was, t) {
    was = _fenced; _inert = ship_fence(line) || was
    if (_inert || line !~ /^## /) return ""
    t = substr(line, 4); sub(/[ \t\r]+$/, "", t); return t
  }
'

# ship_section <heading> [<file>]: the lines under `## <heading>` in <file>, or
# stdin without one, up to the next `## ` heading, with fenced lines left out,
# since a fenced example is not part of the section. Prints nothing for an
# absent section; returns nonzero only when <file> cannot be read.
ship_section() { # <heading> [<file>]
  awk -v h="$1" "$SHIP_AWK_FENCE$SHIP_AWK_HEADING"'
    { t = ship_heading($0) } _inert { next } /^## / { on = (t == h); next } on' ${2+"$2"}
}

# ship_profile_line <heading> <label> [<file>]: the value of the first
# `<label>:` line under `## <heading>`, leading and trailing whitespace dropped;
# nothing where the line is absent. Returns nonzero when <file> cannot be read.
# The reader takes the whole section rather than exiting at the match: an early
# exit can end ship_section on SIGPIPE, which pipefail reports as a failed read.
ship_profile_line() { # <heading> <label> [<file>]
  ship_section "$1" ${3+"$3"} | awk -v l="$2:" '!done && index($0, l) == 1 {
    $0 = substr($0, length(l) + 1); sub(/^[ \t]+/, ""); sub(/[ \t\r]+$/, ""); print; done = 1 }'
}

# ship_verifications [<file>]: the `### <name>` blocks under `## Verification`
# in <file>, or stdin, as a JSON array of {name, leg, paths, teardown,
# baselines}: the `Also proven by CI:`, `Paths:`, `Teardown:` and `Baselines:`
# lines, null where absent, tabs flattened to spaces, trailing whitespace
# dropped. A repeated `Teardown:` line adds to the list (`, `); any other
# repeated line, the last wins.
ship_verifications() {
  ship_section Verification "$@" | awk '
    /^### / { sub(/^### /, ""); sub(/[ \t\r]+$/, ""); print "name\t" $0; next }
    /^(Also proven by CI|Paths|Teardown|Baselines): / {
      k = substr($0, 1, index($0, ":") - 1); v = substr($0, index($0, ":") + 2)
      sub(/[ \t\r]+$/, "", v); gsub(/\t/, " ", v)
      print (k == "Paths" ? "paths" : k == "Teardown" ? "teardown" : k == "Baselines" ? "baselines" : "leg") "\t" v
    }' | jq -Rs 'reduce (split("\n")[] | select(. != "") | split("\t") | [.[0], (.[1:] | join("\t"))]) as $r ([];
      if $r[0] == "name" then . + [{name: $r[1], leg: null, paths: null, teardown: null, baselines: null}]
      elif length == 0 then .
      elif $r[0] == "teardown" and .[-1].teardown != null then .[-1].teardown += ", " + $r[1]
      else .[-1][$r[0]] = $r[1] end)'
}

# ship_glob_specs <magic> <line>: a Verification's comma-separated globs
# (`Paths:`, `Baselines:`) as git pathspecs, one `:(<magic>)<glob>` per line,
# each glob trimmed and empty entries skipped. `glob` magic keeps `*` inside one
# directory and lets `**` cross them.
ship_glob_specs() {
  local g; local -a entries
  IFS=, read -r -a entries <<<"$2"
  for g in "${entries[@]}"; do
    g="${g#"${g%%[![:space:]]*}"}"; g="${g%"${g##*[![:space:]]}"}"
    [ -z "$g" ] || printf ':(%s)%s\n' "$1" "$g"
  done
}
