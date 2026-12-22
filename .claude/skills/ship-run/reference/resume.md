# The resumed run

`/ship-run <issue> --resume` continues your own in-flight run of the issue in a
session that did not start it or lost it: a session continued with `claude
--resume`, a T3 thread after a restart, a fresh session after a crash. It is
the one way back in. A resumed session keeps its transcript but not ship's
frontmatter hooks, so the merge-form guard stops rewriting `merge` and `gate
admit` calls into the bare form the allow rules match, and after a compaction
it keeps only a summary's paraphrase of SKILL.md. A fresh invocation reloads
both. A driver that resumes a session sends this invocation as the
resumed turn's prompt, never "continue".

Attended only: an unattended cloud fire's Run file does not outlive its sandbox
clone.

## In place of phase 0

1. Any [Preparation](../SKILL.md#argument-and-flags), then the canary, then
   `preflight <issue> --resume`. It admits the
   run only when the claim is yours alone, the issue's Run file exists, and one
   worktree of the repo is on a `<type>/<slug>-<issue>` branch, uncommitted
   work included; anything else is a `not resumable: <detail>` stop, the claim
   unchanged.
2. Enter `resume.worktree` with the runtime's worktree tool, unless the session
   is already in it.
3. `manage-issue <issue> take`, bare: the run holds the claim already.
4. No `isolate` and no `run-file init`. Read the Run file at `resume.run_file`,
   set the task list from `run-file tasks --issue <issue>`, then continue from
   the open phase's step and the `read` in that answer, as SKILL.md says for
   after a context summary. `resume.pr` names the run's open PR, null before
   phase 6.

**Done when:** the session is in `resume.worktree`, `take` answered `claim:
held`, and the task list matches `run-file tasks`.
