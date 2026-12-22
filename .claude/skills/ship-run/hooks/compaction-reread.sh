#!/usr/bin/env bash
# compaction-reread: ship-run's PreToolUse check on shell calls, run by
# hooks/merge-form-guard.sh before its own. After a context summary,
# SKILL.md has a run read its Run file, call `run-file tasks`, then read the
# reference `read` names there, the one its last flip printed. With that prose
# alone, a run compacted in-process skipped the Run file or the reference in 2
# of 4 live attempts (#1537). So once the session transcript holds
# a compact boundary, a `run-file.sh` call is refused until the Run file and
# that reference are each read after the last compact boundary, by a tool call
# or the compaction re-attaching the Run file (hooks/reread.jq says what
# counts). Codex's rollout records carry no Claude Code compact boundary
# (inferred, not probed), so there it passes every call.
#
# stdin: the hook's JSON ({transcript_path, tool_input: {command}}).
# Exit 0 lets the call through: any command but run-file.sh, a lone
# `run-file.sh tasks`, a transcript with
# no boundary or no Run file printed before its last one, and any failure of the
# script's own, so the hook never blocks on its error. Exit 2 refuses, naming on
# stderr each file still unread, the reference as a path into this skill's own
# folder.
set -uo pipefail
input=$(cat) || exit 0
case $input in *run-file.sh*) ;; *) exit 0 ;; esac
command -v jq >/dev/null 2>&1 || exit 0
cmd=$(jq -r '.tool_input.command // empty' <<<"$input" 2>/dev/null) || exit 0
# A command naming run-file.sh is held, however it calls it (a path alias, a
# quote, an env prefix); one lone read or git command that only names the file
# (a sed of it, a git add) passes; a pipe, `||`, a backtick or a `(` (`$(`,
# `<(`, `>(`) could hide a call, so their presence holds.
inspect=$'^[ \t]*(sed|cat|head|tail|grep|rg|less|wc|diff|ls|git|shellcheck)[ \t][^;&|`(\n]*$'
[[ $cmd =~ $inspect ]] && exit 0
# `tasks` alone writes nothing and answers the reference to read, so a lone
# call of it passes, the first step after a summary (#1657).
tasks=$'^[ \t]*(bash[ \t]+)?[^ \t;&|`(<>\n]*run-file\\.sh[ \t]+tasks[ \t][^;&|`(<>\n]*$'
[[ $cmd =~ $tasks ]] && exit 0
transcript=$(jq -r '.transcript_path // empty' <<<"$input" 2>/dev/null) || exit 0
[ -f "$transcript" ] && grep -q compact_boundary "$transcript" || exit 0
here=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd) || exit 0
unread=$(jq -rs -L "$here" --arg skill "${here%/hooks}" 'include "reread";
  (boundaries | last) as $b | select($b != null)
  | run_file_before($b) as $run | select($run != null)
  | flip_read_before($b) as $ref
  | (if read_after($run; $b) or attached_after($run; $b) then empty else $run end),
    (if $ref == null or read_after("ship-run/" + $ref; $b) then empty else "\($skill)/\($ref)" end)' \
  "$transcript" 2>/dev/null) || exit 0
[ -n "$unread" ] || exit 0
{
  echo 'ship-run: this session was compacted, so this run-file call is held. Read each file below in full, then send the same run-file command again:'
  while IFS= read -r file; do printf '  %s\n' "$file"; done <<<"$unread"
} >&2
exit 2
