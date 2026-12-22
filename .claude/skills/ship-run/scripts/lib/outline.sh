#!/usr/bin/env bash
# Ship library: the Change outline check and the PR read-back. Sourced by ../_lib.sh, never run.
# Reads SHIP_AWK_FENCE from ../_lib.sh and ship_paths_cited from body.sh.
# The read-back also reads ship_verifications and ship_glob_specs from section.sh.

# ship_outline_missing <body> <paths>: the paths, one per line, that the body's
# `## Change outline` section does not mention. <paths> is newline-separated. A
# path is mentioned when the section names it by its full path, or by its
# basename when no other changed path shares that basename (a derived copy whose
# source twin is changed mirrors it and does not count): both bounded as
# `ship_paths_cited` bounds a path, so `_lib.sh` is no mention of
# `tests/lib.sh` and one bare `SKILL.md` covers no two. A derived copy under a
# runtime's project skill folder, `<folder>/<rest>` (ship_skill_copy_dir), is
# also mentioned when its source twin `skills/<rest>` is changed and mentioned,
# since the copy mirrors the source. A path under `<folder>/<name>/` of a
# vendored skill, one the repo root's `skills-lock.json` lists with a `source`
# other than `.`, is also mentioned when the section cites the folder
# `<folder>/<name>/`: it has no source twin. A lock that cannot be read is no
# answer (exit 2). `skills-lock.json` and any `CHANGELOG.md` are generated,
# never expected in an outline. The section is found by the same `ship_inert`
# rule as the headings, so a `## Change outline` in a fence is not one; a body
# with no such heading mentions nothing, and every expected path is missing.
ship_outline_missing() { # <body> <paths>
  local text p twin rc d
  text=$(awk "$SHIP_AWK_FENCE"'
    { inert = ship_inert($0) }
    !inert && /^## / { name = $0; sub(/^## /, "", name); sub(/[ \t\r]+$/, "", name); on = (name == "Change outline"); next }
    on' <<<"$1")
  while IFS= read -r p; do
    [ -n "$p" ] || continue
    case ${p##*/} in skills-lock.json|CHANGELOG.md) continue ;; esac
    _ship_outline_names "$text" "$p" "$2"; rc=$?
    [ "$rc" -eq 0 ] && continue
    [ "$rc" -eq 2 ] && return 2
    if d=$(ship_skill_copy_dir "$p"); then
      twin=skills/${p#"$d"/}
      if grep -Fxq -e "$twin" <<<"$2"; then
        _ship_outline_names "$text" "$twin" "$2"; rc=$?
        [ "$rc" -eq 0 ] && continue
        [ "$rc" -eq 2 ] && return 2
      fi
      _ship_outline_vendored "$text" "$p" "$d"; rc=$?
      [ "$rc" -eq 0 ] && continue
      [ "$rc" -eq 2 ] && return 2
    fi
    printf '%s\n' "$p"
  done <<<"$2"
}

# _ship_outline_vendored <text> <path> <folder>: true when <path> sits under
# `<folder>/<name>/`, <folder> a runtime's project skill folder, the text cites
# that folder, and the repo root's `skills-lock.json` lists `<name>` with a
# `source` other than `.`: a vendored skill has no source twin to name. With no
# lock file, no skill is vendored.
# Exit 0 named, 1 not named, 2 the matcher or the lock read failed.
_ship_outline_vendored() { # <text> <path> <folder>
  local name c lock src
  name=${2#"$3"/}; name=${name%%/*}
  c=$(ship_paths_cited "$1" "$3/$name/") || return 2
  [ -n "$c" ] || return 1
  lock=$(git rev-parse --show-toplevel 2>/dev/null)/skills-lock.json || return 2
  [ -e "$lock" ] || return 1
  # -e: an empty lock prints nothing, which would read as vendored.
  src=$(jq -er --arg n "$name" '.skills[$n].source // "."' "$lock" 2>/dev/null) || return 2
  [ "$src" != . ]
}

# _ship_outline_names <text> <path> <paths>: true when the text names <path> by
# its full path, or by its basename when <path>'s basename is shared by no other
# path of <paths> (a derived copy under a runtime's skill folder whose source
# twin is in <paths> is a mirror and does not count). One bounded matcher:
# `ship_paths_cited`.
# Exit 0 named, 1 not named, 2 the matcher failed.
_ship_outline_names() { # <text> <path> <paths>
  local p=$2 base n c
  c=$(ship_paths_cited "$1" "$p") || return 2
  [ -n "$c" ] && return 0
  base=${p##*/}
  # The folder list is multi-line, and BSD awk refuses a newline in a `-v`
  # value, so it rides in the environment.
  n=$(SHIP_DIRS=$(ship_skill_dirs) awk -v b="$base" '
    BEGIN { nd = split(ENVIRON["SHIP_DIRS"], dir, "\n") }
    { all[NR] = $0; has[$0] = 1 }
    END {
      for (i = 1; i <= NR; i++) {
        f = all[i]; sub(/^.*\//, "", f)
        mirror = 0
        for (j = 1; j <= nd; j++)
          if (index(all[i], dir[j] "/") == 1 && ("skills/" substr(all[i], length(dir[j]) + 2)) in has) mirror = 1
        if (f == b && !mirror) n++
      }
      print n + 0 }' <<<"$3") || return 2
  [ "$n" -eq 1 ] || return 1
  c=$(ship_paths_cited "$1" "$base") || return 2
  [ -n "$c" ]
}

# ship_pr_readback <pull>: the adapter's PR object, already read, plus
# `headings`, `missing` and `outline_missing`, which read-pr's header defines.
# One answer for `read-pr` and `open-pr --verify`, so a verify needs no
# second read of the PR (#1656).
#
# The changed paths are known only from a checkout on the PR's head branch: the
# host adapters carry no file list, and a diff from any other branch is another
# change's.
# A changed screenshot baseline a profile `Baselines:` glob matches is shown in
# `## Screenshots`, so it is left out of the paths the outline owes (#1630).
ship_pr_readback() { # <pull>
  local pull=$1 body headings missing outline=null line s head_ref base paths
  local -a specs=(":/")
  body=$(jq -r '.body // ""' <<<"$pull")
  headings=$(ship_body_headings "$body" | jq -R . | jq -sc .)
  missing=$(ship_template_missing "$body") || missing=null
  while IFS= read -r line; do
    while IFS= read -r s; do specs+=("$s"); done < <(ship_glob_specs top,exclude,glob "$line")
  done < <(ship_verifications "$(ship_profile_path)" 2>/dev/null | jq -r '.[].baselines // empty' 2>/dev/null)
  head_ref=$(jq -r '.head_ref // ""' <<<"$pull")
  if [ -n "$head_ref" ] && [ "$(git symbolic-ref -q --short HEAD 2>/dev/null)" = "$head_ref" ] \
     && base=$(ship_base_ref --local) && paths=$(git -c core.quotepath=off diff --name-only "$base...HEAD" -- "${specs[@]}" 2>/dev/null); then
    outline=$(ship_outline_missing "$body" "$paths" | jq -R . | jq -sc .) || outline=null
  fi
  jq -c --argjson h "$headings" --argjson m "$missing" --argjson o "$outline" \
    '. + {headings: $h, missing: $m, outline_missing: $o}' <<<"$pull"
}
