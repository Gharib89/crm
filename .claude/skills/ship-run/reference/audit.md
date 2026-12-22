# The audit run

## Contents

- [Before phase 0](#before-phase-0)
- [Phase 0: admission and the worktree](#phase-0-admission-and-the-worktree)
- [Phase 1: the gate read](#phase-1-the-gate-read)
- [Phases 2 to 5: the PR's whole diff](#phases-2-to-5-the-prs-whole-diff)
- [Phase 6: the same PR](#phase-6-the-same-pr)
- [Phase 7: reviewers](#phase-7-reviewers)
- [Phases 8 and 9: the gate and the merge](#phases-8-and-9-the-gate-and-the-merge)
- [Report-only: a head the audit cannot push to](#report-only-a-head-the-audit-cannot-push-to)

`/ship-run --audit <pr>` takes a **contributor PR**, one someone else opened,
by hand or through a Ship run on another machine, to the merge gate and, on the
owner's "merge", through it. It is attended only, takes no issue number, and
holds no claim: the contributor's run holds the issue. Its issue argument to
every mechanic that takes one is `none`, and its Run file is keyed by the slug
`audit-pr-<pr>`, `<where>` being `--issue audit-pr-<pr>`. Given an issue number,
free text or `--unattended` too, call `preflight <issue|none> --audit <pr>
[--unattended]` as given: it refuses with an `audit refused: <why>` error, the
stop, before any other call.

The ten phases run as SKILL.md has them; this file lists only what changes, and
a replacement step satisfies any `Done when:` naming the step it replaces.

## Before phase 0

`run-file init audit-pr-<pr> --from-profile`. A fresh Run file holds no
`Round:` line, so each reviewer's `Cap:` starts unspent: the contributor's
rounds read a head this audit changes. Where the PR closes an issue, its
`read-issue` (a read that claims nothing) supplies the criteria, each added with
`run-file note Criteria <text>`.

## Phase 0: admission and the worktree

`preflight --audit <pr>` in place of `preflight <issue>`. On `ok`, its `audit`
names `{pr, slug, branch, head_sha, base_ref, push, push_detail}`; a `not
auditable: <detail>` reason stops the run before any change. Then `isolate
--audit <pr> <audit.branch>` with a `--carry` per profile `Carry:` file: it
checks the PR's branch out into the worktree `audit-pr-<pr>`, reusing one that
is clean at the PR's head. With `audit.push` false, a fork's head, the run is
[report-only](#report-only-a-head-the-audit-cannot-push-to) and adds
`--report-only`.

In the worktree, before anything the audit starts, `audit-ledger before --issue
audit-pr-<pr>` snapshots the machine for the **audit ledger**: containers,
volumes and networks, TCP listeners, processes whose working directory is the
worktree, running emulators and untracked worktree files. A listing it names
`unavailable` (no `docker`, say) records nothing for that kind, so name it in
the summary as unwatched.

Then **keep parallel audits apart**: `audit-ledger recipe --issue
audit-pr-<pr>` runs the profile's **audit isolation recipe** and records what
it created in the ledger. Its answer's `recipe` null means the profile has
none: before a live check or suite uses a shared resource (a local database
stack, an emulator), take its lock with `audit-ledger lock <resource> --issue
audit-pr-<pr>`, the word being the resource's own name (the stack's compose
project, the emulator's adb serial) so every audit on the machine names it
alike, under a command time limit above its `--wait` (default 300 seconds).
`unlock` releases it once the audit is done with the resource, and `clean`
releases any still held. An answer's `broke` holds the old holder of a stale
lock it broke (its session gone): name that audit in the summary. A lock
another audit holds makes this one wait; a refusal past the bound names the
holder: stop and ask the owner, naming it, whether to wait longer or end that
audit.

## Phase 1: the gate read

No claim. Read the PR's gate, recording each item with `run-file note "Audit
gate" "<item>: <value>"`:

- **State**: `read-pr <pr>`'s `state`, `mergeable` and `head_sha`.
- **Behind the base**: `base-fresh --base origin/<base_ref>` in the worktree,
  its `behind`.
- **CI legs**: `poll-pr <pr> --brief`'s checks, each a leg the profile's `## CI`
  `Legs:` names, a skip its `No-checks legal:` admits (an expected skip), or
  neither.
- **Threads**: the same poll's unresolved threads.
- **Rounds used and missing reviewers**: its reviews per `## Reviewers` login,
  and each reviewer with no round on the PR.
- **Commits after the last review**: `git log <reviewed sha>..<head>` from the
  commit the latest review read. Read each such commit's diff before any proof
  runs, and record what it changes.

Behind its base, **catch up**: merge the base in (`git merge
origin/<base_ref>`, never a rebase), repair conflicts and what the merge
breaks, commit, and push with `open-pr none --rework`, so the local proof runs
on the head the PR shows.

## Phases 2 to 5: the PR's whole diff

The PR's change is the audit's subject, so every phase reads the three-dot diff
`origin/<base_ref>...HEAD`, not the audit's own commits alone. Phase 2 fixes
each finding test-first on the PR's branch. Phase 3 runs every Verification
whose `Applies when:` or `Paths:` matches that diff, the checks CI skips on a PR
among them. Phase 5 runs the full local gate on the head. A check it reports
`deferred-to-ci` waits for phase 8's `ci-wait`, unless CI skips its leg. Run
each CI leg the gate read found skipped under `No-checks legal:` (an e2e suite
CI runs only off a PR) locally on the head, whatever the diff touches, as a
**suite**, `run-file suite <name> --issue audit-pr-<pr> -- <command>`: a first
pass records `pass`; a failure re-runs once, the failed run its warm-up: a
re-run pass records `flaky`, a second failure `break`, which the stop table
governs. Record each other result with `run-file note Verification`.

After each live check and each suite, `audit-ledger after --issue
audit-pr-<pr>` adds what appeared since the baseline to the ledger, and an
applied Verification adds its `Teardown:` items with `audit-ledger teardown
<verification> --issue audit-pr-<pr>`: what the check creates that no snapshot
sees, each with the executable that undoes it. An item with none (a migration on
a shared database) is a `Weigh:` line now, since nothing undoes it; cleanup
lists it again under `cannot_undo`.

## Phase 6: the same PR

`open-pr none --rework` pushes the audit's commits to the PR's branch and
answers with the PR, creating none. Leave the contributor's title and body, and
skip `reflect`.

## Phase 7: reviewers

Rounds run as a rework's do, `created_at` null: an `on-request` reviewer's round
1 skips the poll for a round the host opened unbidden, and an `auto-once`
reviewer exits `not reviewed: auto-once round spent by the contributor's run`.

## Phases 8 and 9: the gate and the merge

`ci-wait <pr> --save audit-pr-<pr>`, with `--rerun-failed` once on a red leg
that looks flaky, then `ci-wait` again. Its `green`, with every other check on
that head green and no leg missing, proves the `deferred-to-ci` checks. Then
`base-fresh --base origin/<base_ref>`: a base that moved during the audit (a
sibling PR merged) is caught up as phase 1 does; then re-run the local gate on
the new head, each suite CI skips in the `run-file suite` form above, and
`ci-wait`, until `base-fresh` answers `fresh` (each call passes the same base).
Read `gate summary <pr>`: each `held_by` entry opening `verification <name>:
pass at` or `verification <name>: owed` is a live check to run on this head and
record with `close 3 --result <name>=<word> --issue audit-pr-<pr>`, and each
opening `suite <name>` is a suite to re-run in that form. Post the summary with
`comment-pr <pr> --body-file`, naming the gate read, each commit the audit
pushed and each `flaky` suite, and stop at the gate.

The summary carries an **audit section** after its Clean gate line, `gate
summary`'s `audit` lines: **Blockers** (`blockers_line`), **To weigh before
merging** (`weigh_line`, each flaky suite among them) and **Stays on the
machine** (`stays_line`). Record each entry as the run meets it, `run-file note
Audit "<Label>: <text>" --issue audit-pr-<pr>`: `Blocker:` a finding the audit
could not settle, `Weigh:` what the owner should weigh though nothing holds the
merge (a migration a revert does not undo), `Stays:` each **audit ledger**
entry the owner chose to keep. Before posting, show
the owner `audit-ledger list --issue audit-pr-<pr>` and mark each entry they
keep (a secret saved to an env file, say) with `audit-ledger keep <entry>
--issue audit-pr-<pr>`: their "merge" approves removing the rest.

On a non-null `handoff` in the `gate summary` answer, the summary ends on its
`closing_line` and who merges, per its `remedy`, and says that the owner's word
that the PR is merged approves removing the unkept ledger entries. Stop there
with its `reason`, asking for no "merge"; on that word, run steps 2 to 5,
`merge` finishing an already merged PR with no admission.

A `stale-base` refusal from `merge` below takes the same catch-up before the
owner is asked again. On the owner's "merge":

1. `run-file gate admit human --head <head> --issue audit-pr-<pr>` at the
   reviewed head.
2. `merge <pr> none <head> --run audit-pr-<pr> --worktree <worktree>`.
3. `read-pr <pr>` answers `state: merged`, the REST read that the merge landed.
4. `audit-ledger clean --issue audit-pr-<pr>`, with `--closes <issue>` where
   the PR closes one, run in the worktree: it removes every entry not kept,
   unassigns the contributor run's claim and strips the triage role labels from
   that issue. Report its `removed`, `kept` and `cannot_undo` lists and any
   `issue.error` to the owner
   as the audit's last word on the machine; on exit 1, which names what did not
   come off, report it and still run step 5. A kept `file:` entry lives in the
   worktree step 5 removes: copy it where the owner says first.
5. `cleanup none <branch>`, `isolate`'s `branch`, which removes the audit's
   worktree and its local branch, from outside the worktree.

## Report-only: a head the audit cannot push to

`audit.push` false means ship cannot push to the PR's head branch: it sits on a
fork, and ship pushes only to origin's branches, whatever the fork's maintainer
edits setting (`push_detail` names the fork and that setting). The audit runs
every phase above but **pushes nothing**: phase 1's and phase 8's catch-up skip
the push and the `ci-wait` re-run, and the summary names no pushed commit.

- `isolate --audit <pr> <audit.branch> --report-only` fetches the PR's head
  from the host's PR ref (`refs/pull/<pr>/head`) onto the local branch
  `audit-pr-<pr>`, tracking nothing. A host that serves no such ref (Azure
  DevOps) stops `no PR head on origin`.
- Behind its base, the catch-up merge is made on a detached HEAD (`git switch
  --detach`, then the merge), so the proof runs on the head as it would land
  while `audit-pr-<pr>` stays at the PR's head; `git switch audit-pr-<pr>` after
  the proof. `merge` refuses a head behind its base `stale-base`, and only the
  contributor can merge the base in, so record `Blocker: behind <base> by <n>:
  the contributor merges the base in, then the audit reads the new head`. CI
  never runs on that local merge: the CI legs on the contributor's new head
  prove its `deferred-to-ci` checks. To read that new head, re-run the same
  `isolate`: it fast-forwards the clean worktree to it.
- Each finding that holds, the audit's own and a reviewer's, is not fixed: post
  it with `post-thread <pr> <path> <line> --body-file <file>`, one call per
  finding on a line the PR's diff shows, and record `Blocker: <finding>
  (<url>)`. A finding on no such line (an unchanged line, a file the PR leaves
  alone, or one the local base merge causes), or one `post-thread` answers
  `status` 422, gets no thread: record it as `Blocker: <finding>` alone. A
  reviewer's finding already in a thread takes a `reply-thread` saying the
  finding holds, and the thread is left unresolved.
- `run-file skip 6 "report-only: nothing to push"`; `open-pr` is never run.
- The verdict is posted and the run stops at the gate as above. On the owner's
  "merge", the same five steps, `<head>` being `read-pr`'s `head_sha`, never
  the local catch-up merge. `merge` reads the fork off the PR: it deletes no
  branch on origin and keeps the merged head under `audit-pr-<pr>` for cleanup.
