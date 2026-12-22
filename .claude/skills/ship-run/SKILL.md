---
name: ship-run
description: Drive one tracker issue to a merge-ready PR in a single run, reaching the merge gate or merging when the repo opts in and the gate is clean. Use when the user wants to ship an issue, or to run the unattended lane.
argument-hint: "[issue-number] [--unattended | --resume | [--rework [\"<feedback>\"]] [--inline [--review]]] | --audit <pr>"
hooks:
  PreToolUse:
    - matcher: Bash
      hooks:
        - type: command
          command: 'g="$CLAUDE_PROJECT_DIR/.claude/skills/ship-run/hooks/merge-form-guard.sh"; [ -f "$g" ] || g="${CLAUDE_CONFIG_DIR:-$HOME/.claude}/skills/ship-run/hooks/merge-form-guard.sh"; [ -f "$g" ] || exit 0; exec bash "$g"'
metadata:
  version: 0.121.0
  profile-schema: "5"
  composes: mattpocock/skills#7dd7987c1ed67ba8703b93955830fc755546ec21:tdd mattpocock/skills#a496f5513d4a4cf889bc48e189e579f4b0bdf6aa:codebase-design mattpocock/skills#c55ee46073ed923f86ce59a5eb3b6d895095d1b7:writing-for-agents mattpocock/skills#6634aff3416b6cd9cc6ac825ab68349096ff35eb:code-review upstash/context7#9169e8b29fd744758e1fe2d3a2e826177b61b7a9:find-docs humanlayer/skills#ca7c8088db69e315a8b2deea43820270457f8f3c:show-me
---

# ship-run

This skill is **generic**: it knows how to ship and nothing about the repo, and
every repo fact comes from the **ship profile**, `docs/agents/ship.md`. The copy
in the project skill folder is a **derived copy**, changed in its source
repo `Gharib89/skills` and refreshed through the command the repo's `### Ship`
block in CLAUDE.md carries. The prose names each tool by role, and
[runtime-map.md](reference/runtime-map.md) names each role's tool, variable or
folder in each agent runtime.

**Version.** `preflight` prints ship's version as `version`; by default print
`ship <version>` in the first reply and the merge summary, so the PR records
which ship produced it.

## Argument and flags

`$ARGUMENTS`:

- `<issue>`: the issue number (work item id on Azure DevOps); `--unattended`
  alone takes none, the no-issue lane. Omitted with no flag: ask which issue.
- Free text instead of a number: the task spec itself. No issue fetch, claim,
  `Closes` or reflect, nor the `Done when:` clauses naming them; `none` is the
  issue argument to `preflight`, `isolate`, `open-pr`, `merge` and `cleanup`.
- `--unattended`: the **unattended run**, no human present, detailed in
  [reference/unattended.md](reference/unattended.md). With no `<issue>` it
  first runs the unattended lane: prepare, PR cap, select.
- `--inline [--review]`: the **inline lane**; before any call, read
  [small-lane.md](reference/small-lane.md#the-inline-lane) for its rules.
- `--rework ["<feedback>"]`: the **rework run**, reworking the PR an earlier
  run left at the merge gate; before `run-file init`, read
  [rework.md](reference/rework.md). Attended only; `--inline` composes.
- `--resume`: the one way back in, never "continue", which reloads neither
  skill nor hooks; read [resume.md](reference/resume.md).
- `--audit <pr>`: the **audit run** of a contributor's PR, attended only;
  before `run-file init`, read [audit.md](reference/audit.md).

Without `--unattended` the run is **attended**: any needed human action stops
and asks, and the claim holds while it waits. **Preparation**, before
`run-file init`, only in a **cloud sandbox** (`Cloud-sandbox marker` in
[runtime-map.md](reference/runtime-map.md)) or with `--unattended`, the no-issue
lane's inner run aside: `prepare [--unattended]` runs `tooling --install` then
the profile's `## Cloud lane` `Bootstrap:`. A `failed` step stops the run, no
claim, with its tail: `tooling` as `host-unreachable`, `bootstrap` as
`bootstrap-failed`.

## Compose, don't reinline

Load `tdd` (phase 2), `writing-for-agents` (phase 4, agent-facing docs),
`code-review` (phase 4) and `find-docs` (any API claim, the profile's `Pinned:`
libraries included: [implement.md](reference/implement.md#consult-current-docs))
through a skill load, and tell any composed skill with an unattended mode that
the run is unattended: it has no other way to know. **Read**
`show-me` (phase 6, the Change outline) instead;
[pr-body.md](reference/pr-body.md) says why.

## The pipeline

Work the phases in order, keeping the main thread on orchestration and
decisions. **First**, read
[reference/context-discipline.md](reference/context-discipline.md): defaults
that keep a long run from bloating the window, and what it still requires. Then
the run's **first write**: after any `prepare`, an issue's `read-issue` and
before phase 0, `run-file init <issue|slug> --from-profile` initializes the Run
file holding the ten-item checklist; an issue's run adds `--criteria -`,
per [implement.md](reference/implement.md#phase-1-criteria-the-run-owes). Each
phase below flips it with `run-file next`, `open`, `close` or `skip`, and closes
once its `Done when:` holds, not before. After a context summary,
read the Run file, set the task list from `run-file tasks --issue <issue>`, then
take the open phase's step and the `read` in that answer.

**A turn never ends on a plan line.** It ends on a stop from the table below
(the merge gate included) or on a wait its last line names: a background job or
subagent whose notification resumes the run, where the [run
contract](#the-run-contract) lets it. A line saying what comes next is
followed by doing it in the same turn.

**A phase runs the mechanic it names**, rather than re-deriving what that
mechanic wraps. **Every gating call goes through a mechanic**, a host call a
later phase, stop, merge or release depends on: one no mechanic performs is a
**Ship defect** for the summary, never hand-rolled, and never holds the clean
gate. Any other uncovered call is a **direct call** through `gh api` or `az
rest`, logged first with `run-file call`; worked-around friction is a **Ship
note**. [reference/mechanics.md](reference/mechanics.md) lists the gating calls
and their shared contract, `--help` included.

**0 · Isolate.** The canary, then `preflight <issue>`, then `isolate`, per
[isolate.md](reference/isolate.md).
**Done when:** the guard refused the canary, `preflight` answered `ok: true`,
`isolate` printed its path, any `## Worktree` `Bootstrap:` ran green, and,
attended, the session is in that path (entered with the runtime's worktree
tool, or
[adopted](reference/isolate.md#adopting-the-launched-worktree)).

**1 · Understand.** Too vague to plan from the `read-issue` result: stop
`ambiguous`, with no claim taken. Otherwise **claim before any work**:
`manage-issue <issue> take --fresh` (bare when resumed or reworking), held
until merge; later stops follow the stop table. Then grep each anchor the
issue cites and settle the criteria, per
[implement.md](reference/implement.md#phase-1-spec-precedence).
**Done when:** `claim: taken`, anchors grepped, the Run file holds the criteria.

**2 · Implement.** Classify, record the grade, implement test-first and log
every departure, per
[implement.md](reference/implement.md#phase-2-classify-then-implement-test-first).
**Done when:** the applicable tests are green (red first, per class), the
tripwires and in-PR requirement have landed, `Grade:` is recorded, a small-lane
diff is counted, and every departure and adjacent find so far is in the Run
file with its disposition.

**3 · Verify.** Run each applicable verification, per
[verify.md](reference/verify.md).
**Done when:** `run-file close 3` took a `--result` for every Verification,
each applicable one `pass`, `deferred-to-ci`, `owed` or `unexercised`; any other
result is recorded, then takes its named stop. Or `run-file skip 3` recorded
what skipped it.

**4 · Sync docs, then self-review.** Docs-sync, the `writing-for-agents` pass,
then the self-review loop, per
[self-review.md](reference/self-review.md).
**Done when:** every report that fired has its Report file on disk and its path
in the Run file (a review agent cut twice at its time limit aside), every
finding carries a disposition, `close 4` took the evidence lines, and docs-sync
landed or is skipped in one line.

**5 · Local gate.** `base-fresh`, any `carry-check`, then the gate, per
[verify.md](reference/verify.md#phase-5-the-local-gate).
**Done when:** `base-fresh` answered `fresh: true` and `fetched: true` (`false`:
the fetch failed; re-run), `carry-check` `ok: true` where `Carry:` names files,
and the recorded verdict reads `verdict: pass` with `gates.secrets` present.

**6 · Open PR.** `open-pr`, then `reflect`, per
[pr-body.md](reference/pr-body.md#opening-it).
**Done when:** `open-pr --verify` exited 0, the last read-back carries every
heading the body owes, and `reflect` answered `reflected: true`.

**7 · Reviewers.** A bounded round loop per reviewer under `## Reviewers`, per
[review-loop.md](reference/review-loop.md).
**Done when:** every reviewer carries an exit word, every thread `poll-pr`
returned is replied to and resolved per `Resolve:`, every section the rounds
grew is rewritten, no Verification stays `owed`, the title matches `Grade:`, any
local review a cap, docs-only or not-landed round earned is dispositioned (its
`Past-cap:` or `Docs-only:` line recorded where one applies), `close 7` took
each reviewer's `Round:` and `Stop:` lines, and `read-pr` shows a `## Review`
line per reviewer.

**8 · CI.** `ci-wait <pr> --save <issue|slug>`, overlapping phase 7, per
[verify.md](reference/verify.md#phase-8-ci).
**Done when:** `ci-wait` answered `green`, each `missing_legs` entry one
`No-checks legal:` admits, or `no-checks` where it admits that.

**9 · Merge gate.** The summary, then the merge or the return, per
[merge-gate.md](reference/merge-gate.md).
**Done when:** attended, `merge` and every `update-issue-body` exited 0 with no
`false`, then `close 9`, then leave the worktree unless adopted, then `cleanup
<issue|none>` exited 0 with no `false`; unattended, `comment-pr` posted.

## The stops

The **merge gate** stops as phase 9 says; the unattended lane posts and returns.
**The stop table below is authoritative.** Everything else, triaging your own
findings, fixing, re-running, is autonomous. Two guardrails hold around that:

- **Red is fixed or reported.** Retry a failure before the merge gate while
  retries make progress (two attempts is a fair mark); once they stop, it is
  `red-after-retry: <what>`, and one saying the approach is wrong stops at
  once. Either way **stop and report** with the concrete evidence and, if
  cheap, a verified-working alternative, so the report is a fast yes.
- **Every stop has a name**, reported verbatim, with the claim action below.

| Stop | Reason | Claim |
|---|---|---|
| `preflight` refused: its `reasons` (the canary's `guard not live` among them; [runtime-map.md](reference/runtime-map.md) for `runtime unknown`), or `read-issue` failed | each reason, verbatim (`host-unreachable` for a failed read) | no claim |
| Issue too vague to plan | `ambiguous` | no claim |
| Another run claimed it after preflight | `contested: <others>`, `held: another run of this identity holds it` | `contested`: no claim; `held`: the other run's |
| A `--rework`, `--resume` or `--audit` run not admitted | `not reworkable: <detail>`, `not resumable: <detail>`, `no feedback`, `audit refused: <why>`, `not auditable: <detail>` | unchanged |
| Change outgrows one PR, or needs a redesign the issue did not scope | `needs-split` | attended: ask; unattended: hand back |
| A find shows the issue is mis-specified | `mis-specified` | attended: ask; unattended: hand back |
| Verification prerequisite missing | `hand-off` (attended waits, claim holds) / `blocked-verification` | attended: hold; unattended: hand back |
| Local gate verdict `unavailable` | `local gate unavailable: <gates>` | attended: ask; unattended: hand back |
| Carried file changed | `carried file modified: <file>` | attended: ask; unattended: hand back |
| Red after retries | `red-after-retry: <what>` | attended: ask; unattended: hand back |
| The branch fell behind its base before the merge | `stale-base: behind <n> on <base>` | attended: holds while you merge the base in; unattended: hand back |
| The PR is closed at the merge gate | `pr-closed: <state>` | attended: ask; unattended: hand back |
| The PR's head moved after the merge gate read it | `head-moved: <current> != <gated>` | attended: holds while the gate re-reads the new head; unattended: not reached, the lane runs no merge |
| `merge` refused before its call, or an attended `handoff` non-null | `no-gate-record: ...`, `checks-unsettled: ...`, `clean-gate-held: ...`, `cloud-sandbox: ...`, `codex-runtime: ...`, `base-retargeted: ...` | attended: holds while its `remedy` is applied; unattended: not reached, the lane runs no merge |
| `--inline` with `--unattended` or free text | `inline refused` | no claim |
| `prepare` failed its Cloud lane `Bootstrap:` | `bootstrap-failed` | no claim |
| Open PRs at or above the profile's `PR cap:` | `pr-queue-full` | no claim |
| No issue passes selection | `nothing-ready` | no claim |
| The host's blocker or sub-issue query exists and failed | `blockers-unavailable` | no claim |
| Merge gate reached | none: the run's success | holds until merge |

Hand-back is `manage-issue <issue> handback "<reason>"`, to `ready-for-human`.
Attended, stop and ask, and hand back only when the human says stop.

## The run contract

Whoever launched the run:

- A turn that ends only to wait on the run's own background work (a check, CI, a
  subagent) ends with this line, word for word, as its last line,
  without the backticks: `Waiting on my own background work.` Under T3 Code
  it first calls `t3_background_wait` on each task it waits on. Only a launcher
  that wakes the session when the work finishes (Claude Code, a T3 thread)
  allows that line; under `codex exec` or any one-turn launch the run waits
  inside the turn, on Codex with `wait_agent`.
- A run that starts in a worktree on a branch ending `-<issue>` works there, on
  that branch, and makes no other: the PR is found by that branch.
- The last message ends on the PR URL and the gate state, or on the stop reason
  before the gate, never the waiting line.
- After a stop at a merge-gate hold, a later message in the thread may carry
  its [ruler's](reference/merge-gate-branches.md#who-rules-on-a-hold) ruling:
  act on it, not as a new task. A ruling never goes into
  the PR body, except a waiver that passed the gate, which the body names.

## The lanes

Every run is **full lane** until the change proves it **small**: all three keys
hold, as you judge them at phase 2. When unsure, it is not small.

1. **No public-surface change.** The public surface is the profile's
   `## Public surface`; `Default.` means the exported or published API, CLI
   flags and exit codes, config schema, file formats and documented behavior.
2. **Provable without the real thing.** A unit or regression test fully proves
   it, or the class is `docs` and there is no behavior to test; either way no
   verification in the profile's `## Verification` applies.
3. **Contained.** No new dependency, none of the profile's `Tripwires:`
   fired, and the diff within the size small-lane.md describes.

Behavior change is allowed: a bugfix is one. A diff touching a guard,
allowlist or deny rule is full lane, inline under `--review` aside. Small or
inline: read [reference/small-lane.md](reference/small-lane.md) first.

## Working standards

These bind every edit a run makes, in every repo, regardless of the runtime's
personal instructions or personal skills:

- **Simplest shape that solves the problem.** No speculative features,
  configurability or abstraction for single-use code; if the diff could be a
  third the size, rewrite it.
- **Surgical.** Touch only what the issue needs, every changed line tracing to
  it or to a logged deviation, matching existing style, leaving adjacent code,
  comments and formatting alone.
- **Root cause, not symptom.** No temporary patches, no swallowed errors, no
  `TODO` standing in for the fix; if the real fix is out of scope, say so and
  file it.
- **Callers found, dependencies justified.** Before changing a contract, find
  its callers and tests and update each one the change breaks; justify a new
  dependency in the PR body; [implement.md](reference/implement.md)'s phase 2
  says how.
- **Comments record the why.** Document public APIs and non-obvious
  constraints, invariants and workarounds; skip narrative comments on internals.
- **Concise PR body, always the why.** State what changed and why; the reader
  has the diff for the how.
