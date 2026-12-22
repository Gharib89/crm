#!/usr/bin/env bash
# Ship library: the host adapter interface every adapter defines, up to the issue
# entries; lib/host-pr.sh carries the rest of the one contract comment.
# Sourced by ../_lib.sh, never run. Host detection and loading stay in
# ../_lib.sh; --repo targeting is in target.sh.

# Host adapter interface. Each mechanic sources exactly one of host/github.sh or
# host/ado.sh, chosen from the origin remote rather than from a flag. An adapter
# defines every function below and in lib/host-pr.sh, in that read vocabulary. An entry marked
# `(fails with {status})` prints {status} on failure where the adapter reports
# one, and the mechanic carries it into its verdict's `status`; `az` prints none,
# so the Azure DevOps adapter reads it from `az --debug` (`azw`), and `status:
# null` there means no answer came back.
#
# file may read it, which that repo's contract gate enforces.
#
#   host_tooling_reasons                 -> one missing-tool reason per line
#   host_tooling_install                 -> install the host CLI where absent; non-zero = could not
#   host_identity                        -> the login the claim is written as
#                                           (fails with {status}, which reaches a verdict only through
#                                           the GitHub writes that open with this read,
#                                           host_pr_comment and host_pr_reply_thread)
#   host_can_push                        -> true | false on GitHub; always unknown on Azure
#                                           DevOps, which has no cheap push probe
#   host_copilot_login                   -> the login `copilot_code_review` governs, or
#                                           nothing on Azure DevOps, which has no Copilot reviewer
#   host_copilot_review_on_push          -> true | false, whether a push to an open PR
#                                           draws a fresh Copilot round on the default
#                                           branch; non-zero and silent where the host
#                                           cannot answer (always, on Azure DevOps, which has
#                                           no such ruleset), which preflight warns on
#   host_issue_get <n>                   -> {number,title,body,state,is_pr,labels[],assignees[],created_at,url}
#   host_issue_comments <n> [ungraded]   -> [{author,body,created_at,writer}]
#                                           writer: true/false, null where the host cannot
#                                           answer (always, on Azure DevOps). `ungraded` is for a
#                                           caller that reads no grade: GitHub skips its
#                                           permission call per author and sends no `writer`
#   host_repo_recent_comments            -> [{author,body,created_at,issue}] the repository's
#                                           newest issue and PR comments, newest first, one
#                                           read of at most 100; issue is the number it sits
#                                           on. [] on Azure DevOps, which has no repo-wide
#                                           comment listing
#   host_issue_blockers_open <n>         -> [n, ...] open blockers; non-zero exit = query unavailable
#   host_issue_subissues_open <n>        -> [n, ...] open sub-issues; non-zero exit = unavailable
#   host_issue_linked_prs <n>            -> {closing:[{number,state}],
#                                           mentions:[{number,kind,state}]}
#                                           closing: live PRs whose body closes <n>; on Azure
#                                           DevOps, every live linked PR, since a linked PR
#                                           closes the work item on completion.
#                                           mentions: everything else that names it,
#                                           kind "pr" or "issue"; [] on Azure DevOps,
#                                           which records work-item links rather than
#                                           mentions.
#   host_issue_assign <n> <identity>
#   host_issue_unassign <n> <identity>
#   host_issue_add_label <n> <label>
#   host_issue_remove_label <n> <label>  (no-op success when absent)
#   host_issue_comment <n> <body>        (fails with {status}; on Azure DevOps, which reads
#                                           a failed post back before it reports, a read-back
#                                           that itself failed adds detail: "unavailable")
#   host_issue_close <n>
#   host_issue_create <title> <body-file> <label> -> {number,url}
#   host_issue_body <n>                  -> {body} the body as markdown. On Azure DevOps, a
#                                           description that is the one `<pre>` block
#                                           host_issue_create writes, unwrapped; any other
#                                           shape fails with {reason}.
#   host_issue_set_body <n> <body-file>  (fails with {status}); on Azure DevOps, written as
#                                           that one `<pre>` block.
#   host_issues_open                     -> [{number,title,url}] every open issue, newest first,
#                                           issues alone. Narrows only on Azure DevOps, where WIQL
#                                           refuses a set past 20000 rows, and says so on stderr
#                                           when it does.
