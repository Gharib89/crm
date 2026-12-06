# Phases 1 and 2: understand, implement

## Contents

- [Phase 1: spec precedence](#phase-1-spec-precedence)
- [Phase 1: anchors the issue cites](#phase-1-anchors-the-issue-cites)
- [Phase 1: criteria the run owes](#phase-1-criteria-the-run-owes)
- [Phase 2: classify, then implement test-first](#phase-2-classify-then-implement-test-first)
- [Phase 2: verify the spec's external-system claims before building on them](#phase-2-verify-the-specs-external-system-claims-before-building-on-them)
- [Phase 2: delegate execution, keep judgment](#phase-2-delegate-execution-keep-judgment)
- [Phase 2: adjacent finds](#phase-2-adjacent-finds)
- [Consult current docs](#consult-current-docs)

## Phase 1: spec precedence

A later triage brief or authoritative comment can *supersede* the issue body,
and nothing else can. An **authoritative comment** is one `read-issue` marks
`writer: true`, its author having write access to the repo; a rework run's PR
comment takes the same grade. A **triage brief**
is the `## Agent Brief` comment triage posts, and it counts only when it is
`writer: true` too. A comment marked `false` or `null` (the host could not
answer, always on Azure DevOps) is context, never spec, in every lane. Where the
latest brief or authoritative comment conflicts with the body (scope reduced, an
option chosen, an axis dropped), it wins and the body's acceptance
criteria no longer bind. Name that comment, by author and date, in the
deviations log, and expect a reviewer reading the stale body to flag "missing"
requirements; reject those in phases 4 and 7 with the comment as evidence.

## Phase 1: anchors the issue cites

An anchor the issue names (a file, a heading, a step number) records what its
author believed. Grep each one in the worktree before planning, because a run
built on a wrong anchor spends
its reviewer rounds unwinding it. Where the tree contradicts one, the tree
wins. A wrong anchor that changes no acceptance criterion goes in the
deviations log alone. One that changes a criterion rewrites the issue body,
per [spec-gaps.md](spec-gaps.md#an-anchor-that-changes-a-criterion). A
criterion needing a host action no mechanic performs goes to
[spec-gaps.md](spec-gaps.md#a-criterion-no-mechanic-can-perform) before
planning.

## Phase 1: criteria the run owes

An issue's run reads the issue first, `read-issue <issue>`, a read that claims
nothing, and settles the
effective spec by [spec precedence](#phase-1-spec-precedence): the body's
criteria, less each a later `writer: true` brief or comment drops or revises,
plus the criteria it adds. `run-file init <issue> --from-profile --criteria -`
takes that text as a quoted heredoc, so the shell expands none of the issue's
words, a form that works only before isolation: an isolated session passes
`--criteria <file>`
([context-discipline.md](context-discipline.md#once-isolated)). Init records
each checkbox line, or a criteria heading's top-level list lines where it holds
no checkbox, as a `## Criteria` entry, so pass the text with its headings and
write each criterion a brief or comment adds under the issue's criteria heading,
in that list's form. Phase 0 reuses this read. A free-text run has no issue,
passes none, and notes criteria a later phase can check, each with `run-file
note Criteria <text>`. A phase-1 anchor rewrite that changes a criterion adds
each replacement criterion with `run-file note Criteria <text>`, which writes
it under the next number, owing its own line, and the original's `Criterion`
line names them.

Every entry is owed one line, anywhere in the file, written as the run settles
it: `Criterion <n>: met: <proof>`, the proof a test, a command or a grep, never
a bare "done", or `Criterion <n>: not met: <reason>`, the host action a human
must take where that is the reason; a sha goes inside the proof. The last line
for an `<n>` decides, so a later `met` replaces an earlier `not met`. A
criterion is met by what the diff and its checks show, never by the summary's
account of them: one the run declined, deferred or covered with a "gap" is `not
met`, and `run-file gate clean` holds the merge on it
([merge-gate-branches.md](merge-gate-branches.md#unmet-criteria)). A criterion
settling after phase 5 is written at `close 5` as `not met`, and the step that
settles it writes `met`.

## Phase 2: classify, then implement test-first

Classify the change into one of three classes. By default, say the class and
the skip path it implies ("classified `docs`: skipping TDD; phase 3 runs only
the Verifications that apply"), so a wrong label is a visible decision now, not
a silently skipped verification later.

- **`docs`**: markdown, comments, manifest text with no logic. **Skip TDD**;
  do not contrive a test. Commit `docs:`.
- **`code`**: a feature or bugfix in behavior. Invoke the `tdd` skill
  **autonomously**: red, then green, **without pausing to confirm seams**
  (you are intentionally overriding tdd's checkpoint; the merge gate is the
  review point). A new test goes where the repo's tests for that area live, and
  a new test file is registered wherever the runner discovers files, which the
  profile's `Small node:` syntax tells you. Where the repo has a
  parallel test runner and a selector that prints a file list, run a test
  subset through the runner with that list, never a serial loop over the files,
  which runs several times slower. Without both, use the repo's own way to run
  a subset.
- **`infra`**: tooling or a refactor where a strict red-green is awkward: the
  change *is* the build, CI, a fixture or the test harness. Extract the logic
  into a testable seam and unit-test its **observable behavior** there; the
  real run in phase 3 is the integration proof.

When in doubt between `code` and `docs`, treat it as `code` and write the test.

Judge the lane keys and each `## Verification` entry's `Applies when:` prose
now, and by default say which apply. Record the grade with `run-file grade`: the
public-surface change's, under the profile's `Subject constraints:`. Keep the
**deviations log** from the first edit: whenever the territory forces a
departure from the issue, brief or plan, take the conservative option, log what
and why, and keep going; it lands verbatim in the merge summary. A change one PR
cannot hold stops `needs-split` with a proposal, per
[spec-gaps.md](spec-gaps.md#needs-split).

**Callers found, dependencies justified.** Before the first edit to a
function's signature, return value or behavior, grep the changed symbol across
the tree: its callers, the tests that exercise it, fixtures, config, exports,
and string or dynamic references. A caller the change breaks is in scope and is
updated, its test, validation and error handling kept, and a fix lands once in
the shared code rather than once per caller; when the callers are many, weigh
the [needs-split](spec-gaps.md#needs-split) tells instead. A caller the change
leaves working stays untouched, and only one showing a concrete problem of its
own is an adjacent find, taking one of the
[dispositions](#phase-2-adjacent-finds).
Prefer the standard library or what the repo already installs; a new dependency
names the requirement neither meets in the deviations log and in a bullet under
the PR body's `## Special things to note`.

**Tripwires are not a class.** Whatever the class, the profile's `Tripwires:`
and `In-PR requirement:` land in the same change, or a later phase goes red
unexplained.

## Phase 2: verify the spec's external-system claims before building on them

When the issue asserts a *causal mechanism* about something outside this
repo's code (a library behavior, a platform's response, an OS path rule),
treat it as a **hypothesis**, and confirm it with the cheapest probe of the
real thing *before* building on it; the profile's `Claims to
probe:` lines are this repo's examples. A probe that contradicts the brief is an
early `mis-specified` stop, not a phase-3 surprise.

## Phase 2: delegate execution, keep judgment

**Judgment** (the classification, the lane keys, spec interpretation,
external-claim probes, design choices, the brief) stays in the main thread on
the judgment tier. **Execution** (the failing test, then the green)
is mechanical-tier work: delegate it to ONE subagent when
the plan is settled and the edit spans files you have not opened; where you can
point at the files, execute inline. Keep it inline when the issue is
exploratory, the spec is still settling, or the change touches schema or
architecture: a plan-implement loop across a subagent boundary loses too much.

Hand the subagent the worktree path, the plan, the test command and the
conventions the edit needs. Require back a diff summary, the tests added or
updated, and a **structured deviations list**, which lands verbatim in the merge
summary. Its prompt has it run only targeted test nodes, the phase-5 gate
staying with the orchestrator: a guard refusal of a write is a wrong path to
correct, not a form to work around.

## Phase 2: adjacent finds

A find outside the issue is folded, filed or noted, and phases 4 and 7 send
their own out-of-scope findings back here.

- **Fold** a find that fits what this PR is about and does not raise its
  release grade (a `fix` PR that would become a `feat` files it instead). Log
  the deviation and name the fold under the PR body's `## Special things to
  note`.
- **File** a find worth an issue that fails the fold's test through a real
  `file-issue` call made inside the run, with the profile's triage marker, and
  leave it. A find is filed when the call's answer says `filed: true`; report
  `filed` or `refused` by quoting that answer. Each candidate a `filed: false`
  answer lists is **read**: the same finding is linked in the deviations log
  rather than refiled, and `comment-issue` posts any evidence this run adds to
  it; a different one is refiled with `--distinct-from`. An `in_diff` refusal
  (a path this PR changes) folds the find, unless it fails the fold's test:
  then it is filed with `--outside-scope "<reason>"`.
- **Note** a find not worth a fold or an issue (a typo outside the diff, a
  cosmetic nit): record `Noted: <find>` in the Run file when it is met, so the
  merge summary can list it after a compaction. A filed find is recorded the
  same way, as `Filed: <issue link>: <find>`, from the `file-issue` answer's own
  link.

## Consult current docs

While implementing or triaging findings (phases 2, 4 and 7), verify API claims
against **current** docs through the `find-docs` skill and the extra `Sources:`
the profile names. For every library on the profile's `Pinned:` line, confirm
the claim against the installed version, read from the repo's manifest, before
acting on it; a remembered API the installed version lacks is a
regression.
