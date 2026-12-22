#!/usr/bin/env bash
# Run-file mechanic: the phase 4, 5 and 7 gates, and the covered-head and untouched-path reads. Sourced by ../run-file.sh, never run.
# shellcheck disable=SC2154,SC2034 # shares the globals of run-file.sh (file, head, verb, usage)

# `close 4` reads the checkout's own diff (the working tree, untracked files
# included, against the merge base of HEAD and origin/HEAD); it needs:
#   `Reverted-fix: <test path>: red at <sha> reverting|mutating <path>...` (produced;
#     a `mutating` line may end ` with patch mutants/<digest>.patch`, read as
#     no path) or
#     `Reverted-fix: <test path>: n/a: <reason>` (attested) for each test file
#     the diff adds or changes, deletions aside. A red line stands while neither
#     the test nor a path it lists has changed since <sha> in the working tree,
#     untracked files included; a hand-written `red` or `red: <text>` is
#     refused. A test file has a path component `tests`, `test` or `__tests__`,
#     or a basename matching `*.test.*`, `*.spec.*`, `*_test.*` or `test_*`.
#   the self-review loop in close 7's vocabulary: at least one
#     `Round: self-review <n>: <text>`, <n> a positive integer, and
#     `Stop: self-review: <reason>`, the last such line deciding, the reason
#     tree unchanged, cap or `cap at <sha>`.
# `close 7` reads the reviewers from the phase's checklist row (nothing is held
# where the row names none) and needs a `Stop: <reviewer>: <reason>` for each,
# the last such line deciding, the reason one of cap, `cap at <sha>` (read as
# cap), `tree unchanged at <sha>` (<sha> the round's commit_id; a bare
# `tree unchanged` is refused, and so is one beside a re-raised declined round,
# which stops on cap), small lane, inline lane, auto-once, not landed, not
# reviewed (also spelled `not reviewed: <cause>`, read as the same stop here and
# in `gate clean`), `no reviewed commit` (the last round had no commit the host
# says it reviewed, so no stamp can be written) or `not invoked: <primary>
# reviewed` (a fallback whose primary is a reviewer on the row that owes it no
# round: not one that stopped not reviewed, not landed, inline lane, not invoked,
# with no stop, or on a spent Cap:). Unless it is `not reviewed`, `not invoked:
# <primary> reviewed` or `inline lane`, each needs a well-formed last
# `Round: <reviewer> <n>: <text>`, <n> a positive integer. A reviewer whose loop
# left fixes no host reviewer read (a cap no re-raised declined finding caused,
# or not landed after a round), unless the profile's fallback for it ran a round
# and did not stop not reviewed, not invoked, inline lane or with no stop, also
# needs its local review's `Past-cap:` or `Docs-only:` line, in the form `note`
# takes. A name on the row outside SHIP_REVIEWER_NAME_RE (lib/poll.sh) is a gap.
# The lines are read as `gate clean` reads them: unfenced, through
# lib/review-grammar.sh.

is_test_path() {
  case /$1/ in */tests/* | */test/* | */__tests__/*) return 0 ;; esac
  case ${1##*/} in *.test.* | *.spec.* | *_test.* | test_*) return 0 ;; esac
  return 1
}
# A produced red line, by the shape `prove` writes: the head revert-red ran on
# and the paths it reverted or, with a mutant patch, mutated.
red_re='^red at ([0-9a-f]{7,64}) (reverting|mutating) ([^[:space:]].*)$'
# A `mutating` line ends on the patch prove recorded, which is no mutated path.
mutant_re='^(.*[^[:space:]]) with patch mutants/[0-9a-f]{40,64}\.patch$'
# A red line stands while neither its test nor a path it reverted or mutated has changed
# since its head, read against the working tree, untracked files included: a
# later commit that touches neither keeps it.
fresh_red() { # fresh_red <top> <test> <sha> <paths>: 0 fresh, 1 not, with why set
  local -a reverted
  local others stale="Reverted-fix line for $2 is stale: the test or a path it reverted changed since $3: re-run \`run-file prove $2 <path>...\`"
  read -ra reverted <<<"$4"
  if ! git -C "$1" cat-file -e "$3^{commit}" 2>/dev/null; then
    why="Reverted-fix line for $2 names $3, which is no commit here: run \`run-file prove $2 <path>...\`"
    return 1
  fi
  # Literal pathspecs: the line holds file names, and a name like `:x.sh` is
  # pathspec magic to git otherwise.
  git -C "$1" --literal-pathspecs diff --quiet "$3" -- "$2" "${reverted[@]}"
  case $? in
    0) ;;
    1) why=$stale; return 1 ;;
    *) ship_tooling "cannot read the diff of $2 since $3" ;;
  esac
  others=$(git -C "$1" --literal-pathspecs ls-files --others --exclude-standard -- "$2" "${reverted[@]}") \
    || ship_tooling "cannot list the untracked files among $2 and the paths it reverted"
  [ -z "$others" ] || { why=$stale; return 1; }
}

# Phase 4: every test file changed has its Reverted-fix line, and the self-review
# loop its rounds and its stop.
gate_phase4() {
  local base mb top tracked untracked paths p r ok why sha rpaths
  base=$(ship_base_ref --local) || ship_tooling "close 4 reads the diff against origin/HEAD, which cannot be resolved here"
  top=$(git rev-parse --show-toplevel 2>/dev/null) || ship_tooling "close 4 reads the checkout's diff: not inside a git checkout"
  mb=$(git -C "$top" merge-base "$base" HEAD 2>/dev/null) || ship_tooling "close 4 reads the diff against $base: no merge base with HEAD"
  tracked=$(git -C "$top" diff --no-renames --name-status -z "$mb" | tr '\0' '\n' | awk 'NR % 2 == 1 { s = $0; next } s != "D" { print }') \
    || ship_tooling "cannot read the checkout's diff against $mb"
  untracked=$(git -C "$top" ls-files -z --others --exclude-standard | tr '\0' '\n') \
    || ship_tooling "cannot list the checkout's untracked files"
  paths=$(printf '%s\n%s\n' "$tracked" "$untracked" | awk 'NF && !seen[$0]++')

  while IFS= read -r p; do
    [ -n "$p" ] || continue
    # An installed copy under a runtime's skill folder mirrors its source, which
    # carries the evidence, so it is not a second set of paths to answer for.
    ship_skill_copy_dir "$p" >/dev/null && continue
    is_test_path "$p" || continue
    ok=false why=""
    while IFS= read -r r; do
      r=$(trim_end "$r")
      case $r in
        "n/a: "?*) is_blank "${r#n/a: }" || ok=true ;;
        red*)
          if [[ $r =~ $red_re ]]; then
            sha=${BASH_REMATCH[1]} rpaths=${BASH_REMATCH[3]}
            [ "${BASH_REMATCH[2]}" = mutating ] && [[ $rpaths =~ $mutant_re ]] && rpaths=${BASH_REMATCH[1]}
            fresh_red "$top" "$p" "$sha" "$rpaths" && ok=true
          else
            [ -n "$why" ] || why="Reverted-fix line for $p is hand-written: run \`run-file prove $p <path>...\`, which writes \`red at <sha> reverting <path>...\`"
          fi ;;
      esac
    done <<EORESTS
$(rests "Reverted-fix: $p: ")
EORESTS
    [ "$ok" = true ] && continue
    gap "${why:-no Reverted-fix line for $p: run \`run-file prove $p <path>...\` or add \`Reverted-fix: $p: n/a: <reason>\`}"
  done <<EOPATHS
$paths
EOPATHS

  while IFS= read -r r; do
    [ -n "$r" ] && gap "$r"
  done <<EOGAPS
$(self_review_gaps)
EOGAPS
  refuse_gaps 4
}

# A local review's line, the review a reviewer's loop owes when it ended with
# fixes no host reviewer read: `<kind>: <reviewer>: tree unchanged at <sha>:
# local review <report file>: <result>`, its Report file non-empty, so the line
# traces a review that ran and not a stamp alone (#1248). `gate clean` reads its
# `<sha>`.
local_review_ok() { # local_review_ok <line>: 0 in that form with its Report file non-empty
  [[ $1 =~ ^(Past-cap|Docs-only):\ .+:\ tree\ unchanged\ at\ [0-9a-f]{7,64}:\ local\ review\ (([A-Za-z]:)?[^:]+):\ .*[^[:space:]]$ ]] \
    && [ -s "${BASH_REMATCH[2]}" ]
}

# Phase 7: each reviewer the checklist row names has its stop reason and, unless
# it never reviewed, a round; one whose fixes no host reviewer read, its local review.
# The reading is jq, over lib/review-grammar.sh's defs, the ones `gate clean`
# grades the same lines with; bash keeps the one read jq cannot make, whether a
# local review's Report file is non-empty, and the gap printing.
stop_shapes="cap at <sha>|cap|tree unchanged at <sha>|small lane|inline lane|auto-once|not landed|not reviewed|no reviewed commit|not invoked: <primary> reviewed"
stop_reasons=${stop_shapes//|/, }
gate_phase7() { # gate_phase7 <phase 7 row>
  local names profile reviewers lines out nm k r found
  names=$(reviewer_names "$1")
  [ -n "$names" ] || return 0
  # The profile's fallbacks, for the local review's skip; none without a profile.
  reviewers='[]'
  profile=$(ship_profile_path) && [ -f "$profile" ] && { reviewers=$(ship_reviewers "$(cat "$profile")") \
    || ship_tooling "close 7 reads the profile's reviewers at $profile, which cannot be read"; }
  lines=$(ship_unfenced_lines "$file") || ship_tooling "cannot read Run file evidence at $file"
  out=$(jq -cn --arg text "$lines" --argjson reviewers "$reviewers" --argjson names "$(jq -Rn '[inputs]' <<<"$names")" \
    --arg round_re "$round_re" --arg name_re "$SHIP_REVIEWER_NAME_RE" --arg name_set "$SHIP_REVIEWER_NAME_SET" \
    --arg shapes "$stop_shapes" --arg reasons "$stop_reasons" --arg q "'" '
    ($text | split("\n") | map(sub("^- "; "") | sub("[ \\t\\r]+$"; ""))) as $evidence
    | '"$SHIP_REVIEW_GRAMMAR"'
      def invoked($s): $s | test("^not invoked: .+ reviewed$");
      def notrev($s): $s == "not reviewed" or ($s | startswith("not reviewed: "));
      # A fallback that ran host rounds over a primary'"'"'s fixes: it has a round and
      # did not stop on one of the stops that mean it read nothing.
      def fallback_ran($n): (first($reviewers[] | select(.fallback_for == $n) | .name) // null) as $fb
        | $fb != null and reviewed($fb)
          and (last_stop($fb) as $s | ($s == "" or $s == "inline lane" or notrev($s) or ($s | startswith("not invoked: "))) | not);
      def stop_gaps($n): last_stop($n) as $s
        | if $s == "" then "no Stop line for \($n): add `Stop: \($n): <\($shapes)>`"
          elif ($s | IN("cap", "small lane", "inline lane", "auto-once", "not landed", "no reviewed commit"))
            or notrev($s) or invoked($s) then empty
          elif ($s | startswith("tree unchanged at ") or startswith("cap at ")) then
            if ($s | sub("^.* at "; "") | test("^[0-9a-f]{7,64}$") | not)
            then "Stop line for \($n) has reason \($q)\($s)\($q), whose head is not a commit sha"
            elif ($s | startswith("tree unchanged at ")) and reraised($n)
            then "Stop line for \($n) is \($q)\($s)\($q) with a re-raised declined round, which stops on cap: write `Stop: \($n): cap at <sha>`"
            else empty end
          elif $s == "tree unchanged" then "Stop line for \($n) has no head: write `Stop: \($n): tree unchanged at <sha>`, <sha> the round\($q)s `commit_id` off poll-pr\($q)s `rounds[]` row"
          else "Stop line for \($n) has reason \($q)\($s)\($q), which is not one of \($reasons)" end;
      # A fallback not invoked says its primary reviewed: a primary on the row that
      # did not owe it a round, the clean gate'"'"'s reading.
      def invoked_gaps($n): last_stop($n) as $s | select(invoked($s))
        | ($s | ltrimstr("not invoked: ") | rtrimstr(" reviewed")) as $p
        | if ($names | index($p)) == null then "Stop line for \($n) names \($p), which is not a reviewer on the phase 7 row"
          else last_stop($p) as $ps
            | if ($ps == "" or ($ps | IN("not landed", "inline lane")) or notrev($ps) or ($ps | startswith("not invoked: ")))
              then "Stop line for \($n) says \($p) reviewed, but \($p) stopped \($q)\($ps)\($q)"
              elif owes_fallback($p)
              then "Stop line for \($n) says \($p) reviewed, but \($p) owes a fallback round: it stopped \($q)\($ps)\($q) with its Cap: spent on fixes no host reviewer read"
              else empty end end;
      def round_gaps($n): last_stop($n) as $s
        | if notrev($s) or invoked($s) or $s == "inline lane" or reviewed($n) then empty
          else "no Round line for \($n): add `Round: \($n) <n>: <text>`, one per round, unless it stopped `not reviewed`, `not invoked: <primary> reviewed` or `inline lane`" end;
      # Fixes no host reviewer read: an unraised cap (spent, or a docs-only end) or
      # a not-landed stop after a round, unless a fallback ran host rounds over them.
      def owes_local($n): reviewed($n) and (cap_unraised($n) or stop($n) == "not landed") and (fallback_ran($n) | not);
      ($names | map(select(test($name_re)))) as $valid
      | {gaps: ([$names[] | select(test($name_re) | not)
                 | "reviewer name \($q)\(.)\($q) on the phase 7 row is outside the allowed set \($name_re): \($name_set)"]
               + [$valid[] | stop_gaps(.), invoked_gaps(.), round_gaps(.)]),
         local: [$valid[] | select(owes_local(.))]}
    ') || ship_tooling "cannot read the phase 7 evidence"
  while IFS= read -r r; do
    [ -n "$r" ] && gap "$r"
  done <<EOGAPS
$(jq -r '.gaps[]' <<<"$out")
EOGAPS
  while IFS= read -r nm; do
    [ -n "$nm" ] || continue
    found=false
    for k in Past-cap Docs-only; do
      while IFS= read -r r; do
        [ -n "$r" ] && local_review_ok "$k: $nm: $(trim_end "$r")" && found=true
      done <<EOLOCAL
$(rests "$k: $nm: " "$lines")
EOLOCAL
    done
    [ "$found" = true ] || gap "$nm stopped after fixes no host reviewer read, with no local review line: run the local review, then add \`Past-cap: $nm: tree unchanged at <sha>: local review <report file>: <result>\` (\`Docs-only:\` for a docs-only end before the cap) with \`run-file note\`"
  done <<EOLOCALS
$(jq -r '.local[]' <<<"$out")
EOLOCALS
  refuse_gaps 7
}
# A `not met` reason that says nothing: only words like these, or none at all.
# The merge summary is posted after phase 5, so a criterion still open then
# names what is outstanding and the step that settles it (#894).
placeholder_reason() { # placeholder_reason <reason>: 0 when it names no step
  local w
  for w in $(tr '[:upper:]' '[:lower:]' <<<"$1" | tr -c 'a-z\n' ' '); do
    case $w in pending | todo | tbd | later | wip | open | unknown) ;; *) return 1 ;; esac
  done
  return 0
}

# Phase 5: every `## Criteria` entry has a `Criterion <n>:` line, and one still
# `not met` gives a real reason; the last Local gate record is a pass at HEAD
# with a secrets result, the phase's own verdict. A Run file with no
# `## Criteria` is not refused on criteria.
gate_phase5() {
  local n r lines cur rhead rverdict rgates
  # The unfenced text gate clean reads: a fenced example is neither a line nor an entry.
  lines=$(ship_unfenced_lines "$file") || ship_tooling "cannot read Run file evidence at $file"
  while IFS= read -r n; do
    [ -n "$n" ] || continue
    r=$(trim_end "$(rests "Criterion $n: " "$lines" | tail -n 1)")
    case $r in
      "") gap "criterion $n has no line: write \`Criterion $n: met: <proof>\`, or \`Criterion $n: not met: <what is outstanding and the step that settles it>\`" ;;
      "met: "?*) ;;
      "not met: "?*)
        if placeholder_reason "${r#not met: }"; then
          gap "criterion $n is \`$r\`, which names no outstanding work: write \`Criterion $n: not met: <what is outstanding and the step that settles it>\`"
        fi ;;
      *) gap "criterion $n has a line gate clean cannot read: $r" ;;
    esac
  done <<EOCRIT
$(ship_section Criteria <<<"$lines" | awk '/^Retracted: [1-9][0-9]*: / { v = substr($0, 12); sub(/:.*/, "", v); gone[v] = 1 } /^- [1-9][0-9]*: / { v = substr($0, 3); sub(/:.*/, "", v); all[++k] = v } END { for (i = 1; i <= k; i++) if (!(all[i] in gone)) print all[i] }')
EOCRIT
  cur=$(git rev-parse HEAD 2>/dev/null) || ship_tooling "close 5 reads the head the gate ran on: not inside a git checkout with a commit"
  gate_record_last "$lines"
  case $? in
    0) ship_same_head "$rhead" "$cur" || gap "the last Local gate record is at $rhead, not HEAD $cur: re-run the gate and record it with \`run-file gate record\`"
       [ "$rverdict" = pass ] || gap "the last Local gate record reads verdict $rverdict, not pass"
       jq -e 'has("secrets")' >/dev/null 2>&1 <<<"${rgates:-null}" || gap "the last Local gate record has no secrets result: the gate must run \`secrets\`" ;;
    1) gap "no Local gate record: run the gate and record its verdict with \`run-file gate record\`" ;;
    *) gap "the last Local gate record's gates are not JSON: re-run the gate and record it" ;;
  esac
  refuse_gaps 5
}

# The gate a phase's close owes, run once the phase is known open and before a
# line is written, so a refusal leaves the record as it was.
close_gate() { # close_gate <phase> <its row>
  case $1 in
    4) gate_phase4 ;;
    5) gate_phase5 ;;
    7) gate_phase7 "$2" ;;
  esac
}

# The commit a hash names, where the hash is that commit's or an abbreviation of
# it: git also resolves a full hash with hex digits appended to it.
commit_of() { # commit_of <hash>
  local c
  c=$(git rev-parse -q --verify "$1^{commit}" 2>/dev/null) || return 1
  case $c in "$1"*) printf '%s\n' "$c" ;; *) return 1 ;; esac
}
# A stamp covers the head when it is the head, or when every later commit on the
# head's first-parent line is a clean base merge: two parents, the second on the
# base, and a tree `merge-tree` reproduces. A merge that resolved a conflict, any
# other commit, or a stamp or head git cannot resolve breaks coverage. Exit 0
# covered, 1 not, 2 a read the walk needs failed (the base ref, a commit's
# parents, the ancestry check, git's merge-tree).
covers() { # covers <stamp> <head>
  local s c t base parents p=()
  [ "$1" = "$2" ] && return 0
  s=$(commit_of "$1") && c=$(commit_of "$2") || return 1
  [ "$s" = "$c" ] && return 0
  base=refs/remotes/$(ship_base_ref --local) || return 2
  while [ "$c" != "$s" ]; do
    parents=$(git rev-list --parents -n 1 "$c" 2>/dev/null) || return 2
    read -r -a p <<<"$parents"
    [ "${#p[@]}" -gt 0 ] || return 2
    [ "${#p[@]}" -eq 3 ] || return 1
    git merge-base --is-ancestor "${p[2]}" "$base" 2>/dev/null
    case $? in 0) ;; 1) return 1 ;; *) return 2 ;; esac
    t=$(git merge-tree --write-tree "${p[1]}" "${p[2]}" 2>/dev/null)
    case $? in 0) ;; 1) return 1 ;; *) return 2 ;; esac
    [ "$t" = "$(git rev-parse "$c^{tree}" 2>/dev/null)" ] || return 1
    c=${p[1]}
  done
}
# A Verification's `Paths:` globs as `ship_glob_specs` pathspecs. True when no
# file they match changed between the stamp and the head; a failed diff is a
# change, and a glob matching no file at either head (a typo, `None.`) proves
# nothing.
untouched() { # untouched <stamp> <head> <paths>
  local g s h empty specs=()
  s=$(commit_of "$1") && h=$(commit_of "$2") || return 1
  [ -n "$3" ] && empty=$(git hash-object -t tree --stdin </dev/null 2>/dev/null) || return 1
  while IFS= read -r g; do
    ! git diff --quiet "$empty" "$s" -- "$g" 2>/dev/null \
      || ! git diff --quiet "$empty" "$h" -- "$g" 2>/dev/null || return 1
    specs+=("$g")
  done < <(ship_glob_specs glob "$3")
  [ "${#specs[@]}" -gt 0 ] && git diff --quiet "$s" "$h" -- "${specs[@]}" 2>/dev/null
}

# The clean gate is a read of evidence, independent of the profile's merge opt-in.
# Only a stop of tree unchanged proves no further round would read anything new.
