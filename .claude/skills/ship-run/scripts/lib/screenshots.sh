# shellcheck shell=bash
# Screenshots of a change, hosted on the orphan branch `ship-screenshots` under
# `<pr>/<head>/<name>.png` (ADR 0026). Sourced through _lib.sh; `screenshots`
# is the mechanic, and `merge` prunes through ship_screenshots_prune.
#
# Every write builds a commit from a throwaway index (GIT_INDEX_FILE), so no
# checkout, branch or ref of this clone changes: the PR branch never carries a
# PNG, and the worktree under review is left as it was. A push is
# non-forced, so two runs adding sets at once cannot drop each other's: the
# loser re-reads the tip and builds again, up to three attempts. Each commit's
# subject is `ship-screenshots: <pr> <head>`, which is how prune tells the
# newest head of a PR from the older ones.

SHIP_SCREENSHOTS_BRANCH=ship-screenshots

# ship_screenshots_tip: the branch's tip on origin, fetched into FETCH_HEAD, on
# stdout; empty when origin has no such branch. Returns 1 when origin cannot be
# read, which is no answer about the branch.
ship_screenshots_tip() {
  local ref=refs/heads/$SHIP_SCREENSHOTS_BRANCH listed
  listed=$(git ls-remote origin "$ref") || return 1
  [ -n "$listed" ] || return 0
  git fetch -q origin "$ref" || return 1
  git rev-parse -q --verify 'FETCH_HEAD^{commit}'
}

# ship_screenshots_commit <tip> <subject> <index-edit> [<arg>...]: build a
# commit on <tip> (none when empty) whose tree is <tip>'s with the edit applied,
# the edit a function run with GIT_INDEX_FILE set to a scratch index, and print
# its id.
ship_screenshots_commit() {
  local tip=$1 subject=$2 edit=$3 idx tree rc=0
  shift 3
  idx=$(mktemp) || return 1
  trap 'rm -f "$idx"; trap - RETURN' RETURN
  # git reads an empty file as a corrupt index, so start from none.
  rm -f "$idx"
  {
    if [ -n "$tip" ]; then GIT_INDEX_FILE=$idx git read-tree "$tip"
    else GIT_INDEX_FILE=$idx git read-tree --empty; fi \
      && GIT_INDEX_FILE=$idx "$edit" "$@" \
      && tree=$(GIT_INDEX_FILE=$idx git write-tree) \
      && git commit-tree "$tree" ${tip:+-p "$tip"} -m "$subject"
  } || rc=1
  return "$rc"
}

# ship_screenshots_publish <subject> <index-edit> [<arg>...]: commit the edit on
# the current tip and push it, retrying on a fresh tip when another push won.
# Sets SHIP_SCREENSHOTS_COMMIT. Only a push that lost to another (the tip moved) is
# retried; any other refusal (auth, a protected branch, a hook) returns 1 with
# git's own words on stderr, as is one whose tip cannot then be read, since a
# race cannot be told from a refusal without it. An unreadable origin returns 1
# at once. Returns 1 after three attempts lost to others.
ship_screenshots_publish() {
  local subject=$1 attempt tip moved err
  shift
  for attempt in 1 2 3; do
    tip=$(ship_screenshots_tip) || return 1
    SHIP_SCREENSHOTS_COMMIT=$(ship_screenshots_commit "$tip" "$subject" "$@") || return 1
    err=$(git push -q origin "$SHIP_SCREENSHOTS_COMMIT:refs/heads/$SHIP_SCREENSHOTS_BRANCH" 2>&1) && return 0
    # A lost race moves the tip; a refusal leaves it where this attempt read it.
    moved=$(ship_screenshots_tip) && [ "$moved" != "$tip" ] || { printf '%s\n' "$err" >&2; return 1; }
    echo "screenshots: push attempt $attempt lost to another push; retrying on the new tip" >&2
  done
  return 1
}

_ship_screenshots_drop() { # <path>...: index edit, remove each path's entries
  git rm -r -q --cached --ignore-unmatch -- "$@"
}

# ship_screenshots_prune <pr>: remove every `<pr>/<head>/` folder but the one
# the PR's latest commit on the branch names, the newest head's set, the one the
# merged body shows. That commit must be Ship's own (its subject names a full
# head whose folder exists); anything else is no answer, so every set is kept.
# Sets SHIP_SCREENSHOTS_KEPT (empty when nothing is kept by name) and SHIP_SCREENSHOTS_PRUNED (a JSON array
# of heads). A host other than GitHub has no branch to prune. Returns 1 when
# origin cannot be read or the push fails.
ship_screenshots_prune() {
  local pr=$1 tip subject h re
  local -a superseded_heads=()
  SHIP_SCREENSHOTS_KEPT=""; SHIP_SCREENSHOTS_PRUNED='[]'
  [ "${SHIP_HOST:-}" = github ] || return 0
  tip=$(ship_screenshots_tip) || return 1
  [ -n "$tip" ] || return 0
  subject=$(git log -1 --format=%s "$tip" -- "$pr/") || return 1
  [ -n "$subject" ] || return 0
  re='^ship-screenshots: '"$pr"' ([0-9a-f]{40})( prune)?$'
  if ! [[ $subject =~ $re ]] || ! git cat-file -e "$tip:$pr/${BASH_REMATCH[1]}" 2>/dev/null; then
    echo "screenshots: the latest commit under $pr/ is not Ship's ($subject); keeping every set" >&2
    return 0
  fi
  SHIP_SCREENSHOTS_KEPT=${BASH_REMATCH[1]}
  while IFS= read -r h; do
    h=${h#"$pr/"}
    [ -z "$h" ] || [ "$h" = "$SHIP_SCREENSHOTS_KEPT" ] || superseded_heads+=("$h")
  done < <(git ls-tree --name-only "$tip" "$pr/")
  [ ${#superseded_heads[@]} -gt 0 ] || return 0
  ship_screenshots_publish "ship-screenshots: $pr $SHIP_SCREENSHOTS_KEPT prune" _ship_screenshots_drop "${superseded_heads[@]/#/$pr/}" || return 1
  # shellcheck disable=SC2034 # read by the caller, screenshots and merge
  SHIP_SCREENSHOTS_PRUNED=$(printf '%s\n' "${superseded_heads[@]}" | jq -Rsc 'split("\n") | map(select(. != ""))')
}
