# The mechanics: what all of them have in common

## Contents

- [Which calls need a mechanic](#which-calls-need-a-mechanic)
- [Flags, exit codes and failed writes](#flags-exit-codes-and-failed-writes)
- [Section surgery](#section-surgery)
- [The vocabulary a read comes back in](#the-vocabulary-a-read-comes-back-in)
- [Waits past 540 s](#waits-past-540-s)

`scripts/` holds one executable per deterministic step, and not every one
touches the host: `run-file` writes only the run's own record. `SKILL.md` and
each phase's reference name its mechanics; this file says how every one
answers.

## Which calls need a mechanic

A **gating call**, which [SKILL.md](../SKILL.md#the-pipeline) defines, goes
through a mechanic, so create-then-verify, the host status on a failed write and
the same verdict from the same host state all hold. The gating calls are
preflight's admission, the claim and its labels (`manage-issue`), `read-issue`,
`base-fresh`, `poll-pr` and the review round it reads (`request-review`,
`reply-thread`, `resolve-thread`), `ci-wait`, `open-pr`, the PR's title and body
(`update-pr-title`, `update-pr-body`, `read-pr`), `merge`, the issue close,
`file-issue`, and `update-issue-body` with the tracker drafts, and the
unattended lane's `list-prs` and `select`.

A non-gating call a mechanic already covers (`reflect`, `comment-issue`,
`comment-pr`, `isolate`, `cleanup`) still runs through it. Any other host call
is a **direct call** the run makes itself, logged first with `run-file call
"<why>" --issue <issue> -- gh api ...`, which writes the line under the Run
file's `## Direct calls`. A direct call made in two runs, where this
run can see the other (an earlier unattended summary comment on this repo's PRs
lists it), is raised as a Ship note: it may earn a mechanic. Verification
scaffolding sits outside the rule: a scratch issue or scratch review thread a
`Run:` line sets up by hand, or a throwaway probe PR an acceptance criterion
asks for, with its pushes and CI cancels, closed unmerged before the merge gate.

## Flags, exit codes and failed writes

For a mechanic's flags and output, run `<base directory>/scripts/<mechanic>.sh
--help`: its usage line, then the fields its JSON carries, on stdout, exit 0,
before it loads a host adapter. Only the first
argument is read, so `poll-pr.sh 42 --help` is a poll of PR 42. A mechanic
acting for one reviewer (`poll-pr`, `request-review`) takes `--reviewer
<name>`, the `### <name>` heading under `## Reviewers`, and reads the rest off
that block.

Each prints one JSON verdict on stdout, a failing step's last 40 log lines on
stderr, and exits `0` ok, `1` the mechanic's own not-ok answer, `2` tooling
(`request-review` also `3`, a `Quota-check:` decline). A
malformed invocation is tooling: it prints `{"error": "<usage>"}` and exits 2.
Exit 1 is an answer, not always a fault: `nothing-ready` from `select` and a
closed `poll-pr` window are not red. Every exit-1 and exit-2 `error` is also
written to stderr, so a refusal shows there even when `| jq -r .field` over
stdout reads `null`.

A failed write to a PR body or title, a comment or a thread reply carries the
host's `status` beside its `error`: a 5xx or 429 outlasted the mechanic's own
backoff, so retrying is the fix; any other number is the request itself, so read
the body you sent; `null` is no HTTP answer at all, so look at the host or the
tooling in between. `file-issue` answers with the error alone, and its stderr
carries the host's message.

## Section surgery

`update-pr-body` and `update-issue-body` share one section surgery. A `## `
heading counts only at column 0, outside a fence and outside a `<details>`
record: a line opening on `<details>` or `<details ...>` at column 0 through its
matching line opening on `</details>`, nesting counted. The record's `## ` lines
are no section to `--section`, to `--preamble`'s boundary or to the `sections`
list. A section write replaces the section's prose and, by default in both
mechanics, carries every record in its old content through, verbatim and in
order, below the new content. `update-pr-body --section <name> --drop-records
--body-file <file>` skips that carry, so the body file is all the section keeps;
`update-issue-body` has none. A `## <name>` found only inside a record
is an absent section, created at the end.

## The vocabulary a read comes back in

Reads come back in one vocabulary on both hosts: checks
`pending|success|failure`, mergeable `clean|conflict|unknown`, review
`approved|changes|comment`, and threads as `resolved: true|false` per thread, or
the whole `threads` field as the string `"unavailable"` when the state could not
be read. A thread's
`id` is what `reply-thread` and `resolve-thread` take (on GitHub, the thread's
root review comment id, as a string).

## Waits past 540 s

**No call holds the tool past 540 s**, under the harness's 600 s limit on one
tool call. A `poll-pr` or `ci-wait` window that outlasts it answers `status:
"pending"` with a `cursor`, exit 1, and the same command plus `--cursor <c>`
resumes that window with its landing rule
and deadline; repeat until an answer arrives without `pending`. A pending answer
is not a closed window, so never read it as `silent`. Both waits hold for the
expected head, `--sha <sha>` else the worktree's `HEAD` when it is on the PR's
branch, so a read straight after a push never grades the previous head: a
`ci-wait` `timeout`, or a `poll-pr` `not_reviewed: unreachable` with `landed_by`
null, whose `head_sha` is not that head means the host never showed the push, so
confirm it landed, then re-run. Run either wait as a background command when
the run has other work meanwhile, its completion
notification resuming the run, and start phase 8's `ci-wait` that way at PR
open, alongside the first reviewer poll, since CI runs from there. Where the run
contract has it wait inside the turn, run each in the foreground.
