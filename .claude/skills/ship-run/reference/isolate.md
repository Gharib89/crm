# Phase 0: preflight, the profile it loads, and isolation

`SKILL.md` names the calls; this file says what each one proves, what it admits
and how the worktree is made.

## The canary

The run's first shell call after `run-file init` is the canary, alone, in the
non-bare form the guard exists to refuse:
`cd . && <base directory>/scripts/preflight.sh canary`. The merge-form guard
refuses it in every form, and that refusal is the pass and the canary's one
call for this run: go on to `preflight <issue>`. A canary that runs means the
guard did not fire: its `reasons` entry (`guard not live: <detail>`, or
`runtime unknown: <detail>`) is the run's stop, with no claim, the detail
naming where this runtime wires the guard and the step that makes it fire
([runtime-map.md](runtime-map.md)).

## What preflight proves

Tooling, identity and push permission; an unattended run calls `preflight
<issue> --unattended`. Azure
DevOps has no cheap push probe, so preflight returns `unknown`, warns on stderr
and continues: name the unproven check in the merge summary.

The composed-skills guard refuses on the project skill folder only;
record each shadowing personal copy preflight's `warnings` lists as a Ship note
once the Run file exists
(`run-file note "Ship notes" "Ship-note: <warning>" --issue <issue>`), so the
merge summary shows the run executed a copy the lock does not describe.

## Admission

An assignee, your own identity included, is `already claimed` outside a
[rework](rework.md) or [resumed](resume.md) run; stale-claim recovery is a
human unassigning by hand. `existing PR` is an open PR whose body
**closes** this issue. A head branch on origin ending in `-<issue>` is
`existing branch`, whether or not a PR holds it.

## The worktree

The branch `<type>` (`feat`, `fix`, `docs`, ...) and `<slug>` come from the
`read-issue` result. Attended, `isolate <issue> <type> <slug>` fetches, branches
`<type>/<slug>-<issue>` from `origin/HEAD`, creates the worktree
`<slug>-<issue>` in the main checkout's worktree container
([runtime-map.md](runtime-map.md)), lists the container once in the repo's
shared exclude file (`<git common dir>/info/exclude`), copies each `--carry
<file>` (the profile's `Carry:` files) in one way, and prints the path. For a
`<slug>` already ending in `-<issue>`, `isolate` drops that suffix so the number
appears once; `--rework` keeps the slug as given, since it names the PR's own
branch. Unattended, `isolate ... --in-place` does the same fetch and branch in
the sandbox clone, which is already isolation: no worktree, no carry.

Creating the worktree is `isolate`'s call alone, rather than a runtime's
worktree tool or a bare `git worktree add`: it is what lands the worktree at the
path and branch preflight checks. Work from the printed path, every edit under
it absolute, because an absolute main-checkout path silently edits the wrong
tree, and commit as you go, because the PR needs real commits. A `Bootstrap:`
under the profile's `## Worktree` runs once, after `isolate`.

## Adopting the launched worktree

A host's worktree the session started in, on a `<type>/<slug>-<issue>` branch,
is adopted, fast-forwarded to `origin/HEAD`, `reused: true`. A dirty or ahead
one is refused; the main checkout and other shapes, which `cleanup` leaves, are
never adopted. The session skips entering and leaving the worktree.

## Entering the worktree

Attended, the session then enters the path `isolate` printed with the runtime's
worktree tool, before any edit and before any language-server call. A runtime
that roots its language server at the
session's directory never moves it ([runtime-map.md](runtime-map.md)): a
session left at the main checkout gets every answer from the main checkout's
code, and a shell `cd` changes nothing. In the worktree container the switch
raises no permission prompt, which is why `isolate` creates the worktree there.
A session that edited a served file before `/ship-run` keeps its server where it
started.

Through any stop or hand-back the session stays in the worktree, so the human
picks up there. A runtime's project-directory variable stays the main
checkout, so hooks run its scripts; the mechanics resolve the
main checkout and the Run file through the git common directory.

## The ship profile

`docs/agents/ship.md` has fourteen fixed `##` headings, every one always
present; a defaulted axis reads `None.` or `Default.`. Most facts sit on
`Label:` lines; Coding standards, Public surface and Triage carry theirs as the
section body. Preflight, prepare and the reviewer mechanics read their own
lines; everything else you pass as arguments.

A run that changes the profile, or refreshes the ship copy that reads it,
re-validates the pair with `preflight none` rather than a second `preflight
<issue>`, for the reason [preflight](../scripts/preflight.sh) carries at the top
of its file.
