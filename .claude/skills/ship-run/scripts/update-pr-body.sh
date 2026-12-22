#!/usr/bin/env bash
# Replace named parts of the PR body and leave every other line untouched: one
# or more `## <section>`s, each created at the end when the body has none, or the
# PREAMBLE, everything above the first `## ` heading.
#
#   update-pr-body <pr> --section <name> [--drop-records] --body-file <path>
#                       [--section <name> [--drop-records] --body-file <path>]...
#   update-pr-body <pr> --preamble      --body-file <path>
#
# The two are exclusive, and one is required: they are the two halves of a body,
# and a call carrying both asks for two rewrites of the same body.
#
# Several `--section` groups are applied in order to one read of the body and
# published as one host write, so sections ready together fire the workflows that
# trigger on `edited` once. Every body file is checked before the host read and
# the body checker sees the final body alone, so a refusal writes none of them. A
# section named twice is refused: the second would silently replace the first.
#
# `--section`: the body file carries the section's CONTENT, and this writes the
# `## <name>` line itself. A file that opens with that heading anyway has it
# dropped rather than doubled, and a body already carrying the pair of headings
# that mistake left, one repeating the other inside the same section, is
# collapsed to one heading by an ordinary write. A `## <name>` that follows a
# DIFFERENT heading is a section of its own, not a duplicate, and is replaced
# like any other.
#
# A `<details>` block at column 0 is a `<details>` record (a folded changelog,
# for example): its `## ` lines are not headings to either mode or to the
# `sections` list, and a section write by default keeps every record in the old
# content, verbatim, below the new content (`ship_inert` in _lib.sh). A body
# file ending inside an open one is refused like an open fence.
#
# `--drop-records` (with `--section` only, a usage error with `--preamble`), for
# the `--section` it follows and no other in the call: the section's old records
# are not carried, so the body file's content is all the section keeps. With
# several groups it must stand between its `--section` and `--body-file`: anywhere
# else it could name either neighbour, and a wrong guess deletes records, so the
# call is refused. It is how a section whose body file carries its own `<details>`
# block is rewritten a second time without the first block surviving beneath the
# new one. Without it the carry is unchanged, the same one `update-issue-body`
# keeps for a phase-1 original in a record.
#
# `--preamble`: the body file is the whole preamble. A preamble is always there,
# empty at the emptiest, so it is always replaced and the create path is unused.
# A closing line the old preamble carried and the file does not is carried over,
# where `open-pr` puts it, so a rewrite that says nothing about closing keeps
# the link to the issue.
# A file carrying its own closing line states what the PR closes and is left
# alone, whichever issues it names.
#
# A section write replaces everything from its own `## ` heading to the next one,
# which is what fixes where the attribution footer `open-pr` places has to sit:
# under a `## Attribution` heading of its own, after every section a later phase
# rewrites. A footer left loose at the end of the last section sits inside that
# section, and the phase-7 `--section Review` write takes it with the section.
#
# A body file whose fence state ends open is refused before any host read: an
# open fence inverts the in-fence state for the rest of the body, so the rewrite
# reads every later `## ` as example text and swallows the sections between them.
# A `--preamble` file carrying a `## ` heading outside a fence or a `<details>`
# record is refused there too:
# the preamble is by definition what sits above the first heading, so a heading
# in it would open a section the write then puts the carried closing line inside.
#
# The repo's own body checker, the `Body-check:` line under the profile's `## PR`
# (a path from the checkout root, run with the new body's file as its one
# argument), runs on the body this would publish, before the host write: exit 0
# publishes, exit 1 refuses with the checker's stdout in the error, and any other
# exit is tooling with its stderr, each capped at its last 40 lines. No profile, no line or `None.` publishes
# unchecked. A body already failing the checker for a part this write does not
# touch is refused too: it would fail the repo's CI as it stands.
#
# A write whose new body equals the body the host holds makes no host write: it
# would change nothing, and `changed: false` says so: no workflow re-fired, so a
# settled CI wait still stands. The comparison ignores trailing newlines, which a
# host may add or strip on its own.
#
# stdout: {pr, section, replaced, created, changed, sections[]}
#         {pr, section: null, preamble: true, replaced, created, changed, sections[]}
#         {pr, edits: [{section, replaced, created}], changed, sections[]}   several --section groups
#   changed: whether the host body was written, false on an identical one.
#   sections[]: the `## ` headings of the body AFTER the write, so a swallowed
#   section is visible in the verdict rather than in a review eight minutes later.
# exit: 0 · 1 update failed, with the host's status where there was one, or the
#   body checker refused · 2 usage, a body checker that could not run, or a
#   profile that exists and cannot be read
set -uo pipefail
source "$(dirname "${BASH_SOURCE[0]}")/_lib.sh" || { printf '{"error":"cannot source _lib.sh"}\n'; exit 2; }
usage='usage: update-pr-body <pr> (--section <name> [--drop-records] | --preamble) --body-file <path> [--section <name> [--drop-records] --body-file <path>]...'
ship_help "$usage" "$@"
ship_args "$usage" pr "$@"
pr=$1; shift
# One entry per part to write, in the order given. A flag the last entry already
# holds opens the next one, so a group may name its section or its file first.
names=(""); files=(""); drops=(""); k=0
preamble=false; loose_drop=false
next_group() { k=$((k + 1)); names[k]=""; files[k]=""; drops[k]=""; }
while [ $# -gt 0 ]; do
  case $1 in
    --section) ship_flag_value "$usage" "${2:-}"
      [ -z "${names[k]}" ] || next_group
      names[k]=$2; shift 2 ;;
    --preamble) preamble=true; shift ;;
    --drop-records) drops[k]=drop; shift
      { [ -n "${names[k]}" ] && [ -z "${files[k]}" ]; } || loose_drop=true ;;
    --body-file) ship_flag_value "$usage" "${2:-}"
      [ -z "${files[k]}" ] || next_group
      files[k]=$2; shift 2 ;;
    *) ship_tooling "unknown flag: $1" ;;
  esac
done
[ "$k" -eq 0 ] || [ "$loose_drop" = false ] \
  || ship_tooling "--drop-records goes between its --section and --body-file when a call writes several sections"
if [ "$preamble" = true ]; then
  [ "$k" -eq 0 ] && [ -z "${names[0]}" ] && [ -z "${drops[0]}" ] || ship_tooling "$usage"
fi
for ((i = 0; i <= k; i++)); do
  # Trailing blanks come off, as the heading match in ship_body_replace_section
  # takes them off: `Review ` and `Review` are one section.
  names[i]=${names[i]%"${names[i]##*[![:space:]]}"}
  [ "$preamble" = true ] || [ -n "${names[i]}" ] || ship_tooling "$usage"
  file=${files[i]}
  [ -n "$file" ] || ship_tooling "$usage"
  for ((j = 0; j < i; j++)); do
    [ "${names[j]}" != "${names[i]}" ] || ship_tooling "section named twice in one call: ${names[i]}"
  done
  content=$(cat "$file") || ship_tooling "cannot read $file"
  ship_require_no_trigger "$file"
  unclosed=$(ship_fence_unclosed "$content")
  [ -z "$unclosed" ] || ship_tooling "body file ends inside an unclosed fence or <details> record ($unclosed)"
done
# Counted, not read: `ship_body_headings` prints the heading TEXT, and a bare
# `## ` has none, so a non-empty test passes on the one heading most likely to
# be a typo.
if [ "$preamble" = true ] && [ "$(ship_body_headings "$content" | wc -l)" -gt 0 ]; then
  ship_tooling "preamble body file carries a \`## \` heading: the preamble ends at the first one"
fi
ship_load_host

body=$(host_pr_get "$pr" | jq -r .body) || ship_tooling "cannot read PR $pr"
new=$(mktemp); trap 'rm -f "$new"' EXIT
edits='[]'
if [ "$preamble" = true ]; then
  ship_body_replace_preamble "$body" "${files[0]}" > "$new"
  edits='[{"section": null, "preamble": true, "replaced": true, "created": false}]'
else
  current=$body
  for ((i = 0; i <= k; i++)); do
    if ship_body_replace_section "$current" "${names[i]}" "${files[i]}" "${drops[i]}" > "$new"; then
      created=false
    else
      created=true
    fi
    current=$(cat "$new")
    edits=$(jq -c --arg s "${names[i]}" --argjson c "$created" \
      '. + [{section: $s, replaced: ($c | not), created: $c}]' <<<"$edits")
  done
fi
ship_require_body_check "$new"
changed=false
if [ "$(cat "$new")" != "$body" ]; then
  answer=$(host_pr_set_body "$pr" "$new") || ship_fail "PR body update failed" "$answer"
  changed=true
fi
sections=$(ship_body_headings "$(cat "$new")")
jq -cn --argjson pr "$pr" --argjson e "$edits" --argjson ch "$changed" --arg h "$sections" \
  '{pr: $pr}
   + (if ($e | length) == 1 then $e[0] else {edits: $e} end)
   + {changed: $ch, sections: ($h | split("\n") | map(select(. != "")))}'
