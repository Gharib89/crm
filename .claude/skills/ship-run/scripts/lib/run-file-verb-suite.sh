#!/usr/bin/env bash
# Run-file mechanic: the suite verb. Sourced by ../run-file.sh, never run.
# shellcheck disable=SC2154,SC2034 # shares the globals of run-file.sh (file, head, verb, usage)
#
#   run-file suite <name> <where> -- <command>...
#
# An audit's local suite (an e2e leg CI skips), told flaky from broken (#1601).
# <command> runs as `probe` runs it, and once more when it fails, the failed run
# being the warm-up (a cold bundle, a server). It appends
# one line under `## Verification`: `Suite: <name>: pass at <sha>`, `flaky at
# <sha>: exit <n> then 0: <first run's last line>` or `break at <sha>: exit <n>
# then <m>: <re-run's last line>`, <sha> the HEAD it ran on. `gate clean` holds
# on a name whose last line is a break or is not stamped at the head, since no
# merge carries a suite's pass: an audit re-runs it after any base move.
#
# stdout: {run_file, name, result, exits[], head, last}; result pass, flaky or
#   break, exits each run's status, last the quoted run's last line
# exit: 0 pass or flaky · 1 break · 2 malformed invocation (a name holding ': '
#   or opening on `-`, no command) or no git checkout or commit to run at,
#   writing nothing. `note` refuses a `Suite:` line: only this verb writes one.
command_args suite name "$@"
name=$ref
run_command suite
first=$rc first_last=$last
if [ "$first" -eq 0 ]; then
  result=pass exits=0 line="Suite: $name: pass at $head"
else
  run_command suite
  exits="$first,$rc"
  # A flaky line quotes the failed run, a break line the re-run.
  if [ "$rc" -eq 0 ]; then
    result=flaky last=$first_last line="Suite: $name: flaky at $head: exit $first then 0: $first_last"
  else
    result=break line="Suite: $name: break at $head: exit $first then $rc: $last"
  fi
fi
append_to_section "## Verification" "$line"
jq -cn --arg f "$file" --arg n "$name" --arg r "$result" --argjson x "[$exits]" --arg h "$head" --arg l "$last" \
  '{run_file: $f, name: $n, result: $r, exits: $x, head: $h, last: $l}'
[ "$result" != break ]
