#!/usr/bin/env bash
# Writes the Codex config entry that makes the parent of ship's record roots
# writable under Codex's workspace-write sandbox into a checkout, from the
# template beside this skill (codex-config.toml, which this source repo's own
# .codex/config.toml equals), and creates that folder.
#
#   codex-config <checkout>
#
# Codex drops XDG_STATE_HOME from its shell commands and leaves ~/.local/state
# read-only, so run-file init cannot write ~/.local/state/ship/<repo key> there
# (#1553). Measured on Codex 0.174.0: a trusted project's .codex/config.toml
# honors sandbox_workspace_write.writable_roots, expands `~` in it, and keeps a
# listed root read-only until it exists; hence the folder is created here,
# before anything is written, so a failure leaves the checkout untouched and a
# rerun can finish.
#
# An absent <checkout>/.codex/config.toml becomes the template. The file is read
# as TOML lines, comments dropped and headers compared without spaces or quotes,
# so the [sandbox_workspace_write] table's own writable_roots is what counts,
# the root in either quote style:
# - naming the root already: left untouched, so a rerun changes no byte;
# - a one-line array without it: the root is appended to the array;
# - absent, with the table present: the template's line goes under its header;
# - absent, with no table: the template's table is appended.
# A multi-line array, the table set as a dotted key or inline table, and a file
# a line reading cannot follow (CRLF endings, a multi-line string) are refused,
# since an edit there could drop the owner's roots: the error names the entry
# to add. Such a file is refused even where it seems to name the root, since a
# line inside a multi-line string is text, not a setting.
#
# stdout: {"file": "<path>", "action": "created"|"merged"|"unchanged"}
# exit: 0 · 1 a file the merge cannot edit, an uncreatable root folder, or a
#   failed write · 2 usage, an unreadable template, or a merge plan this
#   script does not know (a bug in it)
set -uo pipefail
source "$(dirname "${BASH_SOURCE[0]}")/../../ship-run/scripts/_lib.sh" || { printf '{"error":"cannot source _lib.sh"}\n'; exit 2; }

usage='usage: codex-config <checkout>'
ship_help "$usage" "$@"
[ $# -eq 1 ] && [ -d "$1" ] || ship_tooling "$usage"
template=$(dirname "${BASH_SOURCE[0]}")/../codex-config.toml
file=$1/.codex/config.toml
# shellcheck source=lib/codex-file.sh
source "$(dirname "${BASH_SOURCE[0]}")/lib/codex-file.sh"
entry=$(grep '^writable_roots = \["~/' "$template") || ship_tooling "cannot read the writable_roots entry from $template"
root=${entry#*\[}; root=${root%\]}
dir=${root#\"~/}; dir=$HOME/${dir%\"}

mkdir -p "$dir" 2>/dev/null ||
  ship_fail "cannot create $dir, the folder the Codex entry names: create it outside any sandbox and rerun"
codex_create

# One pass, two modes: `plan` prints the action the file needs; `edit` prints
# the file with it applied. Comments are dropped before matching, so a commented
# entry never counts.
# shellcheck disable=SC2016 # awk program, not shell
toml='
  BEGIN { sq_root = root; gsub(/"/, "\047", sq_root) }
  { code = $0; sub(/[ \t]*#.*$/, "", code) }
  /\r/ || code ~ /"""|\047\047\047/ { unreadable = 1 }
  code ~ /^[ \t]*\[/ { header = code; gsub(/[ \t"\047]/, "", header)
    in_table = header == "[sandbox_workspace_write]"; table_seen = table_seen || in_table
    print_line(); if (mode == "edit" && in_table && act == "insert") print entry; next }
  !header && code ~ /^[ \t]*["\047]?sandbox_workspace_write["\047]?[ \t]*[.=]/ { other_form = 1 }
  in_table && code ~ /^[ \t]*["\047]?writable_roots["\047]?[ \t]*=/ {
    roots_key = 1
    if (index(code, root) || index(code, sq_root)) root_named = 1
    else if (code ~ /\][ \t]*$/) {
      one_line = 1
      if (mode == "edit") {
        if (code ~ /\[[ \t]*\][ \t]*$/) sub(/\[[ \t]*\]/, "[" root "]")
        else {
          match($0, /\][ \t]*(#.*)?$/); before = substr($0, 1, RSTART - 1)
          $0 = before (before ~ /,[ \t]*$/ ? " " : ", ") root substr($0, RSTART)
        }
      }
    }
  }
  { print_line() }
  function print_line() { if (mode == "edit") print }
  END {
    if (mode != "plan") exit
    if (unreadable) print "refuse"
    else if (root_named) print "unchanged"
    else if (other_form || (roots_key && !one_line)) print "refuse"
    else if (roots_key) print "extend"
    else if (table_seen) print "insert"
    else print "append"
  }'
append_table() { cat "$file"; printf '\n'; cat "$template"; }
act=$(awk -v mode=plan -v root="$root" "$toml" "$file") || ship_fail "cannot read $file"
case $act in
  unchanged) codex_answer unchanged ;;
  refuse) ship_fail "$file is in a form this merge does not edit (a multi-line or non-table writable_roots, CRLF endings, or a multi-line string): add $root to sandbox_workspace_write.writable_roots by hand" ;;
  append) codex_replace append_table ;;
  insert | extend) codex_replace awk -v mode=edit -v act="$act" -v root="$root" -v entry="$entry" "$toml" "$file" ;;
  *) ship_tooling "codex-config: unexpected merge plan '$act' for $file" ;;
esac
