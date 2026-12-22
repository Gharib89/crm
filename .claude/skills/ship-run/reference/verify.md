# Phases 3, 5 and 8: verify, the local gate and CI

Run each `## Verification` entry whose `Applies when:` you judged true at
classification. Skip the phase (`run-file skip 3`) only when none applies,
whatever the class.

- **Run** its `Run:` line scoped to what you touched, the phase-2 regression
  test included. Pass is green for that scope on the named environment. Record
  each run as it ends with `run-file ran <name>... --issue <issue>`.
- **Screenshots.** Before running an entry carrying `Screenshots:`, read
  [screenshots.md](screenshots.md).
- **Where.** The environment the issue was reported on: a different
  environment may auto-heal the bug. Where this machine cannot prove the claim
  (an OS the issue names, a matrix leg), `Also proven by CI:` names the leg that
  does; write the test so that leg proves it and watch it in phase 8.
- **Timebox.** An entry carrying `Timebox: <n> minutes` stops at the first of
  an overrun or a second failed rerun, and its result is `fail` with the output
  so far as evidence, so the run stops `red-after-retry: <verification>`.
- **Head.** `close 3` stamps each result with the head it ran on, and a `pass`
  keeps the clean gate only while that head covers the PR head (`run-file
  --help` says how a clean base merge or untouched `Paths:` keep that cover). A
  later change that breaks the cover, a fix after phase 3 or one the human asked
  for at the merge gate, re-runs the Verification and records it again with
  `close 3 --result`. Phase 4 may open while phase 3 is open, both
  stamped; a phase-4 fix that touches a path a Verification already ran on
  re-runs that Verification scoped to the fix before phase 3 closes.
- **Prerequisite missing** (`Needs:` fails its detection): the disposition is
  the entry's `Without it:` line:
  - `hand-off`: attended, print the exact command and setup, wait for the human
    to run or confirm it, resume; the claim holds. Unattended: hand back with
    the same command in the reason.
  - `defer-to-ci`: continue; legal only because `Also proven by CI:` names a
    leg, which the merge summary names. The only unattended-safe
    disposition.
  - `blocked`: unverifiable anywhere without it. Stop `blocked-verification`.
- **A scratch issue**: `manage-issue <scratch issue> close` before phase end.
- **`unexercised`**: `Needs:` held, but every applicable path lacked a
  **subject** another actor creates (a reviewer's thread on this run's PR),
  which `<what ran>` names. The human weighs it at the merge gate; an
  unattended run proceeds. It is the wrong word for a failed
  **prerequisite** (`Without it:` owns that), a path the run **skipped**, and a
  verification where **at least one applicable path ran**: those paths give the
  result and `<what ran>` names the unexercised one.
- **`owed`**: every path that can run now passed, and one needs a subject
  **Ship creates later** on this run's own PR (its footer surviving the phase-7
  body write), which `<what ran>` names. A path a scratch PR proves runs now.
  `gate clean` holds on it. At the phase-7 exit, or before phase 9 where that
  phase is skipped, prove it, re-run any path a fix since touched, `run-file
  ran` it, record the real word with `close 3 --result`, and rewrite the body's
  `## Verification`.

## Phase 5: the local gate

**A `deferred-to-ci` check is CI's: never run it whole locally.** It cannot fail
the gate; the merge summary names it. Before the push, run only tests the diff
selects, by the repo's selector if any. The gate alone runs its own suite.

Run `base-fresh` first, since no CI leg on the PR head meets the base's newer
commits; behind, follow its advice and re-run. Run `carry-check` on any `Carry:`
files: one `differs` or `missing` is `carried file modified`. Run the gate at
the profile's `Location:` from the worktree, inline, and `run-file gate record`
its JSON, unparseable output or a missing `gates.secrets` reading as
`unavailable`. The verdict is the gate's own, never the run's. `fail`: fix loop,
even if the owner rules the check CI-proven. `unavailable`: stop `local gate
unavailable`, no PR.

## Phase 8: CI

`ci-wait <pr> --save <issue|slug>` covers CI. On `conflict`, its stderr carries
the recovery. `checks-failed` answers at the first failed leg check, those in
`pending_legs` still running: fix at once; before pushing the committed fix read
`ci-wait` once more with `--sha <failed head>`, while that is the PR head, so
later failures join that push. A red leg on a verification's `Also proven by
CI:` line is that verification failing: back to phase 2. Red after the reviewers
exited: fix, push, proceed on green. Honour `Push policy:`: a push spends CI
minutes and review quota, so push when the tree changed.
