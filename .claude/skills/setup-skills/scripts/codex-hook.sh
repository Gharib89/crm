#!/usr/bin/env bash
# Writes the Codex hook file that runs ship-run's merge-form guard on Codex
# shell calls into a checkout, from the template beside this skill
# (codex-hooks.json, which this source repo's own .codex/hooks.json equals).
#
#   codex-hook <checkout>
#
# An absent <checkout>/.codex/hooks.json becomes the template. An existing one
# keeps every other hook and key: each hook naming merge-form-guard.sh is
# dropped, a group left empty with it, and the template's PreToolUse groups are
# appended. A file whose guard groups already equal the template's is left
# untouched, so a rerun changes no byte. Codex runs the hook only once the
# owner trusts it, at Codex's "Hooks need review" prompt or with `/hooks`.
#
# stdout: {"file": "<path>", "action": "created"|"merged"|"unchanged"}
# exit: 0 · 1 an existing file that is no JSON object whose hooks.PreToolUse
#   is an array of groups each with a hooks array of objects, or a failed
#   write · 2 usage
set -uo pipefail
source "$(dirname "${BASH_SOURCE[0]}")/../../ship-run/scripts/_lib.sh" || { printf '{"error":"cannot source _lib.sh"}\n'; exit 2; }

usage='usage: codex-hook <checkout>'
ship_help "$usage" "$@"
[ $# -eq 1 ] && [ -d "$1" ] || ship_tooling "$usage"
template=$(dirname "${BASH_SOURCE[0]}")/../codex-hooks.json
file=$1/.codex/hooks.json
# shellcheck source=lib/codex-file.sh
source "$(dirname "${BASH_SOURCE[0]}")/lib/codex-file.sh"

codex_create
jq -e 'type == "object" and ((.hooks // {}) | type == "object") and ((.hooks.PreToolUse // []) | type == "array")
  and all((.hooks.PreToolUse // [])[]; type == "object" and ((.hooks // []) | type == "array" and all(.[]; type == "object")))' "$file" >/dev/null 2>&1 ||
  ship_fail "not a Codex hook file, an object whose hooks.PreToolUse is an array of groups each with a hooks array of objects: $file"

guard='ship-run/hooks/merge-form-guard\.sh'
same=$(jq --slurpfile t "$template" --arg g "$guard" \
  '[(.hooks.PreToolUse // [])[] | select(any(.hooks[]?; (.command // "") | test($g)))] == $t[0].hooks.PreToolUse' "$file")
[ "$same" = true ] && { codex_answer unchanged; exit 0; }

codex_replace jq --slurpfile t "$template" --arg g "$guard" '
  .hooks.PreToolUse = ([(.hooks.PreToolUse // [])[]
      | .hooks |= map(select((.command // "") | test($g) | not))
      | select(.hooks | length > 0)]
    + $t[0].hooks.PreToolUse)' "$file"
