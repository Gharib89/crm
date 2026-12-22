# The unattended run

`--unattended` means no human is present for the run. Nothing here is a
different pipeline: the same ten phases, with three things fixed by the flag.

## What the flag changes

1. **Isolation is the clone.** `isolate ... --in-place`: fetch, branch from
   `origin/HEAD` in the current checkout, no worktree, no carried files.
2. **A blocked stop hands back.** Every stop in SKILL.md's table that reads
   "attended: ask" becomes `manage-issue <issue> handback "<reason>"`; for a
   `hand-off`, the reason carries the exact command the human would have run.
   The run then returns with the reason: a fire either reaches merge-ready or
   hands the issue back, and leaves no issue claimed and spinning. Admission is
   narrower too: `ready-for-human` is the stop `ready-for-human: attended only`.
3. **The merge gate posts and returns**, as
   [below](#the-merge-gate-post-to-the-pr-then-return) carries it.

Before any of it, **`prepare --unattended`**
([Preparation](../SKILL.md#argument-and-flags) has its steps), so a local
`/ship-run --unattended` reproduces a fire. Read the token through preflight's
`user` and repo reads, which are the proof; `gh auth status` reports the working
token as invalid behind the sandbox proxy.

The sandbox proxy refuses GitHub GraphQL, where review-thread state lives, and
that is no failure: the GitHub adapter switches to REST routes on that refusal,
so the thread mechanics work as they do outside the sandbox, and `threads:
"unavailable"` means the read failed on both paths.

## The lane with no issue: `/ship-run --unattended`

With no `<issue>`, ship runs the whole unattended lane before phase 0. It
writes nothing to the tracker until the claim in phase 1; the stops below
leave no trace on any issue.

1. **Prepare.** `prepare --unattended`, both steps before anything can be
   claimed. This `Bootstrap:` is sandbox-image repair for the repo's
   own stack, distinct from `## Worktree`'s, which runs in every lane after
   isolate.
2. **PR cap.** `list-prs --open`; at or above the profile's `PR cap:` (default
   3, `none` disables), stop `pr-queue-full`.
3. **Select.** `select`: the oldest open `ready-for-agent` issue with no
   assignee, no open blocker and no open sub-issue (a spec parent is never
   shipped as one PR). In a cloud sandbox it also passes over an issue carrying
   the profile's `Skip label:` (`## Cloud lane`), whose change a run there
   cannot verify. No candidate: stop `nothing-ready`, the one clean no-op.
   The host's blocker or sub-issue query exists and failed: stop
   `blockers-unavailable`.
4. **Run** phases 0 to 9 on the selected issue as
   `/ship-run <issue> --unattended`, skipping `prepare`, which is done.
5. **Report**: the PR link and the merge summary's location, or the stop
   reason verbatim.

The repo is derived from the clone's `origin` remote; no repo name is passed
anywhere.

## The merge gate: post to the PR, then return

First the final head's gate, as the attended lane runs it: `run-file gate read
--head <head_sha>`, and on `current: false` the re-run and record
[merge-gate.md](merge-gate.md#attended-post-then-wait), so the `Local gate`
item describes the head a human merges. A `fail` there takes phase 5's fix
loop; `unavailable` hands back
`local gate unavailable: <gates>` with the PR left open. Then `run-file gate
summary <pr> --issue <issue>`: its `Unmet criteria` and `Clean gate held by`
lines go into the summary, which ends
on its `closing_line`, the ready line only on a clean gate or one held by the
merge policy alone, which a human merges. An exit 2 still
answers `closing_line`; the summary carries the `error` above it. Then
`comment-pr <pr> --body-file` with the summary, `run-file close 9` with the task
set to the returned `mirror`, then **return** with the PR link and that closing
line. Do not wait, poll, or merge; the claim stays on the issue, which carries
the open PR, so later fires skip it until a human merges. A Ship defect's
draft is never filed from here, and the comment drops the "file defects" line:
it carries each draft verbatim under the command a human runs from a file they
save it to, `<skill folder>/ship-run/scripts/file-issue.sh --repo
Gharib89/skills --title "<title>" --body-file <file> --label needs-triage`,
`<skill folder>` the project skill folder.
