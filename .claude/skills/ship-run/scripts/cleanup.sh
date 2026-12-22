#!/usr/bin/env bash
# After the merge: remove the run's worktree, force-delete its local branch (a
# squash-merged branch is not an ancestor of the default branch), then remove
# the run's record. Only the run's own worktree and branch come off, found by the branch
# a worktree has checked out, whatever its folder is named: a host that made the
# worktree (T3 names the folder `<slug>-<hex>`) and isolate adopted it is
# removed too.
#
#   cleanup <issue> | cleanup none <branch>
#
# A tracked issue's branch is held to isolate's `<type>/<slug>-<issue>` shape
# (a hand-made branch that merely ends in `-<n>` is never ship's). More than one
# worktree or bare branch of that shape is a refusal naming each, removing
# nothing: which one is the run's is not this mechanic's to guess. A worktree on
# a branch without that shape is not found and stays; isolate adopts none.
# A registered worktree path containing a tab or newline refuses cleanup for
# the whole checkout with an error naming the lines, removing nothing.
#
# `none` is the task-spec run, which has no issue and whose branch need not carry
# its slug (two such runs can coexist, and an adopted host worktree keeps the
# host's branch name). It takes the exact branch the PR was opened from, the
# `head_ref` that `read-pr` returns, and a missing branch is a usage error.
# No record is removed for it: nothing says which run a `none` record belongs to.
#
# Only exact profile `Carry:` files, and ignored paths matching the optional
# `Disposable:` patterns (comma-separated; `name/` is a directory of that name at
# any depth and all under it, `dir/name/` that one directory counted from the
# worktree root and all under it, written literally, any other pattern a
# basename glob; a pattern `ship_disposable_refused` names keeps the worktree as
# `probe_failed`, and preflight refuses the same), may be discarded with the
# worktree. Tracked changes, untracked files that are not ignored, other ignored
# files and unpublished commits keep everything; failed safety probes also keep
# it. Paths and probe failures go to stderr. A `name/` pattern is literal: glob
# characters in it match nothing, so such a directory is kept.
# Published commits are reachable from origin refs or the merged-head proof
# `merge` saved before deleting the remote branch. The record is the
# `ship-<issue>` Run file and `scratch-<issue>` Scratch directory under
# `${XDG_STATE_HOME:-~/.local/state}/ship/<repo key>` that `run-file init`
# made; it goes only after the worktree and branch were removed.
#
# stdout: {worktree, branch, worktree_removed, branch_deleted, record, kept}
#   worktree_removed: true when a worktree was found and removed, false when it
#     would not come off or was kept on purpose (see `kept`; branch_deleted is
#     false too, record "none", exit 1), null when the run had no worktree to
#     remove (an in-place run, or one already gone): never true for a worktree
#     not touched
#   kept: "unsaved" when unsaved paths or unpublished commits kept the work (named
#     on stderr; running it again gives the same answer, so report it, never
#     re-run), "probe_failed" when a safety probe failed or no published ref
#     was found (re-run after fixing the cause), else null
#   record: "removed" when the run's record and scratch directory came off,
#     "none" when no record was removed (including retained work),
#     "failed" when an rm failed or the record root could not be
#     named (cksum failed)
#   an ambiguous match answers {error} naming each match, on exit 1, removing nothing
# exit: 0 clean · 1 a step failed or the match was ambiguous (JSON says which) · 2 usage or tooling
set -uo pipefail
source "$(dirname "${BASH_SOURCE[0]}")/_lib.sh" || { printf '{"error":"cannot source _lib.sh"}\n'; exit 2; }
usage='usage: cleanup <issue> | cleanup none <branch>'
ship_help "$usage" "$@"
if [ "${1:-}" = none ]; then
  ship_args "$usage" "issue|none arg" "$@"
  [ $# -eq 2 ] || ship_tooling "$usage"
  want=$2
else
  ship_args "$usage" "issue" "$@"
  [ $# -eq 1 ] || ship_tooling "$usage"
  want=
fi
n=$1
root=$(ship_main_checkout) || ship_tooling "not inside a git checkout"

wt=null; branch=null; wt_removed=null; br_deleted=true; unsaved=false; badpat=false
# Prune first: a registered worktree whose folder is already gone would fail
# `worktree remove`, and the branch it held is then found as a bare branch.
git -C "$root" worktree prune >/dev/null 2>&1
# The line/tab candidate representation cannot identify a path holding a tab or
# newline, so refuse before any record or branch is removed. `-z` (Git 2.36)
# names the paths exactly; older Git prints them raw, so a tab line, or a line
# that is no porcelain field, is named instead (a newline continuation that
# imitates a field, such as `HEAD x`, is missed there).
list=$(git -C "$root" worktree list --porcelain) || ship_tooling "git worktree list failed"
if git -C "$root" worktree list --porcelain -z >/dev/null 2>&1; then
  odd_paths=$(git -C "$root" worktree list --porcelain -z | jq -Rsc '[split("\u0000")[] | select(startswith("worktree ")) | ltrimstr("worktree ") | select(test("[\t\n]"))]')
else
  odd_paths=$(jq -Rsc '[split("\n")[] | select(length > 0)
    | select((startswith("worktree ") and test("\t")) or (test("^(worktree |HEAD |branch |bare$|detached$|locked|prunable)") | not))]' <<<"$list")
fi || ship_tooling "cannot read worktree paths"
[ "$odd_paths" = '[]' ] || ship_fail "worktree paths need manual cleanup; keeping all work and records: $odd_paths"
# Every candidate as `<worktree path>\t<branch>`, the path empty for a bare
# branch. The main checkout is never a worktree candidate; the branch it holds
# is a bare one. Worktrees are read with awk off the porcelain list, since the
# folder name is the host's and says nothing about the run; bare branches with
# for-each-ref, whose `%(worktreepath)` is empty or the main checkout's.
cands=$({
  ship_worktree_branches "$root" <<<"$list"
  git -C "$root" for-each-ref --format='%(refname:short)%09%(worktreepath)' refs/heads/ \
    | awk -F'\t' -v r="$root" '$2 == "" || $2 == r { print "\t" $1 }'
}) || ship_tooling "cannot read local branches"
# The run's own: the exact branch for `none`, else isolate's branch shape, which
# is what keeps `branch -D` off a hand-made branch that merely ends in `-<n>`.
if [ -n "$want" ]; then
  found=$(awk -F'\t' -v w="$want" '$2 == w' <<<"$cands")
else
  found=$(awk -F'\t' -v pat="$(ship_branch_shape "$n")" '$2 ~ pat' <<<"$cands")
fi
if [ -n "$found" ] && [ "$(wc -l <<<"$found")" -gt 1 ]; then
  ship_fail "ambiguous: $(wc -l <<<"$found" | tr -d ' ') worktrees or branches match run $n, removed nothing: $(awk -F'\t' '{ printf "%s%s%s", sep, $2, ($1 == "" ? "" : " (" $1 ")"); sep = ", " }' <<<"$found")"
fi

record=none
records=
if [ "$n" != none ]; then
  records=$(ship_record_root) || record=failed
fi
if [ -n "$found" ]; then
  wt=${found%%$'\t'*}; branch=${found#*$'\t'}
  [ -n "$wt" ] || wt=null
  safe=true
  probe=$(mktemp) || ship_tooling "cannot create cleanup probe file"
  index=$probe.index
  flags=$probe.flags
  trap 'rm -f "$probe" "$probe.ignored" "$index" "$index.lock" "$flags" "${evidence:-}"' EXIT
  evidence=$(mktemp) || ship_tooling "cannot create cleanup evidence file"
  {
  refs=$(git -C "$root" for-each-ref --format='%(refname)' refs/remotes/origin/ "refs/ship/merged/$branch") \
    || { safe=false; echo "cannot read published refs; keeping $branch" >&2; }
  excluded=()
  while IFS= read -r ref; do
    case $ref in refs/remotes/origin/*|"refs/ship/merged/$branch") excluded+=("$ref") ;; esac
  done <<<"$refs"
  if [ "${#excluded[@]}" -eq 0 ]; then
    safe=false; echo "no published refs; keeping $branch" >&2
  elif ! commits=$(git -C "$root" rev-list "refs/heads/$branch" --not "${excluded[@]}"); then
    safe=false; echo "cannot read unpublished commits; keeping $branch" >&2
  elif [ -n "$commits" ]; then
    safe=false; unsaved=true
    echo "unpublished commits keep $branch:" >&2
    git -C "$root" log --format='%H' --name-only "refs/heads/$branch" --not "${excluded[@]}" >"$probe" 2>&1
    ship_tail40 "$probe"
  fi
  if [ "$wt" != null ]; then
    carry=(); disp=()
    profile="$wt/$SHIP_PROFILE_REL"
    if [ -e "$profile" ] || [ -L "$profile" ]; then
      if body=$(cat "$profile"); then
        line=$(ship_profile_line Worktree Carry <<<"$body")
        [ "$line" = None. ] || IFS=',' read -r -a carry <<<"$line"
        while IFS= read -r p; do
          disp+=("$p")
          if ship_disposable_refused "$p"; then
            safe=false; badpat=true; echo "cannot parse Disposable pattern '$p'; keeping $wt" >&2
          fi
        done < <(ship_disposable_patterns "$body")
      else
        safe=false; echo "cannot read Carry profile; keeping $wt" >&2
      fi
    fi
    # A fresh index sees files hidden by assume-unchanged or skip-worktree,
    # without changing the user's index. Read staged changes separately.
    sparse=$(git -C "$wt" config --bool --get core.sparseCheckout); sparse_rc=$?
    case $sparse_rc in
      0) ;;
      1) sparse=false ;;
      *) safe=false; echo "cannot read sparse configuration; keeping $wt" >&2 ;;
    esac
    if GIT_INDEX_FILE="$index" git -C "$wt" read-tree HEAD \
      && git -C "$wt" ls-files -t -z >"$flags"; then
      # Sparse exclusions are intentionally absent. Present hidden files still
      # need the unflagged probe so their unsaved content cannot disappear.
      while IFS= read -r -d '' entry; do
        path=${entry#??}
        if [ "$sparse" = true ] && [[ $entry == S\ * ]] && [ ! -e "$wt/$path" ] && [ ! -L "$wt/$path" ]; then
          GIT_INDEX_FILE="$index" git -C "$wt" update-index --skip-worktree -- "$path" \
            || { safe=false; echo "cannot preserve sparse exclusion; keeping $wt" >&2; }
        fi
      done <"$flags"
    else
      safe=false; echo "cannot read tracked index flags; keeping $wt" >&2
    fi
    if [ -f "$index" ] \
      && GIT_INDEX_FILE="$index" git -C "$wt" diff --no-ext-diff --ignore-submodules=none --name-only -z HEAD >"$probe" \
      && git -C "$wt" diff --cached --ita-visible-in-index --no-ext-diff --ignore-submodules=none --name-only -z HEAD >>"$probe" \
      && git -C "$wt" ls-files --others --exclude-standard -z >>"$probe" \
      && git -C "$wt" ls-files --others --ignored --exclude-standard -z >"$probe.ignored"; then
      for list in "$probe" "$probe.ignored"; do
        while IFS= read -r -d '' path; do
          disposable=false
          for file in "${carry[@]+"${carry[@]}"}"; do
            file="${file#"${file%%[![:space:]]*}"}"
            file="${file%"${file##*[![:space:]]}"}"
            [ "$path" != "$file" ] || disposable=true
          done
          if [ "$list" != "$probe" ]; then
            for pat in "${disp[@]+"${disp[@]}"}"; do
              # shellcheck disable=SC2254 # the profile pattern is a basename glob
              case $pat in
                */*/) case $path in "$pat"*) disposable=true ;; esac ;;
                */) case "/$path" in *"/${pat}"*) disposable=true ;; esac ;;
                *) case ${path##*/} in $pat) disposable=true ;; esac ;;
              esac
            done
          fi
          if ! $disposable; then
            safe=false; unsaved=true; printf 'unsaved path keeps worktree: %q\n' "$path" >&2
          fi
        done <"$list"
      done
    else
      safe=false; echo "cannot read worktree files; keeping $wt" >&2
    fi
  fi
  } 2>"$evidence"
  ship_tail40 "$evidence"
  if ! $safe; then
    [ "$wt" = null ] || wt_removed=false
    br_deleted=false
  fi
  if [ "$wt" != null ]; then
    if $safe; then
      git -C "$root" worktree remove --force "$wt" >/dev/null 2>&1 && wt_removed=true || wt_removed=false
    fi
  fi
fi
if [ "$branch" != null ] && [ "$br_deleted" = true ]; then
  if [ "$(git -C "$root" rev-parse --abbrev-ref HEAD)" = "$branch" ]; then
    br_deleted=false; echo "branch $branch is checked out in the main checkout; switch off it first" >&2
  elif [ "$wt_removed" != false ]; then
    git -C "$root" branch -D "$branch" >/dev/null 2>&1 || br_deleted=false
    if [ "$br_deleted" = true ]; then
      git -C "$root" update-ref -d "refs/ship/merged/$branch" >/dev/null 2>&1 \
        || echo "could not remove merged-head proof for $branch; proof retained" >&2
    fi
  else
    br_deleted=false
  fi
fi
if [ "$n" != none ] && [ "$wt_removed" != false ] && [ "$br_deleted" = true ]; then
  if [ "$record" != failed ]; then
    for r in "$records/ship-$n" "$records/scratch-$n"; do
      [ -e "$r" ] || continue
      rm -rf "$r" && record=removed || { record=failed; break; }
    done
  fi
fi
kept=null
if [ -n "$found" ] && ! $safe; then
  if $unsaved && ! $badpat; then kept='"unsaved"'; else kept='"probe_failed"'; fi
fi
jq -cn --arg w "$wt" --arg b "$branch" --argjson wr "$wt_removed" --argjson bd "$br_deleted" --arg rec "$record" --argjson kept "$kept" \
  '{worktree: (if $w == "null" then null else $w end), branch: (if $b == "null" then null else $b end),
    worktree_removed: $wr, branch_deleted: $bd, record: $rec, kept: $kept}'
[ "$wt_removed" != false ] && [ "$br_deleted" = true ] && [ "$record" != failed ]
