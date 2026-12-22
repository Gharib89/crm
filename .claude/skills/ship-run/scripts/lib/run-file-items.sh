#!/usr/bin/env bash
# Run-file mechanic: the checklist and the item and line helpers. Sourced by ../run-file.sh, never run.
# shellcheck disable=SC2154,SC2034 # shares the globals of run-file.sh (file, head, verb, usage)

# The recovery both refusals of a missing record carry, rather than prose a
# compacted run may no longer hold.
rebuild_hint="rebuild it with \`run-file init <issue> --rebuild [--scratchpad <dir>]\`, re-passing the --tripwires, --verifications, --reviewers, --legs and --criteria the run began with and one --state per phase the transcript accounts for (open for the one that was running, or 3 and 4 both open if they overlapped, no invented range), then log what was lost in the deviations log"

# The ten items, in the fixed wording. Four carry a tail the ship profile
# supplies; the rest are the same in every repo.
checklist() { # checklist <tripwires> <verifications> <reviewers> <legs>
  cat <<ITEMS
0 · Isolate: preflight, read the issue, worktree (or in place) on a fresh branch off the default
1 · Understand: derive success, claim, apply spec precedence
2 · Implement: classify (docs/code/infra), lane keys, TDD per class, tripwires $1
3 · Verify: $2 scoped to what changed
4 · Docs-sync + self-review: sync docs first, then \`code-review\` on the diff, auto-triage
5 · Local gate: base-fresh, then the repo's gate, all green
6 · Open PR: non-draft, Conventional-Commit title, Closes, reflect on the issue
7 · Reviewers: $3, one bounded pass each
8 · CI: resolve any conflict, land $4 green
9 · Merge gate: summary, default human approval or clean opt-in (unattended: summary as PR comment, return)
ITEMS
}

# One phase, one line: the first line carrying that number, so a flip and
# `timing` always mean the same line even where the design and plan below the
# checklist carry a line of the same shape.
phase_row()  { # phase_row <n> [<text>]: reads the Run file, or <text> where given
  { if [ $# -gt 1 ]; then printf '%s\n' "$2"; else cat "$file"; fi; } | grep -n "^- \[.\] $1 · " | head -1
}
# The item text: the line without its marker and without the suffixes a flip
# owns. Ranges stay, because a re-open appends its own after them.
item()       { printf '%s' "$1" | sed 's/^- \[.\] //; s/ in_progress ([0-9][0-9]:[0-9][0-9]→)$//; s/ skipped (.*)$//'; }
# The clock is numeric wherever the mechanic writes it, so it is numeric
# wherever the mechanic reads it back: `??` would let prose cross the boundary.
is_open()    { case $1 in *" in_progress ("[0-9][0-9]:[0-9][0-9]"→)") return 0 ;; esac; return 1; }
# The mechanic owns the state shapes, so it owns what may sit beside them: a
# profile tail carrying one would be read as state by `timing`, by `ran` and by
# `open_phase`, and phase 2's tail sits at the end of its line. Refusing it here
# is the one place the boundary between wording and state can be made
# unambiguous.
# A reason is free text the profile does not supply, and `render` wraps it: a
# reason that closes the wrapper early leaves the line ending in a state shape
# the mechanic reads back, which is enough to report a skipped phase as open.
# The rendered line is what the file holds, so the rendered line is what is
# checked.
reject_written_state() { # reject_written_state <rendered line>
  [ "${1%%$'\n'*}" = "$1" ] \
    || ship_tooling "a phase is one line: that reason carries a newline; reword it"
  grep -Eq '\([0-9]{2}:[0-9]{2}→([0-9]{2}:[0-9]{2}(\+1d)?)?\)$' <<<"$1"
  case $? in
    0) ship_tooling "that reason leaves the phase line ending in one of the Run file's own state shapes; reword it" ;;
    1) ;;
    *) ship_tooling "cannot check that reason for the Run file's own state shapes: grep failed" ;;
  esac
}
reject_stamp_tail() { # reject_stamp_tail <flag> <value>
  grep -Eq '\([0-9]{2}:[0-9]{2}→[0-9]{2}:[0-9]{2}(\+1d)?\)|in_progress \([0-9]{2}:[0-9]{2}→\)| skipped \(' <<<"$2"
  case $? in
    0) ship_tooling "$1 cannot carry the Run file's own state shapes ((HH:MM→HH:MM), in_progress (HH:MM→), skipped (<reason>)): a phase line reads them as state" ;;
    1) ;;
    *) ship_tooling "cannot check $1 for the Run file's own state shapes: grep failed" ;;
  esac
}
# One phase, one line here too: a line of the checklist's shape copied into the
# design and plan would otherwise report a phase that is not open. Every open
# phase, one per line: the run holds one, or two during the 3/4 overlap.
open_phases() {
  awk '/^- \[.\] [0-9][0-9]* · / {
         p = substr($0, 7); sub(/ .*/, "", p)
         if (p in seen) next
         seen[p] = 1
         if ($0 ~ / in_progress \([0-9][0-9]:[0-9][0-9]→\)$/) print p
       }' "$file"
}
# Every phase below <n> whose row is not `[x]`, lowest first: closed, rebuilt
# `done` and skipped all tick it, so every phase that ran or was skipped passes.
# Only the first row per phase counts, as in `open_phases`. An open phase is not a gap:
# it is running, and the callers that let one stand while <n> opens (the 3/4
# overlap, `next`, which closes it) have already decided that.
unflipped() { # unflipped <n>
  awk -v n="$1" '/^- \[.\] [0-9][0-9]* · / {
         p = substr($0, 7); sub(/ .*/, "", p)
         if (p in seen) next
         seen[p] = 1
         if ($0 ~ / in_progress \([0-9][0-9]:[0-9][0-9]→\)$/) next
         if (p + 0 < n + 0 && $0 !~ /^- \[x\] /) print p
       }' "$file"
}
# The refusal for a phase opened over an earlier one never flipped: that one
# stays unticked and `unverified` on the Timing item for a phase that may have
# run. For a phase that ran, the recovery is open-then-close: `close` needs it
# open, and `skip` would record it as not run. A phase that did not run is
# skipped.
# <verb> is the recovery flip: `open`, or `next` where another phase is open and
# `open` over it would be refused. The retry is `open` either way: once the gap
# is closed no phase is open, and `next` would act as `open`.
refuse_gap() { # refuse_gap <verb> <gaps, one per line> <n>
  local gap=${2%%$'\n'*} also=''
  [ "$gap" = "$2" ] || also=" Also passed over: $(printf '%s' "${2#*$'\n'}" | paste -sd, - | sed 's/,/, /g')."
  ship_fail "phase $gap is neither closed nor skipped. If it ran: \`run-file $1 $gap\`, \`run-file close $gap\`, then note in the deviations log that its stamp is the recovery time, so its minutes and any start→PR or PR→gate figure it bounds reflect the recovery, plus when it really ran if the transcript holds that. If it did not run: \`run-file skip $gap <reason>\`. Then retry \`run-file open $3\`, which names the next such phase if any.$also"
}

# Every line the mechanic writes is rendered here, so the flips and `init`'s
# rebuild cannot drift into two spellings of the same state.
render() { # render open|closed|rangeless|skipped <item> [<stamp>]
  case $1 in
    open)      printf -- '- [ ] %s in_progress (%s→)' "$2" "$3" ;;
    closed)    printf -- '- [x] %s (%s)' "$2" "$3" ;;
    rangeless) printf -- '- [x] %s' "$2" ;;
    skipped)   printf -- '- [x] %s skipped (%s)' "$2" "$3" ;;
  esac
}
write_line() { # write_line <lineno> <replacement>
  repl=$2 awk -v ln="$1" 'NR == ln { print ENVIRON["repl"]; next } { print }' "$file" > "$file.t.$$" \
    && mv "$file.t.$$" "$file" || { rm -f "$file.t.$$"; ship_tooling "cannot write $file"; }
}
phase_arg() { # phase_arg <value>: the phase number; a flag here is a usage error
  case ${1:-} in -*) ship_tooling "$usage" ;; esac
  case ${1:-} in '' | *[!0-9]*) ship_tooling "$usage" ;; esac
}
parse_file() { # parse_file "$@": where every flip and timing reads the record
  file="" issue="" scratchpad="" results="" head=""
  while [ $# -gt 0 ]; do
    case $1 in
      --file)       ship_flag_value "$usage" "${2:-}" "--file needs a path"; file=$2; shift 2 ;;
      --issue)      ship_flag_value "$usage" "${2:-}" "--issue needs an issue or slug"; issue=$2; shift 2 ;;
      --scratchpad) ship_flag_value "$usage" "${2:-}" "--scratchpad needs a directory"; scratchpad=$2; shift 2 ;;
      --result)     ship_flag_value "$usage" "${2:-}" "--result needs <name>=<word>"; results="$results$2"$'\n'; shift 2 ;;
      --head)       ship_flag_value "$usage" "${2:-}" "--head needs a sha"; head=$2; shift 2 ;;
      *) ship_tooling "unknown flag: $1" ;;
    esac
  done
  [ -n "$file" ] || [ -n "$issue" ] || ship_tooling "$usage"
  [ -n "$file" ] || { ship_run_root "$scratchpad"; file="$root/ship-$issue/run.md"; }
  # The resolved path, not the flags it came from: a run that brought the wrong
  # scratchpad reads which record the mechanic went looking for, and one whose
  # record a subagent removed reads the same recovery as an overwritten one.
  [ -f "$file" ] || ship_fail "no Run file at $file: check that path first; if it is the right one, a subagent removed the Run file; $rebuild_hint"
}
# The row a flip acts on, or the refusal that it is not there. A missing line
# for one of the ten phases is the symptom of a Run file a subagent wrote over,
# so that refusal carries the recovery rather than leaving it to prose a
# compacted run may no longer hold; a number outside the ten is a typo, and
# rebuilding would wipe an intact record.
take_row() { # take_row <n>: sets line and lineno
  row=$(phase_row "$1")
  # No match is exit 1 and a grep that failed is 2: only the first is a missing line.
  [ $? -le 1 ] || ship_tooling "cannot read the phase lines in $file: grep failed"
  if [ -z "$row" ]; then
    case $1 in
      [0-9]) ship_fail "no phase $1 line in $file: a subagent overwrote the Run file; $rebuild_hint" ;;
    esac
    ship_fail "no phase $1 line in $file"
  fi
  lineno=${row%%:*}
  line=${row#*:}
}
# The reference a run re-reads for phase <n> after a context summary, relative to
# the skill directory: a flip that opens a phase prints it as `read`, so the
# file to re-read is in the flip's own output. Each is the file SKILL.md's step
# for that phase cites, which tests/run-file-read.test.sh holds it to.
phase_read() { # phase_read <n>
  case $1 in
    0) echo reference/isolate.md ;;
    1 | 2) echo reference/implement.md ;;
    3 | 5 | 8) echo reference/verify.md ;;
    4) echo reference/self-review.md ;;
    6) echo reference/pr-body.md ;;
    7) echo reference/review-loop.md ;;
    9) echo reference/merge-gate.md ;;
  esac
}
flip_json() { # flip_json <state> <line> <mirror> [<reason>]
  jq -cn --arg f "$file" --argjson n "$n" --arg s "$1" --arg l "$2" --arg m "$3" --arg r "${4:-}" \
    --arg rd "$(phase_read "$n")" \
    '{run_file: $f, phase: $n, state: $s, line: $l, mirror: $m}
     | if $s == "open" then .read = $rd else . end
     | if $r == "" then . else .reason = $r end'
}

# A flag only one verb takes: every other verb reading it is malformed.
no_extra() { [ -z "$results$head" ] || ship_tooling "$usage"; }
# `close` and `next` stamp a close the same way, so the line is built once.
closed_line() { # closed_line <open line>: that line, closed at the clock
  local start end
  start=${1##*in_progress (}
  start=${start%%→*}
  end=$(date -u +%H:%M)
  # A close stamped before its open crossed midnight UTC; the range still reads
  # left to right, and `timing` adds the day.
  [ "$end" \< "$start" ] && end="$end+1d"
  render closed "$(item "$1")" "${start}→${end}"
}
# Insert a line at the end of a `## ` section, creating the section at the end
# of the file when the run has none. The end of the section is its last
# non-blank line, so a section the run wrote below it is not run into. The
# heading is found by the rule ship_section reads it with.
append_to_section() { # append_to_section <heading> <line>
  local last
  last=$(awk -v h="${1#"## "}" "$SHIP_AWK_FENCE$SHIP_AWK_HEADING"'{ t = ship_heading($0) }
    !_inert && /^## / { f = (t == h); if (f) last = NR; next } f && NF { last = NR } END { print last + 0 }' "$file")
  if [ "$last" -gt 0 ]; then
    repl=$2 awk -v ln="$last" '{ print } NR == ln { print ENVIRON["repl"] }' "$file" > "$file.t.$$" \
      && mv "$file.t.$$" "$file" || { rm -f "$file.t.$$"; ship_tooling "cannot write $file"; }
  else
    printf '\n%s\n\n%s\n' "$1" "$2" >> "$file" || ship_tooling "cannot write $file"
  fi
}

# --- The self-review and review-loop gates -------------------------------------
# A gate line is a line of the Run file, an optional leading `- ` accepted,
# matched by exact prefix at the line start: the text after the prefix, one line
# each. The prefix goes through ENVIRON, so a name's dot or bracket is never a
# pattern.
rests() { # rests <prefix> [<text>]: reads the Run file, or <text> where given
  { if [ $# -gt 1 ]; then printf '%s\n' "$2"; else cat "$file"; fi; } \
    | p=$1 awk '{ l = $0; sub(/^- /, "", l) } index(l, ENVIRON["p"]) == 1 { print substr(l, length(ENVIRON["p"]) + 1) }'
}
# The number of the last `Ran: <name> at ` line, 0 when none: the one line
# `close 3` reads its head from and `retract ran` renames (#1633).
ran_line() { # ran_line <name>
  p="Ran: $1 at " awk '{ l = $0; sub(/^- /, "", l) } index(l, ENVIRON["p"]) == 1 { n = NR } END { print n + 0 }' "$file"
}
# The sha on that line, empty when its tail is no 7 to 64 hex digits.
ran_sha() { # ran_sha <name>
  local ln t
  ln=$(ran_line "$1"); [ "$ln" -gt 0 ] || return 0
  t=$(sed -n "${ln}p" "$file"); t=${t#- }; t=${t#"Ran: $1 at "}
  [[ $t =~ ^[0-9a-f]{7,64}$ ]] && printf '%s\n' "$t"
  return 0
}
# `probe` and `suite`: `<ref> <where>... -- <command>...`. The ref holds no `: `
# or newline, which would blur where it ends for the line's readers. Sets ref,
# cmdv, top and head, the checkout top the command runs at and its HEAD.
command_args() { # command_args <verb> <what the ref is> <arg>...
  local verb=$1 what=$2 where=()
  shift 2
  ref=${1:-}
  case $ref in '' | -*) ship_tooling "$usage" ;; esac
  case $ref in *": "* | *$'\n'*) ship_tooling "a $verb's $what ends at its line's first ': ', so it cannot hold ': ' or a newline" ;; esac
  shift
  while [ $# -gt 0 ] && [ "$1" != -- ]; do where+=("$1"); shift; done
  [ "${1:-}" = -- ] && [ $# -ge 2 ] || ship_tooling "$usage"
  shift
  # An empty first word runs nothing, and its line could never be read back.
  [ -n "$1" ] || ship_tooling "$verb needs a command: its first word is empty"
  cmdv=("$@")
  parse_file ${where[@]+"${where[@]}"}
  no_extra
  top=$(git rev-parse --show-toplevel 2>/dev/null) || ship_tooling "$verb runs its command at the checkout top: not inside a git checkout"
  head=$(git -C "$top" rev-parse HEAD 2>/dev/null) || ship_tooling "$verb records the head it ran on: $top has no commit"
}
# Runs cmdv at the checkout top, as argv, never a shell string, with no
# terminal to wait on. Sets rc, and last: the output's last nonblank line,
# trimmed both ends so it reads the same however the output was padded.
run_command() { # run_command <verb>
  local output
  output=$(cd "$top" && "${cmdv[@]}" </dev/null 2>&1)
  rc=$?
  last=$(printf '%s\n' "$output" | awk '{ sub(/\r$/, "") } NF { l = $0 } END { sub(/^[ \t]+/, "", l); sub(/[ \t]+$/, "", l); print l }') \
    || ship_tooling "cannot read the last line of the $1's output"
  [ -n "$last" ] || last="(no output)"
}
trim_end() { # trim_end <text>
  local t=$1
  printf '%s' "${t%"${t##*[![:space:]]}"}"
}
is_blank() { [ -z "${1//[[:space:]]/}" ]; }
gaps=""
gap() { gaps="$gaps; $1"; }
refuse_gaps() { # refuse_gaps <phase>
  [ -z "$gaps" ] || ship_fail "phase $1 cannot close: ${gaps#; }"
  return 0
}

# A path is a test file by a component of it or by its basename.
