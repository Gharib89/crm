#!/usr/bin/env bash
# preflight: the Rework, Resume and Audit runs' admissions, each in place of a plain
# run's claim, PR and branch reasons. Sourced by ../preflight.sh, never run.
#
# `--audit <pr>` is the Audit run's admission (ADR 0025), keyed on a
# contributor's PR and taking no issue argument: an issue number, `none` (a
# task-spec run) or `--unattended` beside it is a usage error naming why
# (`audit refused: <why>`), and so is `--rework`, `--feedback` or `--resume`.
# It runs every check a `none` run does, reads no issue, and admits the PR
# only while it is open; one that is not, or does not read, is one `not
# auditable: <detail>` reason.
#
# `--rework` is the Rework run's admission, attended only and never on `none`
# (both a usage error). In place of the plain run's `already claimed`,
# `existing PR` and `existing branch` it admits the run only when the claim is
# the signed-in identity's and exactly one open PR closes the issue, its head the
# one `*-<n>` branch on origin; every other shape is one `not reworkable:
# <detail>` reason. A `*-<n>` worktree on that branch, clean and at the PR's
# head, is the one an ended attended run left: reused, not `worktree exists`.
# Admitted with no feedback thread and no feedback comment is `no feedback`,
# unless `--feedback` says the human gave the run text of its own. A feedback
# thread is an unresolved review thread opened by a writer (`writer: true`) or
# a login the profile's `## Reviewers` names (compared through
# `SHIP_LOGIN_NORM`; a reviewer bot holds no push grade), whose latest comment
# is not Ship's own (`ship_last` false), so a decline left open for the human
# is not one. Azure DevOps grades no writer (`writer: null`), so there only a
# `## Reviewers` login's thread is feedback. A
# feedback comment is an authoritative one (`writer: true`) with no Ship marker,
# posted after the head push: the push that put the PR's head at its sha.
#
# `--resume` re-admits the caller's own in-flight run, so a resumed or restarted
# session re-enters through a fresh skill invocation, the one way it gets the
# skill text and its frontmatter hooks back (#1536). Attended only, never on
# `none`, and not with `--rework` or `--feedback` (each a usage error). In place
# of `already claimed`, `existing PR`, `existing branch` and `worktree exists`
# it admits the run only when the claim is the signed-in identity's alone, the
# issue's Run file exists, and exactly one worktree but the main checkout is on
# a `<type>/<slug>-<n>` branch, in ship's container or a host's it adopted,
# clean or not: its uncommitted work is the run's own. Every other shape is one
# `not resumable: <detail>` reason. Origin is not read for the branch, since a
# run resumed before its first push has none there.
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

# The Audit run's admission (ADR 0025): the contributor's PR, open. Its claim
# and issue are the contributor's run's, so nothing of either is read here.
audit_json=null
if [ -n "$audit" ]; then
  # A read missing a field the audit is admitted with, or holding it empty, is no read at all.
  if ! pr=$(host_pr_get "$audit") \
    || ! st=$(jq -er 'if all(.state, .head_ref, .head_sha, .base_ref; type == "string" and . != "") and has("fork")
        then .state else null end' <<<"$pr" 2>/dev/null); then
    reasons+=("not auditable: PR #$audit unreadable")
  elif [ "$st" != open ]; then
    reasons+=("not auditable: PR #$audit is $st")
  else
    # Ship pushes only to origin's branches, so a fork's head is report-only
    # even with maintainer edits on: push_detail says which.
    audit_json=$(jq -c --argjson p "$audit" --arg on ": ship pushes only to origin's branches" '{pr: $p, slug: "audit-pr-\($p)",
        branch: .head_ref, head_sha, base_ref, push: (.fork == null),
        push_detail: (.fork | if . == null then null
          else "head on fork \(.repo)" + (if .maintainer_edits == false then " with maintainer edits off"
            elif .maintainer_edits == true then $on else "" end) end)}' <<<"$pr")
  fi
fi
