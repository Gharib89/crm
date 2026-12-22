#!/usr/bin/env bash
# Run-file mechanic: the retract verb. Sourced by ../run-file.sh, never run.
# shellcheck disable=SC2154,SC2034 # shares the globals of run-file.sh (file, usage, verb)
#
#   run-file retract criterion <n> <reason> <where>
#   run-file retract ran <name> <reason> <where>
#
# Withdraws a run's own mistaken write on the record (#1633). `note Criteria`
# also writes `Added: <n>` under `## Criteria`, marking an entry a run added.
# `retract criterion` appends `Retracted: <n>: <reason>` under `## Criteria`,
# keeping the entry and the reason on record, and `close 5`, `gate summary` and
# `gate clean` then read the criterion as owed no `Criterion <n>:` line and
# never unmet. `retract ran` renames the latest `Ran: <name> at <sha>` line to
# `Ran-retracted: <name> at <sha>: <reason>`, so the head `close 3` takes comes
# from the latest `Ran:` line left, or the checkout's HEAD with none. Refused
# (exit 1, the reason on stderr, the record as it was): a criterion
# with no `Added:` marker, so one `init --criteria` wrote from the issue, which
# bounds the diff, or one a record from before retract holds; a target that
# does not exist; one already retracted.
#
# stdout: {run_file, retracted: "criterion", criterion, reason} or
#   {run_file, retracted: "ran", name, head, reason}

[ $# -ge 3 ] || ship_tooling "$usage"
kind=$1 target=$2 reason=$3
case $kind in criterion | ran) ;; *) ship_tooling "$usage" ;; esac
case $target in '') ship_tooling "$usage" ;; esac
case $reason in '' | -* | '#'* | *$'\n'*) ship_tooling "$usage" ;; esac
shift 3
parse_file "$@"
no_extra
lines=$(ship_unfenced_lines "$file") || ship_tooling "cannot read Run file evidence at $file"
if [ "$kind" = criterion ]; then
  [[ $target =~ ^[1-9][0-9]*$ ]] || ship_tooling "$usage"
  crit=$(ship_section Criteria <<<"$lines")
  grep -Eq "^- $target: " <<<"$crit" || ship_fail "no criterion $target in ## Criteria to retract"
  grep -Eq "^Retracted: $target: " <<<"$crit" && ship_fail "criterion $target is already retracted"
  grep -Fxq "Added: $target" <<<"$crit" \
    || ship_fail "criterion $target has no Added: marker: it came from the issue (init --criteria), which bounds the diff, or from a record written before retract. Only a criterion run-file note added can be retracted"
  append_to_section "## Criteria" "Retracted: $target: $reason"
  jq -cn --arg f "$file" --argjson n "$target" --arg r "$reason" '{run_file: $f, retracted: "criterion", criterion: $n, reason: $r}'
else
  # The latest `Ran: <name> at <sha>` line not yet retracted: a retracted one
  # opens on `Ran-retracted:`, which neither `close 3` nor this verb reads.
  sha=$(ran_sha "$target")
  [ -n "$sha" ] || ship_fail "no Ran line for $target to retract"
  ln=$(ran_line "$target"); at=$(sed -n "${ln}p" "$file")
  write_line "$ln" "${at/Ran: /Ran-retracted: }: $reason"
  jq -cn --arg f "$file" --arg nm "$target" --arg h "$sha" --arg r "$reason" '{run_file: $f, retracted: "ran", name: $nm, head: $h, reason: $r}'
fi
