#!/usr/bin/env bash
# The checkout's installed node_modules, in revert-red's temp worktree. Sourced
# by ../revert-red.sh, never run. Reads its globals: root (the checkout), wt (the
# temp worktree) and tmp (its folder), each a physical path.
#
# The folders are copied and never linked: a link would let a run write into the
# checkout's, and a package read through one would resolve a workspace package to
# the checkout's unreverted source. A relative workspace link holds in the copy
# as it is; a link that still leaves the worktree for the checkout, or a `.bin`
# script naming the checkout, is rewritten to the worktree, and what a link
# reaches outside both is copied beside it. A function that can refuse sets
# globals rather than printing, so its refusal ends the mechanic.
# shellcheck disable=SC2154 # root, wt and tmp are revert-red.sh's

# The copies, and each path to rewrite, old_paths[i] to new_paths[i].
trees=() old_paths=() new_paths=()

# link_target <link>: where the link lands, as a physical path in $target; empty
# for one that dangles. Forks nothing for a folder, since a store holds thousands.
link_target() {
  local t
  target=""
  if [ -d "$1" ]; then
    cd -P "$1" 2>/dev/null && target=$PWD
  elif [ -e "$1" ]; then
    t=$1
    while [ -L "$t" ]; do
      target=$(readlink "$t")
      case $target in /*) t=$target ;; *) t=${t%/*}/$target ;; esac
    done
    target=""
    cd -P "${t%/*}/" 2>/dev/null && target=${PWD%/}/${t##*/}
  fi
  cd "$root" || ship_tooling "cannot enter $root"
}

# copy_tree <from> <to>: <to>, a new path, as a writable copy of <from>. What is
# copied read-only could be neither rewritten nor, a folder, removed.
copy_tree() {
  { mkdir -p "${2%/*}" && cp -RPp "$1" "$2"; } \
    || ship_tooling "cannot copy $1 into the temp worktree under $tmp: point TMPDIR at a disk with room for it"
  trees+=("$2")
  find "$2" ! -type l ! -perm -200 -exec chmod u+w {} + || ship_tooling "cannot make the copied $1 writable"
}

# rewrite_link <link> <target>: the link to the run's own copy of <target>. A
# target outside the checkout is copied on its first link, with the packages
# beside it where it sits in a node_modules, since it resolves its own there.
rewrite_link() {
  local i old unit
  for i in "${!old_paths[@]}"; do
    old=${old_paths[i]}
    case $2 in
      "$old" | "$old"/*)
        ln -sfn "${new_paths[i]}${2#"$old"}" "$1" || ship_tooling "cannot rewrite the link $1"
        return ;;
    esac
  done
  unit=$2
  case $unit in */node_modules/*) unit=${unit%/node_modules/*}/node_modules ;; esac
  for i in "$root" "$tmp"; do
    case $i in "${unit%/}"/*) ship_tooling "the installed link ${1#"$wt"/} reaches $unit, which holds $i, so it cannot be copied: remove that link" ;; esac
  done
  i=$tmp/outside/${#trees[@]}/${unit##*/}
  copy_tree "$unit" "$i"
  old_paths+=("$unit") new_paths+=("$i")
  ln -sfn "$i${2#"$unit"}" "$1" || ship_tooling "cannot rewrite the link $1"
}

# original <copied path>: sets $from_path to the path it was copied from.
original() {
  local i
  from_path=$1
  for i in "${!new_paths[@]}"; do
    case $1 in "${new_paths[i]}" | "${new_paths[i]}"/*) from_path=${old_paths[i]}${1#"${new_paths[i]}"}; return ;; esac
  done
}

# files_naming <list>: each file listed in <list> that holds a line of
# $tmp/patterns. xargs answers 123 for grep's 1 and its 2 alike, so grep's own
# status is read inside.
files_naming() {
  tr '\n' '\0' < "$1" | xargs -0 sh -c 'grep -lIF -f "$0" -- /dev/null "$@"; [ $? -le 1 ]' "$tmp/patterns"
}

# copy_node_modules: the top's node_modules and each committed folder's, into the
# worktree at the same place. A folder the worktree lacks, such as another
# worktree inside the checkout, is not HEAD's and is never looked at; one that
# commits its own node_modules keeps what it commits.
copy_node_modules() {
  local dirs d src dst real other list f i n body old new target from_path
  dirs=$(git ls-tree -r -d -z --name-only HEAD | tr '\0' '\n') || ship_tooling "cannot list the folders at HEAD"
  # First, since this checkout may itself lie inside the other one below.
  old_paths=("$root") new_paths=("$wt")
  while IFS= read -r d; do
    d=${d:+$d/}
    src=$root/${d}node_modules dst=$wt/${d}node_modules
    if [ ! -d "$src" ] || [ ! -d "$wt/$d" ] || [ -e "$dst" ] || [ -L "$dst" ]; then continue; fi
    # The checkout may itself link its node_modules elsewhere, often to another
    # checkout's: a path naming that folder, or that checkout, is this one's too.
    real=$(cd -P "$src" && pwd) || ship_tooling "cannot enter $src"
    copy_tree "$real" "$dst"
    case $real in
      "$root"/*) ;;
      *)
        old_paths+=("$real") new_paths+=("$dst")
        other=${real%"/${d}node_modules"}
        # Empty for a node_modules at the filesystem's top, which names every path.
        [ "$other" = "$real" ] || [ -z "$other" ] || { old_paths+=("$other"); new_paths+=("$wt"); } ;;
    esac
  done <<<$'\n'"$dirs"
  [ ${#trees[@]} -gt 0 ] || return 0

  # A link may add a tree, whose own links are read in their turn.
  n=0
  while [ "$n" -lt "${#trees[@]}" ]; do
    dst=${trees[n]} n=$((n + 1))
    list=$(find "$dst" -type l) || ship_tooling "cannot list the links in the copied node_modules"
    while IFS= read -r f; do
      [ -n "$f" ] || continue
      target=""
      case $dst in "$wt"/*) link_target "$f" ;; esac
      # A relative link out of its tree dangles from here, or from a tree outside
      # the worktree may land on another: read it where it was copied from.
      if [ -z "$target" ]; then original "$f"; link_target "$from_path"; fi
      case $target in '' | "$wt"/* | "$wt") ;; *) rewrite_link "$f" "$target" ;; esac
    done <<<"$list"
  done

  # pnpm before 12 writes the checkout's absolute path into each script's
  # NODE_PATH.
  find "${trees[@]}" -path '*/.bin/*' -type f > "$tmp/files" || ship_tooling "cannot list the scripts in the copied node_modules"
  printf '%s/\n' "${old_paths[@]}" > "$tmp/patterns" || ship_tooling "cannot write under $tmp"
  list=$(files_naming "$tmp/files") || ship_tooling "cannot search the scripts in the copied node_modules"
  while IFS= read -r f; do
    [ -n "$f" ] || continue
    body=$(cat "$f") || ship_tooling "cannot read $f"
    for i in "${!old_paths[@]}"; do
      old=${old_paths[i]}/ new=${new_paths[i]}/
      case $body in *"$old"*) ;; *) continue ;; esac
      # A script quotes the path its own way, which these would end or expand in.
      case $new in *[\'\"\$\`\\]*) ship_tooling "the installed script $f names $old, and $new holds a quote, a \$, a backtick or a backslash that would break it: point TMPDIR at a path without one" ;; esac
      # An assignment with both sides quoted: Bash 3.2 keeps the quotes inside a
      # quoted word, and Bash 5.2 reads a bare `&` as the match.
      body=${body//"$old"/"$new"}
    done
    printf '%s\n' "$body" > "$f" || ship_tooling "cannot rewrite $f"
  done <<<"$list"
}

# second_copy <path>: sets $copy to an installed copy of the package that holds
# <path>, empty where there is none. A test may read that copy, still at HEAD's
# code, in place of the worktree's own: an injected or `file:` dependency, under
# any folder name and at any depth, since each store lays its packages out its own
# way, or a package a link reached outside the repo.
second_copy() {
  local d=$1 name="" found list f from_path
  copy=""
  [ ${#trees[@]} -gt 0 ] || return 0
  while [ -z "$name" ] && [ -n "$d" ]; do
    case $d in */*) d=${d%/*} ;; *) d="" ;; esac
    f=${d:+$d/}package.json
    git cat-file -e "HEAD:$f" 2>/dev/null || continue
    name=$(git show "HEAD:$f" | jq -r '.name // empty') || ship_tooling "cannot read the package name in $f at HEAD"
  done
  [ -n "$name" ] || return 0
  find "${trees[@]}" -name package.json -type f > "$tmp/files" || ship_tooling "cannot list the packages in the copied node_modules"
  # grep narrows the list before jq reads each one left.
  printf '"%s"\n' "$name" > "$tmp/patterns" || ship_tooling "cannot write under $tmp"
  list=$(files_naming "$tmp/files") || ship_tooling "cannot search the packages in the copied node_modules"
  while IFS= read -r f; do
    [ -f "$f" ] || continue
    found=$(jq -r '.name // empty' "$f") || ship_tooling "cannot read the package name in $f"
    [ "$found" = "$name" ] || continue
    original "${f%/package.json}"
    # shellcheck disable=SC2034 # revert-red.sh reads it
    copy=${from_path#"$root"/}
    return 0
  done <<<"$list"
}
