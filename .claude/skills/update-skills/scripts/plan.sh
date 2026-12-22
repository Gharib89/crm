#!/usr/bin/env bash
# The one deterministic core of update-skills: what a refresh moves, as one
# JSON plan. Run after the source-repo skills are refreshed, because the pins a
# refresh installs are the refreshed source-repo skills': the working tree
# is the new side, and <old> (default HEAD, the commit before the refresh) the
# old one.
#
#   plan <checkout> <heads-file> [--old <ref>]
#
# <heads-file> is `heads`' answer, whose `heads` and `deleted` are read, injected rather
# than fetched here so the plan is testable with no network. A skill it omits
# has no known head: never a drift row, never an offered update.
#
# stdout: {"mode": "consumer"|"source", "old": "<ref>",
#          "source_skills": [{skill, old_version, new_version, changelog}],
#          "composed": [{skill, source, pin, old_ref, install}],
#          "drift": [{skill, pin, head}],
#          "others": [{skill, source, old_ref, head, install}],
#          "deleted": [{skill, source, old_ref, head}],
#          "sections": [{section, template}],
#          "retired": [{skill, version, term, replacement}],
#          "rehash": [{skill, source, ref, install}]}
#   source_skills: lock entries installed from the source repo; changelog is
#     the path of the skill's CHANGELOG.md; a null old_version is a skill the
#     old tree lacked (`ship-run` reads `ship`'s there, from before the rename).
#   composed: every entry of the refreshed composes lines, installed at its
#     pin, the first entry naming a skill winning.
#   old_ref, in composed and others: the old tree's lock ref, null for a copy
#     installed unpinned or absent. Read from <old> rather than the working
#     tree, which the installs rewrite, so a re-run mid-refresh plans the same.
#   install, in composed and others: redirects stdin from /dev/null, so an
#     install run inside a shell read loop cannot swallow the loop's input.
#   drift: a composed skill whose upstream head is not its pin.
#   others: every other repo-scoped lock entry whose head differs from its old_ref,
#     installed at the head so the next run has a ref to compare.
#   deleted: a lock entry, composed or not, whose folder is gone at the upstream
#     head: no install, since the head has nothing to install.
#   sections: the setup-skills sections whose template file or directory
#     differs between the old and new copies; SKILL.md is not a template.
#     The two local gate templates are told apart by docs/agents/harness.md,
#     setup-skills' one harness signal: `local-gate-harness` with it,
#     `local-gate` without, and the other template's move plans nothing.
#   retired: every row of a source-repo skill's retired-terms.md, in the new
#     copy, whose version is above old_version and at or below new_version,
#     compared by release part; a replacement of `None.`, or none, is null. A
#     skill the old tree lacked has none: the repo never used its words. A row
#     whose version cell is no version fails the plan rather than vanish.
#   mode: `source` where the lock installs ship-run from `.`, the source repo itself.
#   rehash: every working-tree lock entry with a ref and an empty computedHash,
#     neither from the source repo nor composed, re-added at that same ref.
#     The skills CLI's version 1 to 2 lock migration writes that empty hash for
#     every entry it did not just install (it re-hashes `.agents/skills/`, which
#     a Claude-only install made before the link existed never created); a
#     re-add at the locked ref fills it and moves no version.
# exit: 0 · 1 an unreadable lock, heads file, old ref or retired-terms row · 2 usage
set -uo pipefail
source "$(dirname "${BASH_SOURCE[0]}")/../../ship-run/scripts/_lib.sh" || { printf '{"error":"cannot source _lib.sh"}\n'; exit 2; }
source "$(dirname "${BASH_SOURCE[0]}")/_lib.sh" || ship_tooling "cannot source update-skills' _lib.sh"

usage='usage: plan <checkout> <heads-file> [--old <ref>]'
ship_help "$usage" "$@"
[ -n "${1:-}" ] && [ -n "${2:-}" ] || ship_tooling "$usage"
root=$1 headsf=$2; shift 2
case $root in -*) ship_tooling "$usage" ;; esac
case $headsf in -*) ship_tooling "$usage" ;; esac
old=HEAD
while [ $# -gt 0 ]; do
  case $1 in
    --old) case ${2:-} in ''|-*) ship_tooling "$usage" ;; esac; old=$2; shift 2 ;;
    *) ship_tooling "unknown flag: $1" ;;
  esac
done

git -C "$root" rev-parse -q --verify "$old^{commit}" >/dev/null || ship_fail "not a commit in $root: $old"
lock=$(jq -ce 'select(type == "object")' "$root/skills-lock.json" 2>/dev/null) || ship_fail "cannot read lock: $root/skills-lock.json"
heads=$(jq -ce '.heads | select(type == "object")' "$headsf" 2>/dev/null) || ship_fail "cannot read heads: $headsf"
deleted=$(jq -ce '.deleted // [] | arrays' "$headsf" 2>/dev/null) || ship_fail "cannot read heads: $headsf"
oldlock=$(git -C "$root" show "$old:skills-lock.json" 2>/dev/null | jq -ce 'select(type == "object")' 2>/dev/null) || oldlock='{}'

skills=.claude/skills

versions='[]' retired='[]'
while IFS= read -r s; do
  [ -n "$s" ] || continue
  new=$(ship_frontmatter "$root/$skills/$s/SKILL.md" version 2>/dev/null)
  was=$(git -C "$root" show "$old:$skills/$s/SKILL.md" 2>/dev/null | ship_frontmatter /dev/stdin version)
  # Ship's skill was `ship` before its rename to `ship-run`: an old tree from
  # before it holds the version there, and the rows retired since it still apply.
  [ -n "$was" ] || [ "$s" != ship-run ] \
    || was=$(git -C "$root" show "$old:$skills/ship/SKILL.md" 2>/dev/null | ship_frontmatter /dev/stdin version)
  versions=$(jq -c --arg s "$s" --arg o "$was" --arg n "$new" --arg c "$skills/$s/CHANGELOG.md" \
    '. + [{skill: $s, old_version: (if $o == "" then null else $o end), new_version: (if $n == "" then null else $n end), changelog: $c}]' <<<"$versions")
  f=$root/$skills/$s/retired-terms.md
  [ -n "$was" ] && [ -n "$new" ] && [ -f "$f" ] || continue
  retired=$(jq -Rn --arg s "$s" --arg o "$was" --arg n "$new" --argjson r "$retired" '
    def v: if test("^[0-9]+\\.[0-9]+\\.[0-9]+(-[0-9A-Za-z.]+)?$") then split("-")[0] | split(".") | map(tonumber)
      else error("not a version: \(.)") end;
    ($n | v) as $nv | ($o | v) as $ov |
    $r + [inputs | select(test("^\\|") and (test("^\\| *Version *\\||^\\|[ :|-]+$") | not)) | split("|")[1:4] | map(gsub("^ +| +$"; ""))
      | select((.[0] | v) > $ov and (.[0] | v) <= $nv)
      | {skill: $s, version: .[0], term: .[1], replacement: (if (.[2] // "" | test("^(none\\.?)?$"; "i")) then null else .[2] end)}]' "$f") \
    || ship_fail "cannot read retired terms: $f"
done < <(jq -r "$us_source_repo"'.skills | to_entries | sort_by(.key)[] | select(.value | source_repo) | .key' <<<"$lock")

# A template's content as `<blob sha> <path>` lines, old tree and working tree,
# so a directory's added, removed and changed files all read as a difference.
old_blobs() { git -C "$root" ls-tree -r "$old" -- "$1" | awk '{print $3, $4}' | LC_ALL=C sort; }
new_blobs() {
  (cd "$root" && find "$1" -type f 2>/dev/null | while IFS= read -r f; do
    printf '%s %s\n' "$(git hash-object "$f")" "$f"
  done) | LC_ALL=C sort
}
sections='[]'
gate=local-gate
[ -f "$root/docs/agents/harness.md" ] && gate=local-gate-harness
for pair in pull_request_template.md:pr-template reviewers:reviewer-scaffolding "$gate.sh:$gate" \
  coding-standards.md:coding-standards dimension-labels.md:dimension-labels issue-tracker-ado.md:ado-tracker-doc \
  ship-block.md:ship-block cloud-ship-bootstrap.sh:cloud-bootstrap codex-hooks.json:codex-hook \
  codex-config.toml:codex-config; do
  t=${pair%%:*} p=$skills/setup-skills/${pair%%:*}
  [ "$(old_blobs "$p")" = "$(new_blobs "$p")" ] && continue
  sections=$(jq -c --arg s "${pair#*:}" --arg t "$t" '. + [{section: $s, template: $t}]' <<<"$sections")
done

jq -n --arg old "$old" --argjson composed "$(us_composed "$root")" --argjson lock "$lock" --argjson oldlock "$oldlock" \
  --argjson heads "$heads" --argjson deleted "$deleted" --argjson versions "$versions" --argjson sections "$sections" --argjson retired "$retired" "$us_source_repo"'
  def install($src; $ref; $s): "npx skills@1.8.1 add \($src)#\($ref) --skill \($s) --agent claude-code codex -y </dev/null";
  ($composed | map(.skill)) as $names
  | {mode: (if $lock.skills["ship-run"].source? == "." then "source" else "consumer" end),
     old: $old,
     source_skills: $versions,
     composed: [$composed[] | . + {old_ref: ($oldlock.skills[.skill].ref? // null), install: install(.source; .pin; .skill)}],
     drift: [$composed[] | select($heads[.skill] != null and $heads[.skill] != .pin) | {skill, pin, head: $heads[.skill]}],
     others: [$lock.skills | to_entries | sort_by(.key)[]
       | select(.value | source_repo | not)
       | select(.key as $k | $names | index($k) | not)
       | (.key as $k | $oldlock.skills[$k].ref? // null) as $was
       | select($heads[.key] != null and $heads[.key] != $was)
       | {skill: .key, source: .value.source, old_ref: $was, head: $heads[.key],
          install: install(.value.source; $heads[.key]; .key)}],
     deleted: [$deleted[] | {skill, source: $lock.skills[.skill].source, old_ref: ($oldlock.skills[.skill].ref? // null), head}],
     sections: $sections,
     rehash: [$lock.skills | to_entries | sort_by(.key)[]
       | select(.value.computedHash == "" and .value.ref != null and (.value | source_repo | not))
       | select(.key as $k | $names | index($k) | not)
       | {skill: .key, source: .value.source, ref: .value.ref, install: install(.value.source; .value.ref; .key)}],
     retired: $retired}'
