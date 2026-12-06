#!/usr/bin/env bash
# preflight: the Rework and Resume runs' admissions, each in place of a plain
# run's claim, PR and branch reasons. Sourced by ../preflight.sh, never run.
# shellcheck disable=SC2034,SC2154 # variables the sourcing script sets and reads

# The Rework run's admission: the one open PR closing the issue, its head the one
# `*-<n>` branch on origin, and something to rework it from.
rework_json=null
# Both sides of the head-push compare pass this one check: the adapters owe the
# one UTC spelling, and a time spelled any other way would compare as text, so
# it is unreadable. `\z`, since `$` also matches before a trailing newline.
strict_utc='def strict_utc: if type == "string" and test("^[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}Z\\z")
  then . else error("not a UTC time") end; '
if $rework && [ -n "${open_prs:-}" ]; then
  case $(jq length <<<"$open_prs") in
    0) reasons+=("not reworkable: no open PR") ;;
    1) num=$(jq '.[0]' <<<"$open_prs")
       if ! pr=$(host_pr_get "$num") || ! head=$(jq -er .head_ref <<<"$pr"); then
         reasons+=("not reworkable: PR #$num unreadable")
       elif [ "$head" != "${br:-}" ]; then
         reasons+=("not reworkable: branch mismatch: PR #$num heads $head, origin has ${br:-no *-$n branch}")
       elif ! threads=$(host_pr_threads "$num") \
         || ! open_threads=$(jq -c --argjson rv "${rows:-[]}" "$SHIP_LOGIN_NORM"'
              ([$rv[].login | strings | norm]) as $bots
              | [.[] | select((.resolved | not) and (.ship_last | not)
                  and (.writer == true or ((.author // "" | norm) as $a | $bots | index($a))))
              | .id]' <<<"$threads"); then
         reasons+=("not reworkable: review threads unreadable")
       elif ! comments=$(host_pr_comments "$num") \
         || ! comments=$(jq -c --arg m "$SHIP_COMMENT_MARKER" "$strict_utc"'[.[]
              | select(.writer == true and ((.body // "") | contains($m) | not))
              | {author, created_at: (.created_at | strict_utc), body}]' <<<"$comments"); then
         reasons+=("not reworkable: PR comments unreadable")
       elif [ "$comments" != '[]' ] && ! pushed=$(host_pr_pushed_at "$num" "$head" "$(jq -r .head_sha <<<"$pr")" \
         | jq -Rre "$strict_utc"'strict_utc'); then
         reasons+=("not reworkable: head push unreadable")
       else
         # The head push is the cut-off: a comment older than it was already in
         # front of the run that pushed. Both sides count whole seconds, and a
         # comment stamped in the push's own second may predate it, so the
         # compare is strict.
         [ "$comments" = '[]' ] || comments=$(jq -c --arg p "$pushed" 'map(select(.created_at > $p))' <<<"$comments")
         [ "$open_threads$comments" != '[][]' ] || $feedback || reasons+=("no feedback")
         rework_json=$(jq -c --argjson t "$open_threads" --argjson c "$comments" \
           '{pr: .number, branch: .head_ref, head_sha, worktree: null, threads: $t, comments: $c}' <<<"$pr")
       fi ;;
    *) reasons+=("not reworkable: several open PRs: $(jq -r 'map("#\(.)") | join(", ")' <<<"$open_prs")") ;;
  esac
fi

# The Resume run's admission: the issue's Run file, and the one worktree on a
# branch of isolate's shape, read from git's own list so a host's adopted
# worktree counts.
resume_json=null
if $resume; then
  if ! wt_list=$(git -C "$root" worktree list --porcelain 2>/dev/null); then
    reasons+=("not resumable: worktrees unreadable")
  elif ! rr=$(ship_record_root); then
    reasons+=("not resumable: Run file unreadable")
  elif [ ! -f "$rr/ship-$n/run.md" ]; then
    reasons+=("not resumable: no Run file")
  elif ! wts=$(ship_worktree_branches "$root" <<<"$wt_list" \
    | awk -F'\t' -v pat="$(ship_branch_shape "$n")" '$2 ~ pat' | sort); then
    reasons+=("not resumable: worktrees unreadable")
  elif [ -z "$wts" ]; then
    reasons+=("not resumable: no worktree on a <type>/<slug>-$n branch")
  elif [ "$(wc -l <<<"$wts")" -gt 1 ]; then
    reasons+=("not resumable: several worktrees on a <type>/<slug>-$n branch: $(cut -f1 <<<"$wts" | paste -sd, - | sed 's/,/, /g')")
  else
    resume_json=$(jq -cn --arg r "$rr/ship-$n/run.md" --arg w "${wts%%$'\t'*}" --arg b "${wts#*$'\t'}" \
      --argjson p "${open_prs:-[]}" '{run_file: $r, worktree: $w, branch: $b, pr: (if ($p | length) == 1 then $p[0] else null end)}')
  fi
fi
