# Phase 4: docs-sync, the writing pass and the self-review

## Contents

- [Docs-sync and the writing pass](#docs-sync-and-the-writing-pass)
- [Triage and depth checks](#triage-and-depth-checks)
- [The self-review loop](#the-self-review-loop)
- [Evidence lines](#evidence-lines)

## Docs-sync and the writing pass

Docs first. **Docs-sync fires only
when the public surface or observable behavior changed**: bring the profile's
`Targets:` in line, folding the edits into this change, a tracker issue's as a
[drafted section](tracker-targets.md). Skip it for internal refactors, a bugfix
restoring documented behavior, test-only or tooling changes, and comments.

**The `writing-for-agents` pass has a trigger of its own**, firing even where
docs-sync is skipped: the diff touches a target on the profile's
`Agent-facing:` line. It reads every agent-facing file in the diff; human
prose takes the mechanical pass. With docs-sync's edits landed, dispatch this
pass with [round 1](#the-self-review-loop) in one turn.

## Triage and depth checks

**Auto-triage** every finding: harden rather than rip out capability, verify
nits against the pinned versions, reject known non-issues, fix the valid ones,
and note a one-line disposition per finding under `Evidence`. A finding that
amounts to another approach, a rare case or a small cost is a nit whatever
severity the reviewer wrote, and rarity alone never demotes a consequential
defect. A decline whose reason asserts how the code behaves ("the caller already
guards it") is worth a probe before it stands: `run-file probe <ref> --issue
<issue> -- <command>...`, `<ref>` naming the finding (no `: ` in it), runs the
command at the checkout top and writes what it printed as a `Probe:` line under
`## Evidence`, and output that does not bear the claim out turns the decline
into a fix. Two rails on rejecting: an assertion about **what exists in the
repo** is checked against `origin/HEAD` rather than the worktree, which may
predate a merge; and a finding's **evidence and its claim are separate**, so a
reviewer citing the wrong commit for a real primitive is still right.

Then read the diff against the depth checks in the coding-standards
file the Standards axis reads, and the sub-files it routes to, by their leading
words: a vocabulary the change extends, a rule-shaped prose change, new
pattern-matching code, a new test run with its fix reverted, a new refusal,
validator or recovery path, removed lines with no new home, a fix landed after
review, a diff that lowers the bar, a contract the change alters, a dependency
the change adds, and any the repo adds. How deep each goes is
judgment. Aids: `dropped-lines` lists removed blocks with no matching
added line; a new pattern matcher is worth cases that must be refused (a
near-miss token, quoted, indented, unbalanced and unreadable input); and a new
refusal, validator or recovery path owes its test a refused input, an asserted
exit status and red under a verdict-flipping mutant, which the fix-reverted run
misses.

## The self-review loop

Refactoring belongs to review, so it
repeats while it finds work. The bound is preflight's `self_review_cap`.

- **Round 1** is the phase's first dispatch: `code-review`'s two axes over the
  diff since `origin/HEAD`, Standards reading the profile's `## Coding
  standards` path and Spec the issue, each prompt leaving the suite to the local
  gate or CI; the `writing-for-agents` pass where it fired; and the depth checks
  above. Every fix any of them leads to is round 1's. The Spec axis, the pass
  and the depth checks run in round 1 only.
- **Round 2 and up** is one `code-review` subagent, Standards axis only, over
  the previous round's **fix-only diff**: write the head into the Run file
  before triaging round `<n>`, where a compaction cannot lose it, commit its
  fixes, and hand the next round `git diff <head>..HEAD`. It
  is dispatched with round 1's Standards prompt and triaged as round 1 is, only
  its diff and [Report file](context-discipline.md#the-run-file) changing.
- **The loop stops** at the first round whose fix-only diff is empty (no
  finding fixed: each declined, filed or linked, or none raised), or at the
  round the cap allows, its findings dispositioned in full.

Each round leaves `Round: self-review <n>: <text>` in the Run file (`run-file
note Evidence`), its outcome ending with its
fix-only diff's `--shortstat`, or `no change`, and the loop leaves
`Stop: self-review: <tree unchanged|cap at <sha>>`: `tree unchanged` when the
last round changed no file, even at the cap, and `cap at <sha>` when the rounds
reached it with the last fixes unread, `<sha>` the HEAD right after committing
the last round's fixes. That holds `run-file gate clean` until a host reviewer
reads them.

## Evidence lines

`run-file close 4` holds the loop's `Round:` and `Stop:` lines above, and each
test file the diff adds or changes to a `Reverted-fix:` line, which proves the
test fails on the old code; its refusal names what is missing, and the
self-review judges what it says.

- **The red line** is produced: `run-file prove <test> <path>... --issue
  <issue>` runs `revert-red` on committed state, so commit the test and the fix
  first, and on its exit 0 writes the line under `## Evidence`. It stands until
  its test or a listed path changes. A review-round fix's test still owes the
  `--fix` proof below.
  - Exit 1 means the test proves nothing: it stayed green (fix the test), or
    its red only names a file the fix added as missing (its stderr gives the
    route out).
  - A fix commit from a self-review round or a phase-7 round is proven alone
    with `--fix <fix commit>`: only that commit's own change to each path is
    taken out.
  - A subject new at its path cannot be reverted: use `--mutant <patch>`;
    confirm its recorded patch breaks behaviour, not loading (`exit`,
    syntax error).
  - A non-`.sh` test's command, after `--`, runs at a fresh worktree's top, or
    in its package with `--cwd`: `run-file prove pkg/test/a.test.js pkg/src.js
    --cwd pkg --issue 12 -- npx vitest run test/a.test.js`. Only `node_modules`
    comes along; install the rest: `bash -c '<install> && <runner> "./$0"'
    <test>` (`bun test` reads a bare path as a filter).
- **The `n/a` line**, `Reverted-fix: <test>: n/a: <reason>`, is attested,
  where there is no fix to revert, the test needs a
  database or service a fresh checkout cannot start, its runner cannot run that
  one file on its own, or it is already red before the revert.
