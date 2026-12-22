#!/usr/bin/env bash
# Azure DevOps adapter: pull request create, reads and comment. Sourced by ../ado.sh, never run.
# shellcheck disable=SC2034,SC2154 # variables the sourcing script sets and reads

# The work item is linked by --work-items, not by a line in the description, so
# the body goes out as written.
host_pr_create_body() { # <body-file> <issue>
  jq -n --rawfile b "$1" '{body: ($b | sub("\n+$"; ""))}'
}
# The description is read from the file inside the command, so the line stays
# short and the text goes to `az` as one argument, as the adapter sent it.
host_pr_create_cmd() { # <head> <base> <title> <body-file> <issue>
  local c
  c=$(printf 'az repos pr create --org %q --project %q --repository %q --source-branch %q --target-branch %q --title %q' \
    "$SHIP_ORG_URL" "$SHIP_PROJECT" "$SHIP_REPO" "$1" "$2" "$3")
  # `@<file>`: az reads an argument's value from the file, so the command holds
  # no `$(...)`, which a Bash permission check may refuse in an unattended run.
  c+=$(printf ' --description %q --draft false' "@$4")
  [ -z "$5" ] || c+=$(printf ' --work-items %q' "$5")
  jq -n --arg c "$c" '{command: $c}'
}
_pr_norm() {
  jq --arg u "$1" '{number: .pullRequestId, url: $u, title, body: (.description // ""),
    head_sha: .lastMergeSourceCommit.commitId, head_ref: (.sourceRefName | ltrimstr("refs/heads/")),
    base_ref: (.targetRefName | ltrimstr("refs/heads/")), draft: (.isDraft // false),
    state: (if .status == "completed" then "merged" elif .status == "active" then "open" else "closed" end),
    mergeable: (if .mergeStatus == "conflicts" then "conflict" elif .mergeStatus == "succeeded" then "clean" else "unknown" end),
    created_at: (.creationDate | if . == null then null else '"$_utc"' end),
    fork: (.forkSource | if . == null then null else {repo: (.repository.name // "a fork"), maintainer_edits: null} end)}'
}
host_pr_get() { azx repos pr show "${ORG[@]}" --id "$1" | _pr_norm "$(_pr_url "$1")"; }
host_pr_for_branch() {
  azx repos pr list "${PRJ[@]}" --repository "$SHIP_REPO" --source-branch "$1" --status all --top 1 \
    | jq 'first | if . == null then null else {number: .pullRequestId,
        state: (if .status == "completed" then "merged" elif .status == "active" then "open" else "closed" end),
        head_sha: .lastMergeSourceCommit.commitId} end'
}
# Policy evaluations (build validation, required reviewers) plus PR statuses.
host_pr_checks() { # <pr> <head_sha>
  local pol st
  pol=$(azx repos pr policy list "${ORG[@]}" --id "$1" | jq '[.[] | select(.configuration.isEnabled == true)
      | select(.status != "notApplicable")
      | {name: (.configuration.settings.displayName // .configuration.type.displayName),
         status: (if .status == "approved" then "success" elif (.status | IN("queued","running")) then "pending" else "failure" end)}]') || return 1
  # A status is re-posted per transition (queued → pending → final), so only the
  # newest row per context counts; notApplicable means "no check here", not red.
  st=$(invoke GET git pullRequestStatuses 7.1 --route-parameters project="$SHIP_PROJECT" repositoryId="$SHIP_REPO" pullRequestId="$1" \
      | jq '[.value[] | {name: ((.context.genre // "status") + "/" + .context.name), created: .creationDate,
         status: (if .state == "succeeded" then "success" elif .state == "notApplicable" then "skip"
                  elif (.state == null) or (.state | IN("pending","notSet")) then "pending" else "failure" end)}]
         | group_by(.name) | map(sort_by(.created) | last | del(.created)) | map(select(.status != "skip"))') || st='[]'
  # No collapse across rows by name: a policy and a status (or two policies that
  # fall back to one type name) can share a name, and the contract grades a name
  # green only when every row of it is success.
  jq -n --argjson a "$pol" --argjson b "$st" '$a + $b'
}
# Both the rounds and the threads of a poll pass, so the pass reads it once.
_threads_raw() { ship_pass_read threads invoke GET git pullRequestThreads 7.1 --route-parameters project="$SHIP_PROJECT" repositoryId="$SHIP_REPO" pullRequestId="$1"; }
# One thread, for the reply path: phase 7 replies per thread, so listing every
# thread on the PR once per reply is a walk this endpoint does not need.
_thread_raw() { invoke GET git pullRequestThreads 7.1 --route-parameters project="$SHIP_PROJECT" repositoryId="$SHIP_REPO" pullRequestId="$1" threadId="$2"; }
# {id, created} of the newest iteration: a push makes one, so "on the current
# head" means iteration == this id, or (for a PR-level thread with no iteration
# context, how a build-service reviewer posts) published after it was created.
_latest_iteration() {
  invoke GET git pullRequestIterations 7.1 --route-parameters project="$SHIP_PROJECT" repositoryId="$SHIP_REPO" pullRequestId="$1" \
    | jq '(.value | max_by(.id)) as $i | {id: ($i.id // 0), created: ($i.createdDate // "")}'
}
# A service identity (a build service) has an empty uniqueName; its displayName is the login then.
_comment_login='(.author | if (.uniqueName // "") != "" then .uniqueName else .displayName end)'
_author_login='(.comments[0] | '"$_comment_login"')'
# Votes are the review rows; a reviewer that only opened threads on the latest
# iteration counts as a comment review on the head. `on_head` is what poll-pr's
# default head rule reads; `all` carries every round across iterations, for its
# --since rule. Which rows are rounds is `SHIP_SUBSTANTIVE`'s grade, applied in
# poll-pr.
#
# A vote has no timestamp anywhere in the API, so its submitted_at is null: a
# vote is the reviewer's current state, not a timed event, and it cannot answer
# the question --since asks. It therefore appears in `all` and stays out of that
# rule's answer, which is why a reviewer who only votes lands under the head rule
# alone. `submitted_at` is emitted in one UTC spelling, because the API mixes
# two (publishedDate "...:28.343Z", creationDate "...:46.977591+00:00") and the
# adapter owes its caller one vocabulary.
_utc='(sub("\\.[0-9]+"; "") | sub("\\+00:00$"; "Z"))'
# `body` is the thread's own text: an Azure DevOps round has no review body of
# its own, so the round a reviewer wrote is the comment it opened. A vote has
# no text at all, hence "".
# `id` is the thread's own id, which is also what `poll-pr --full` names to
# read this round whole; a vote has no thread, hence null there.
# A thread is on the latest iteration when it compares against it, or, with no
# iteration context (a PR-level thread), was published at or after it. An
# iteration read that failed (id 0) puts no thread there: a failed read is never
# a verdict, and an empty `created` would place every PR-level thread on head.
_on_latest='($it.id > 0
             and ((.pullRequestThreadContext.iterationContext.secondComparingIteration == $it.id)
                  or (.pullRequestThreadContext == null
                      and (.publishedDate | '"$_utc"') >= ($it.created | '"$_utc"'))))'
# `commit_id` is the head the caller passed for a thread on the latest iteration,
# the one commit the API ties a round to; any other thread names none.
_review_row='(. as $r | {id: (.id | tostring), login: '"$_author_login"', state: "comment",
              commit_id: (if '"$_on_latest"' then $sha else null end),
              submitted_at: (.publishedDate | '"$_utc"'),
              body: ((.comments[0].content // "") | clip($r.id))})'
host_pr_reviews() { # <pr> <head_sha> [<full-ids-json>]
  local votes it raw rows
  votes=$(azx repos pr reviewer list "${ORG[@]}" --id "$1" | jq '[.[] | select(.vote != 0)
      | {id: null, login: .uniqueName, state: (if .vote > 0 then "approved" else "changes" end), commit_id: null, submitted_at: null, body: ""}]') || return 1
  it=$(_latest_iteration "$1") || it='{"id":0,"created":""}'
  raw=$(_threads_raw "$1") || raw='{"value":[]}'
  # `all` is not deduped by login: --since asks whether ANY round landed after a
  # time, so collapsing a reviewer's rounds could keep only the stale one.
  rows=$(jq --argjson it "$it" --arg sha "$2" --argjson full "${3:-[]}" "$SHIP_REVIEW_CLIP"'[.value[] | select(.isDeleted != true)
      | select(.comments[0].commentType != "system")]
    | {on_head: [.[] | select('"$_on_latest"') | '"$_review_row"'] | unique_by(.login),
       all: [.[] | '"$_review_row"']}' <<<"$raw") || rows='{"on_head":[],"all":[]}'
  jq -n --argjson v "$votes" --argjson r "$rows" \
    '{on_head: ($v + $r.on_head), all: ($v + $r.all), total: ($v + $r.on_head | length)}'
}
host_pr_threads() {
  local me
  me=$(host_identity) || return 1
  # Logins compare through `norm`: `az` and the tracker can spell one Entra
  # login in different case.
  _threads_raw "$1" | jq --arg me "$me" --arg m "$SHIP_COMMENT_MARKER" "$SHIP_LOGIN_NORM"'($me | norm) as $me | [.value[] | select(.isDeleted != true) | select(.comments[0].commentType != "system")
    | {id: (.id | tostring), resolved: (.status | IN("fixed","closed","wontFix","byDesign")),
       replied: ([.comments[] | select(('"$_comment_login"' // "" | norm) == $me)] | length > 0),
       ship_last: ([.comments[] | select(.commentType != "system" and .isDeleted != true)] | last // {}
         | ('"$_comment_login"' // "" | norm) == $me and (.content // "" | contains($m))),
       author: '"$_author_login"', writer: null, path: .threadContext.filePath, body: .comments[0].content}]'
}
# A PR comment is a PR-level thread here, one with no file context, so its
# first comment is the comment. `writer` is null for the reason host_issue_comments gives.
host_pr_comments() {
  _threads_raw "$1" | jq '[.value[] | select(.isDeleted != true) | select(.threadContext == null)
    | .comments[0] | select(.commentType != "system")
    | {author: '"$_comment_login"', body: (.content // ""), created_at: (.publishedDate | '"$_utc"'), writer: null}]'
}
# Each push makes an iteration carrying the pushed commit and its own time.
host_pr_pushed_at() { # <pr> <head_ref> <head_sha>
  local t
  t=$(invoke GET git pullRequestIterations 7.1 --route-parameters project="$SHIP_PROJECT" repositoryId="$SHIP_REPO" pullRequestId="$1" \
    | jq -r --arg s "$3" '[.value[] | select(.sourceRefCommit.commitId == $s)] | max_by(.id) | .createdDate // empty | '"$_utc") || return 1
  [ -n "$t" ] && printf '%s\n' "$t"
}
host_pr_reviewer_blocked() { echo null; }
# Azure DevOps records no time for a reviewer-add, so requested_at is the wall
# clock in the adapter's one UTC spelling, stamped before the call so a review
# that lands immediately still counts.
host_pr_request_review() { # <pr> <login>
  local ok=false rb now
  now=$(date -u +%Y-%m-%dT%H:%M:%SZ)
  azx repos pr reviewer add "${ORG[@]}" --id "$1" --reviewers "$2" >/dev/null && ok=true
  rb=$(azx repos pr reviewer list "${ORG[@]}" --id "$1" | jq '[.[] | .uniqueName, .displayName]') || rb='[]'
  jq -n --argjson ok "$ok" --argjson rb "$rb" --arg l "$2" --arg now "$now" \
    '{requested: ($ok and ([$rb[] | ascii_downcase] | index($l | ascii_downcase) != null)), readback: $rb, requested_at: $now}'
}
# Azure DevOps stamps request-review's `requested_at` off the wall clock and keeps
# no event to read it back from, so there is no instant to give.
host_pr_requested_at() { return 1; }
# _ado_thread_create <pr> <payload-file> <body-file> [<path>]: post the thread
# the payload holds and answer it, found again on a lost answer: the thread this
# identity opened with this body (on <path>, when given) since the attempt
# began, less SKEW. The host stamps publishedDate, so a local clock running
# ahead would drop a thread that landed and the retry would post it twice.
_ado_thread_create() {
  local pr=$1 f=$2 file=$3 path=${4:-} start; start=$(( $(date -u +%s) - SKEW ))
  _thread_post() { AZW_TRIES=1 invokew POST git pullRequestThreads 7.1 --route-parameters project="$SHIP_PROJECT" repositoryId="$SHIP_REPO" pullRequestId="$pr" --in-file "$f"; }
  _thread_find() {
    local me raw; me=$(host_identity) || return 1
    raw=$(_threads_raw "$pr") || return 1
    jq -e '.value | type == "array"' <<<"$raw" >/dev/null || return 1  # a read that answered nothing is no verdict
    jq --arg me "$me" --arg p "$path" --rawfile b "$file" --argjson s "$start" "$SHIP_LOGIN_NORM"'
      [.value[] | select(.comments[0].content == $b and ($p == "" or .threadContext.filePath == $p)
        and ((.comments[0].publishedDate // empty) | '"$_utc"' | fromdateiso8601) >= $s
        and ('"$_author_login"' // "" | norm) == ($me | norm))] | last | select(. != null)' <<<"$raw"
  }
  _ado_create_verify _thread_post _thread_find
}
# An active thread on a file line of the PR's current iteration (rightFile: the
# source side). Azure DevOps places it on the iteration it holds when it lands,
# so <head_sha> goes unused: the caller read it as that iteration's head.
host_pr_thread_create() { # <pr> <head_sha> <path> <line> <body-file>
  local pr=$1 path=/${3#/} line=$4 file=$5 f out; f=$(mktemp); trap 'rm -f "$f"; trap - RETURN' RETURN
  jq -n --rawfile b "$file" --arg p "$path" --argjson l "$line" '{comments: [{parentCommentId: 0, content: $b, commentType: 1}],
    status: "active", threadContext: {filePath: $p, rightFileStart: {line: $l, offset: 1}, rightFileEnd: {line: $l, offset: 1}}}' > "$f"
  out=$(_ado_thread_create "$pr" "$f" "$file" "$path") || { printf '%s\n' "$out"; return 1; }
  jq --arg u "$(_pr_url "$pr")" '{id: (.id | tostring), url: ($u + "?discussionId=" + (.id | tostring))}' <<<"$out"
}

# A closed thread: visible, and a comment-resolution policy reads it as settled.
host_pr_comment() { # <pr> <body-file>
  local pr=$1 file=$2 f out; f=$(mktemp); trap 'rm -f "$f"; trap - RETURN' RETURN
  jq -n --rawfile b "$file" '{comments: [{parentCommentId: 0, content: $b, commentType: 1}], status: "closed"}' > "$f"
  out=$(_ado_thread_create "$pr" "$f" "$file") || { printf '%s\n' "$out"; return 1; }
  # The comment's time comes off the POST response, so the window `poll-pr
  # --since` opens is bounded by the host's clock: a local clock running ahead
  # would strand the round. The thread's own publishedDate is the fallback.
  jq --arg u "$(_pr_url "$pr")" '{id: .id, url: ($u + "?discussionId=" + (.id | tostring)),
      created_at: ((.comments[0].publishedDate // .publishedDate) | if . then '"$_utc"' else null end)}' <<<"$out"
}
host_pr_set_body() { # <pr> <body-file>
  local f; f=$(mktemp); trap 'rm -f "$f"; trap - RETURN' RETURN
  jq -n --rawfile d "$2" '{description: $d}' > "$f"
  _pr_patch azw "$1" "$f"
}
host_pr_set_title() { # <pr> <title>
  local f; f=$(mktemp); trap 'rm -f "$f"; trap - RETURN' RETURN
  jq -n --arg t "$2" '{title: $t}' > "$f"
  _pr_patch azw "$1" "$f"
}

# What Azure DevOps branch policy enforces on <branch>, read-only. An empty
# policy list is the unprotected answer (there is no 404 here); a failed read is
# `unknown`, never none. Only enabled, blocking policies count. The repository's
# policies are read whole and matched to the branch here, because `az repos
# policy list --branch` is an exact refName match (its help says so) and would
# miss a policy scoped by prefix or to the default branch, which reads as none,
# the unsafe direction. Whether the caller may bypass them is a permission
# (PolicyExempt) this read does not evaluate, so `bypass` is `unknown` wherever
# a policy applies. Type ids: minimum reviewers fa4e907d-..., build 0609b952-...,
# status cbdc66da-....
host_branch_protections() { # <branch>
  local repo pol
  repo=$(azx repos show "${PRJ[@]}" --repository "$SHIP_REPO") \
    && jq -e '(.id | type == "string" and length > 0) and (.defaultBranch | type == "string" and length > 0)' <<<"$repo" >/dev/null \
    && pol=$(azx repos policy list "${PRJ[@]}" --repository-id "$(jq -er '.id' <<<"$repo")") \
    && jq -e 'type == "array" and all(.[]; (.isEnabled | type == "boolean") and
      (if .isEnabled then (.isBlocking | type == "boolean") else true end) and
      (if .isEnabled and .isBlocking then
        (.settings.scope | type == "array" and length > 0 and all(.[];
          (.repositoryId == null or (.repositoryId | type == "string" and length > 0)) and
          (.matchKind == "DefaultBranch" or ((.matchKind == "Exact" or .matchKind == "Prefix") and (.refName | type == "string" and length > 0)))))
       else true end))' <<<"$pol" >/dev/null \
    || { jq -n --arg b "$1" '{branch: $b, protected: "unknown", required_checks: "unknown", required_reviews: "unknown", bypass: "unknown"}'; return 0; }
  jq --arg b "$1" --arg rid "$(jq -r '.id' <<<"$repo")" --arg def "$(jq -r '.defaultBranch // ""' <<<"$repo")" '
    ("refs/heads/" + $b) as $ref
    | def applies: .settings.scope // [] | any(.[]; (.repositoryId == null or .repositoryId == $rid) and
        (if .matchKind == "Prefix" then (.refName as $n | $ref | startswith($n))
         elif .matchKind == "DefaultBranch" then $ref == $def
         else .refName == $ref end));
    [.[] | select(.isEnabled and .isBlocking and applies)] as $p
    | if any($p[]; (.type.id | type != "string" or length == 0) or
        (.type.id == "fa4e907d-c16b-4a4c-9dfa-4906e5d171dd" and
          (.settings.minimumApproverCount | type != "number" or . < 0 or floor != .))) then
      {branch: $b, protected: "unknown", required_checks: "unknown", required_reviews: "unknown", bypass: "unknown"}
    else {branch: $b,
    protected: (if ($p | length) > 0 then "yes" else "no" end),
    required_checks: [$p[] | select(.type.id | IN("0609b952-1397-4640-95ec-e00a01b2c241", "cbdc66da-9728-4af8-aada-9a5a32e4a226"))
      | .settings | (.displayName // .statusName // "unnamed required check")] | unique,
    required_reviews: ([0, ($p[] | select(.type.id == "fa4e907d-c16b-4a4c-9dfa-4906e5d171dd") | .settings.minimumApproverCount)] | max),
    bypass: (if ($p | length) > 0 then "unknown" else "n/a" end)} end' <<<"$pol"
}
