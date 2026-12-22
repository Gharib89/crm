#!/usr/bin/env bash
# GitHub adapter: pull request create, read, checks, reviews and threads. Sourced by ../github.sh, never run.
# shellcheck disable=SC2034,SC2154 # variables the sourcing script sets and reads

# Put `Closes #<issue>` above the first `## ` heading, where no section rewrite
# reaches it: `update-pr-body` replaces a section wholesale, so a closing line
# appended to the end of the body sits inside the last section and the next
# rewrite of that section drops it. A body with no heading has no section to
# fall inside, so it keeps the append.
#
# Fenced blocks and `<details>` records are skipped by `ship_inert`, matching
# the fence model `ship_body_closes` uses: a `## ` inside a fence is example
# text, and a closing line printed into a fence renders as code, so the host
# registers no link and the keyword test that gates a re-run reads false.
# The heading match stays anchored at column 0 on purpose: it has to agree
# with `update-pr-body`, whose `^## ` is what decides a section boundary.
_gh_add_closes() { # <body> <issue>
  awk -v n="$2" "$SHIP_AWK_FENCE"'
    { inert = ship_inert($0) }
    !placed && !inert && /^## / { print "Closes #" n; print ""; placed = 1 }
    { print }
    END { if (!placed) printf "\nCloses #%s\n", n }' <<<"$1"
}

host_pr_create_body() { # <body-file> <issue>
  local body
  body=$(cat "$1") || return 1
  # The closing link translated for the host: the keyword added when the body
  # does not already carry one aimed at this issue.
  if [ -n "$2" ] && ! ship_body_closes "$body" "$2"; then
    body=$(_gh_add_closes "$body" "$2")
  fi
  jq -n --arg b "$body" '{body: $b}'
}

# The create is REST, `gh api -X POST .../pulls --input <payload>`, not
# `gh pr create`: that one goes through GraphQL, which the cloud sandbox's proxy
# refuses, and the REST form counted as an opened PR when run as the shell
# command (#1239, session B). The payload is written beside the
# body file, so the command line stays one short word per field.
host_pr_create_cmd() { # <head> <base> <title> <body-file> <issue>
  local payload=${4%.md}.json c
  jq -n --arg h "$1" --arg b "$2" --arg t "$3" --rawfile body "$4" \
    '{head: $h, base: $b, title: $t, body: ($body | sub("\n+$"; "")), draft: false}' > "$payload" || return 1
  c=$(printf 'gh api -X POST %q --input %q --jq .html_url' "$R/pulls" "$payload")
  jq -n --arg c "$c" '{command: $c}'
}

host_pr_get() {
  api "$R/pulls/$1" --jq '{number, url: .html_url, title, body: (.body // ""),
    head_sha: .head.sha, head_ref: .head.ref, base_ref: .base.ref, draft, created_at,
    state: (if .merged then "merged" elif .state == "open" then "open" else "closed" end),
    mergeable: (if .mergeable_state == "dirty" then "conflict"
                elif .mergeable == true then "clean" else "unknown" end),
    fork: (if .head.repo.full_name == .base.repo.full_name then null
           else {repo: (.head.repo.full_name // "a deleted fork"), maintainer_edits: (.maintainer_can_modify // false)} end)}'
}

# `tojson`, because gh's --jq prints a null result as an empty line, not `null`,
# and a branch with no PR yet must answer the contract's `null` (#1239).
host_pr_for_branch() { # <branch>
  # paged: per_page=1 sorted newest first: only the branch's latest PR is wanted
  api "$R/pulls" -X GET -f state=all -f "head=$SHIP_OWNER:$1" -f sort=created -f direction=desc -f per_page=1 \
    --jq 'first | if . == null then null else {number, state: (if .merged_at != null then "merged" elif .state == "open" then "open" else "closed" end),
      head_sha: .head.sha} end | tojson'
}

# Check runs plus classic commit statuses, each source kept apart: GitHub's
# required checks grade the two separately, so a name in both answers one row
# from each and needs both green (#1343). Among check runs of one name, the
# latest is the latest created, by id: a cancellation can complete after its
# successor started, so a time rule prefers the cancelled row. The combined-status
# endpoint answers one row per context itself, across pages.
# A `cancelled` check run whose workflow has a newer workflow run on this head was
# superseded by its concurrency group, and its successor can have no check run
# yet (#394): it reads `pending` until the successor's own row outranks it by id.
# A successor is a newer run still going, or one that wrote a row of this name.
# One cancelled with no successor, or no workflow behind it, is a failure.
host_pr_checks() { # <pr> <head_sha>
  local sha=$2 runs statuses wruns='[]'
  runs=$(api "$R/commits/$sha/check-runs" --paginate --jq '.check_runs[] | {id, name,
      suite: .check_suite.id, cancelled: (.conclusion == "cancelled"),
      status: (if .status != "completed" then "pending"
               elif (.conclusion | IN("success","neutral","skipped")) then "success"
               else "failure" end)}' | jq -s .) || return 1
  if jq -e 'any(.[]; .cancelled)' <<<"$runs" >/dev/null; then
    wruns=$(api "$R/actions/runs?head_sha=$sha&per_page=100" --paginate \
      --jq '.workflow_runs[] | {id, workflow_id, suite: .check_suite_id, done: (.status == "completed")}' | jq -s .) || return 1
  fi
  statuses=$(api "$R/commits/$sha/status?per_page=100" --paginate --jq '.statuses[] | {name: .context,
      status: (if .state == "success" then "success" elif .state == "pending" then "pending" else "failure" end)}' | jq -s .) || return 1
  jq -n --argjson a "$runs" --argjson b "$statuses" --argjson wruns "$wruns" '
    def superseded: . as $r | ($wruns | map(select(.suite == $r.suite)) | first) as $w
      | $w != null and any($wruns[]; .workflow_id == $w.workflow_id and .id > $w.id
          and ((.done | not) or (.suite as $s | any($a[]; .suite == $s and .name == $r.name))));
    ($a | map(if .cancelled and superseded then .status = "pending" else . end)
        | group_by(.name) | map(max_by(.id) | {name, status})) + $b'
}

# The re-runnable job behind a check: an Actions job's id is its check run's id,
# so the latest check run of that name on the head names the job, and the job
# names its workflow run and that run's attempt (run_attempt, 1 until a re-run of
# any job of the run: a re-run copies the others into the new attempt). A check run
# some other app wrote is no Actions job, and its id would 404 on the jobs
# routes, so it answers nulls rather than failing: there is nothing to re-run,
# which is not the host being down. Nor is one that did not fail: its name can
# fail on a commit status alone, which no job re-run turns green. The log is a courtesy for the run reading
# why the check failed, so a log that cannot be read (expired, still running)
# leaves log_tail null and does not fail the call.
host_check_job() { # <pr> <head_sha> <name>
  local cr id job log esc bel
  esc=$(printf '\033') bel=$(printf '\007')
  # paged: the check_name filter leaves that one check's reruns, and max_by(.id) wants the newest
  cr=$(api "$R/commits/$2/check-runs" -X GET -f "check_name=$3" -f per_page=100 \
    --jq '.check_runs | max_by(.id) // empty | {id, actions: (.app.slug == "github-actions"), failed: (.conclusion | IN(null, "success", "neutral", "skipped") | not)}') || return 1
  [ -n "$cr" ] || return 1
  if ! jq -e '.actions and .failed' <<<"$cr" >/dev/null; then
    printf '{"run_id":null,"attempt":null,"log_tail":null}\n'; return 0
  fi
  id=$(jq -r .id <<<"$cr")
  job=$(api "$R/actions/jobs/$id" --jq '{run_id, attempt: .run_attempt}') || return 1
  # A job log carries colour codes, which the endpoint refuses to hand over
  # unless asked; they are stripped (CSI, then OSC ended by BEL; the C locale,
  # since `[@-~]` is no byte range in a UTF-8 one) so the tail is
  # text and not escapes inside a JSON string.
  if log=$(api "$R/actions/jobs/$id/logs" --allow-escape-sequences 2>/dev/null); then
    log=$(printf '%s\n' "$log" | tail -n 40 | LC_ALL=C sed -e "s/$esc\][^$bel]*$bel//g" -e "s/$esc\[[0-9;?]*[@-~]//g")
  else log=; fi
  jq -n --argjson j "$job" --arg l "$log" \
    '$j + {log_tail: (if $l == "" then null else $l end)}'
}
# Re-runs the workflow run's failed jobs and the jobs that depend on them; the
# rest keep their results. Not one job at a time: the first such re-run puts the
# whole run in progress, and GitHub refuses the next with a 403. Nothing on
# success, the status on failure, like every write.
host_check_rerun() { _gh_write -X POST "$R/actions/runs/$1/rerun-failed-jobs"; } # <run_id>

# `on_head` is keyed to the current head (a review on an older commit does not
# count), which poll-pr's default head rule reads; `all` carries every round
# across heads, for its --since rule. Every review stays in the two lists with
# its body, a reviewer's reply to one thread and a quota notice included, so the
# run can see what it is waiting on; which of them is a round is
# `SHIP_SUBSTANTIVE`'s grade, applied in poll-pr.
_gh_reviews_projection="$SHIP_REVIEW_CLIP"'
    def row: . as $r | {id: (.id | tostring), login: .user.login,
      state: (if .state == "APPROVED" then "approved" elif .state == "CHANGES_REQUESTED" then "changes" else "comment" end),
      commit_id: (.commit_id // null), submitted_at, body: ((.body // "") | clip($r.id))};
    {on_head: [.[] | select(.commit_id == $sha) | row], all: [.[] | row], total: length}'
# The two paged collections a poll pass reads more than once, one raw object per
# line: each reader projects its own fields.
_gh_pr_reviews_raw()  { ship_pass_read reviews api "$R/pulls/$1/reviews" --paginate --jq '.[]'; }
_gh_pr_comments_raw() { ship_pass_read comments api "$R/issues/$1/comments?per_page=100" --paginate --jq '.[]'; }
host_pr_reviews() { # <pr> <head_sha> [<full-ids-json>]
  _gh_pr_reviews_raw "$1" \
    | jq -s --arg sha "$2" --argjson full "${3:-[]}" "$_gh_reviews_projection"
}

_threads_query='query($o:String!,$r:String!,$n:Int!,$after:String){
  repository(owner:$o,name:$r){ pullRequest(number:$n){
    reviewThreads(first:100, after:$after){
      pageInfo{hasNextPage endCursor}
      nodes{ id isResolved isOutdated path
        comments(first:1){ nodes{ databaseId author{login} body url } }
        mine: comments(last:100){ nodes{ viewerDidAuthor } }
        latest: comments(last:1){ nodes{ body viewerDidAuthor } } } } } } }'
# A thread's id, on both paths, is its root review comment's REST id as a
# string: the id the reply route posts to and the `ccr` routes key on; REST
# routes take it, where they cannot take GraphQL's node id. On this path a
# thread whose root was deleted takes its next comment's id. The GraphQL rows
# also carry `node`, the thread's node id, which resolveReviewThread needs and
# host_pr_threads drops.
# Returns 3 where GraphQL was refused (see `gql`), 1 on any other failure.
_gh_threads_gql() { # <pr>
  local after=null page out='[]' rc
  while :; do
    # shellcheck disable=SC2046  # deliberate: the optional `-F after=<cursor>` pair must split
    page=$(gql -f query="$_threads_query" -F o="$SHIP_OWNER" -F r="$SHIP_REPO" -F n="$1" \
      $([ "$after" != null ] && printf -- '-F after=%s' "$after") \
      --jq '.data.repository.pullRequest.reviewThreads'); rc=$?
    [ "$rc" -eq 0 ] || { [ "$rc" -eq 3 ] && return 3; return 1; }
    out=$(jq --argjson p "$page" --arg m "$SHIP_COMMENT_MARKER" '. + [$p.nodes[] | select(.comments.nodes[0] != null)
      | {id: (.comments.nodes[0].databaseId | tostring), comment_id: .comments.nodes[0].databaseId,
      resolved: .isResolved, outdated: .isOutdated, path,
      replied: ([.mine.nodes[] | select(.viewerDidAuthor)] | length > 0),
      ship_last: ((.latest.nodes[0] // {}) | .viewerDidAuthor == true and (.body // "" | contains($m))),
      author: .comments.nodes[0].author.login, writer: null, body: .comments.nodes[0].body, url: .comments.nodes[0].url,
      node: .id}]' <<<"$out")
    [ "$(jq -r .pageInfo.hasNextPage <<<"$page")" = true ] || break
    after=$(jq -r .pageInfo.endCursor <<<"$page")
  done
  printf '%s\n' "$out"
}
# The REST path, taken when the proxy refuses GraphQL: the proxy's thread list
# carries each thread's state, path and `comment_ids` but no body or author, so
# the PR's review comments, joined on id, supply the rest. `author` is the REST
# login, which keeps a bot's `[bot]` suffix where GraphQL drops it.
_gh_threads_ccr() { # <pr>
  local threads comments me
  threads=$(api "$R/pulls/$1/ccr/review_threads" --paginate --jq '.[]' | jq -s .) || return 1
  comments=$(api "$R/pulls/$1/comments?per_page=100" --paginate \
    --jq '.[] | {id, login: .user.login, body, url: .html_url}' | jq -s .) || return 1
  me=$(host_identity) || return 1
  jq -n --argjson t "$threads" --argjson c "$comments" --arg me "$me" --arg m "$SHIP_COMMENT_MARKER" '
    (reduce $c[] as $x ({}; .[$x.id | tostring] = $x)) as $by
    | [$t[] | select((.comment_ids | length) > 0) | ($by[.comment_ids[0] | tostring] // {}) as $root
       | {id: (.comment_ids[0] | tostring), comment_id: .comment_ids[0], resolved, outdated, path,
          replied: any(.comment_ids[]; $by[tostring].login == $me),
          ship_last: ($by[.comment_ids | max | tostring] // {} | .login == $me and (.body // "" | contains($m))),
          author: $root.login, writer: null, body: $root.body, url: $root.url}]'
}
host_pr_threads() { # <pr> [ungraded]
  local out rc
  out=$(_gh_threads_gql "$1"); rc=$?
  case $rc in
    0) out=$(jq 'map(del(.node))' <<<"$out") ;;
    3) out=$(_gh_threads_ccr "$1") || return 1 ;;
    *) return 1 ;;
  esac
  _gh_writers "${2:-}" <<<"$out"
}

# The awaited login's own account of a round it has not delivered. A reviewer
# states it either as a review of its own or as a PR comment (Copilot did the
# former on PR #154, three times), so both surfaces merge into one time-sorted
# list and the latest notice wins whichever way it arrived.
# The login is compared through `SHIP_LOGIN_NORM`, so a `Login:` typed
# in another case cannot land rounds here and report blocked nowhere.
# The notice carries the time its row was posted, which is what poll-pr's since
# rule reads for a comment (#256).
_gh_blocked_select="$SHIP_BLOCKED_NOTICE$SHIP_LOGIN_NORM"'
  [sort_by(.at)[] | select((.login | norm) == ($l | norm)) | .at as $at
   | (.body // "") | notice_lines | {line: ., at: $at}]
  | last // null'
# A PR's conversation comments are its issue's on this host.
host_pr_comments() { host_issue_comments "$1"; }
# The repository activity API keeps each update to a branch with its `after` sha
# and its own time, newest first; a commit's dates are when it was made, which
# can be long before the push. No activity_type filter: a branch's first push is
# logged as `branch_creation`, and a force push as `force_push`.
host_pr_pushed_at() { # <pr> <head_ref> <head_sha>
  local t
  # paged: newest first: the push of the head sha is among the latest pushes of its branch
  t=$(api "$R/activity" -X GET -f "ref=refs/heads/$2" -f per_page=100 \
    | jq -r --arg s "$3" '[.[] | select(.after == $s)] | first | .timestamp // empty') || return 1
  [ -n "$t" ] && printf '%s\n' "$t"
}

host_pr_reviewer_blocked() { # <pr> <login>
  { _gh_pr_comments_raw "$1"; _gh_pr_reviews_raw "$1"; } \
    | jq -s --arg l "$2" 'map({login: .user.login, body, at: (.submitted_at // .created_at)}) | '"$_gh_blocked_select"
}

# What GitHub itself enforces on <branch>, read-only. Two sources, both needed:
# the classic branch protection and the rulesets that apply to the branch. A
# source that cannot be read makes the fields it feeds `unknown`, never none:
# the classic read answers 404 both for "Branch not protected" (the only 404
# that means none) and for a protected branch the token cannot administer (a
# bare "Not Found"), and a free private repo answers 403. gh's message is the
# only thing that tells them apart, so the classic read keeps its stderr. A
# ruleset's bypass actors are not in the rules read, so a ruleset-only answer
# leaves `bypass` unknown. `copilot_code_review` gates no merge.
host_branch_protections() { # <branch>
  local b=$1 cls rules err e; err=$(mktemp); trap 'rm -f "$err"; trap - RETURN' RETURN
  # `@uri` and `--paginate`, as host_copilot_review_on_push reads the same rules:
  # a slash in the name addresses another route, and a rule on page two read as
  # absent would turn a protected branch into none.
  e=$(jq -rn --arg b "$b" '$b | @uri') || return 1
  if cls=$(api "$R/branches/$e/protection" 2>"$err"); then :
  elif grep -q 'Branch not protected' "$err"; then cls=null
  else cls=unknown; fi
  if rules=$(api "$R/rules/branches/$e" --paginate --jq '.[]' 2>/dev/null); then rules=$(jq -s -c . <<<"$rules"); else rules=unknown; fi
  jq -n --arg b "$b" --arg c "$cls" --arg r "$rules" '
    def src: if . == "unknown" then "unknown" else fromjson end;
    ($c | src) as $cls | ($r | src) as $rules
    | ([$rules | arrays[] | select(.type != "copilot_code_review")]) as $rr
    | ($cls != "unknown" and $cls != null) as $classic
    | (if $classic or ($rr | length) > 0 then "yes"
       elif $cls == null and $rules != "unknown" then "no" else "unknown" end) as $p
    | ($cls == "unknown" or $rules == "unknown") as $blind
    | {branch: $b, protected: $p,
       required_checks: (if $p == "no" then [] elif $blind then "unknown" else
         [($cls | objects | .required_status_checks | (.checks[]?.context, .contexts[]?)),
          ($rr[] | select(.type == "required_status_checks") | .parameters.required_status_checks[]?.context)] | unique end),
       required_reviews: (if $p == "no" then 0 elif $blind then "unknown" else
         [0, ($cls | objects | .required_pull_request_reviews.required_approving_review_count // 0),
          ($rr[] | select(.type == "pull_request") | .parameters.required_approving_review_count // 0)] | max end),
       bypass: (if $p == "no" then "n/a" elif $blind or ($rr | length) > 0 then "unknown"
                elif $cls.enforce_admins.enabled and (($cls.required_pull_request_reviews.bypass_pull_request_allowances // {}) | [.users[]?, .teams[]?, .apps[]?] | length == 0) then "no" else "yes" end)}'
}
