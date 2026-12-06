# Context discipline: a ship run is long; protect the main thread

## Contents

- [Model tiers](#model-tiers)
- [While a subagent is out](#while-a-subagent-is-out)
- [Once isolated](#once-isolated)
- [The Run file](#the-run-file)

What bloats the window is raw tool output landing in the main thread, not the
work itself. The levers and the model
tiers below are defaults you apply with judgment. What stays required: the
scratch directory and Report file each subagent prompt names, edits under the
worktree prefix, the ten tasks created at `init`, and what the Run file's
mechanics refuse.

**Delegate noise, not size.** A subagent earns its cost
only when the raw output you would ingest dwarfs the conclusion you need: a
multi-file map, a verification run, CI logs. When you can already point at the
target (one or two known files, a single test node, one mechanic's projected
JSON) work inline. A session with no subagent tools runs everything inline. The
levers, in rough order of impact:

- **Delegate reading, not just review.** Send the investigation to a cheap-tier
  subagent ("map how X, Y, Z connect; return signatures, call sites and data
  shapes") and read only the exact lines you will edit: a file you only need to
  *understand* stays out of main context. Ask neutral, current-state questions
  that want file and line pointers back, and keep the intended change in the
  main thread.
- **One reference file per call.** Files chained in one `cat` can pass the
  persist limit, costing a re-read each.
- **Read the profile by `##` section**, naming the heading (`## Reviewers`,
  say) in a section-scoped `awk` or `sed -n`, for the sections a phase uses,
  rather than the whole file.
- **Investigate inside the worktree from the start**.
- **Targeted test nodes during the loop; the full suite only at the local
  gate.** A failing test file is named on the full run's last lines: read it
  there and re-run only that file through the runner the full check calls, never
  the full run to find it. A failure naming no file: read its check's tail.
- **Delegate noisy verification runs** to a cheap-tier subagent returning
  `pass | fail` plus the failing lines. Mechanics project their own output:
  run them inline.

**Every subagent prompt names the scratch directory that subagent writes in**,
`<scratch>/<role>/`, `<scratch>` being the directory `run-file init` printed and
`<role>` its job in the run (`map`, `execute`, `verify`, `standards`, `spec`,
`writing`). A subagent handed nowhere to write can write over another run's
files with no failure signal. Edits to the repo go under the worktree prefix,
and an isolated run's prompt carries the [one plain command](#once-isolated)
rule.

## Model tiers

| Work | Model |
|---|---|
| Investigation and mapping | haiku |
| Phase-2 **execution** from a settled plan; mechanical edits and fixes; the docs-sync pass on human prose; the `code-review` skill's **Spec** axis | sonnet |
| Phase-2 **judgment** (classification, plan, design, the implementation brief); triage of every finding; the `writing-for-agents` pass; the `code-review` skill's **Standards** axis | opus |

When you invoke `code-review`, tier its two axes yourself. Fall back to the
nearest available tier rather than running everything on one model.

## While a subagent is out

Dispatch a composed skill's subagents, then **end the turn** where the [run
contract](../SKILL.md#the-run-contract) lets it: the completion notification
resumes the run, and a poll loop or output-file read buys nothing.
Elsewhere, on Codex call `wait_agent` until every agent has reported.

**Every subagent call has a time limit**, implementation, fix and review agents
alike: preflight's `subagent_limit`, in minutes. Each dispatch, one call or a
round's several, gets one timer: a background `sleep <limit × 60>; echo timer:
<labels>` whose command time limit exceeds it, each call's `<label>` its role
and round (`execute`, `standards 2`). The last call back stops the timer. On
Codex the timer is a deadline `<limit × 60>` s after dispatch: each `wait_agent`
call passes the time left as `timeout_ms`, at most 3600000 (measured on
0.174.0), so a longer limit takes repeated calls, and the deadline passing with
agents still out is the timer back. A timer back first: stop each call still
out, record `run-file note Subagents "Cut: <label>: retried" --issue <issue>`,
and dispatch those calls once more under a new timer. A review agent's second
overrun records `Cut: <label>: did not complete` the same way, writes no Report
file, and the run goes on: a phase-4 round records `Round: self-review <n>:
<label> did not complete; no change` and ends the loop `Stop: self-review: cap
at <HEAD>`, never `tree unchanged`, and a [local
review](review-unconverged.md#the-local-review) writes its Report file as the
one line `did not complete` and gives that as its line's `<result>`. An
implementation or fix agent's second overrun records `Cut: <label>: stopped the
run` and stops the run `red-after-retry: <label> past its time limit twice`.

## Once isolated

Once in the worktree, the session runs under the runtime's edit guard
([runtime-map.md](runtime-map.md)), and every subagent it dispatches inherits
the guard. It refuses a file edit to a path in the main checkout, and any shell
command running git that it cannot prove targets this worktree. So file edits
stay under the worktree, and one shell rule, stricter than the guard on purpose,
holds for the orchestrator and in every subagent prompt it writes: **once
isolated, each shell call is one plain command run with the worktree as its
cwd**, naming no `.git` path, with no chain, loop, substitution, variable as the
command or heredoc. Its one exception is a `run-file prove` test command passed
as one quoted `bash -c` argument
([self-review.md](self-review.md#evidence-lines)), which the guard admitted.
`run-file note` takes one line per call, naming no `bash -c` or other nested
shell in its text (say "the prove recipe", not its command); a plain command
named as a `Criterion` proof was admitted. Text a script reads (criteria, a
body, a reply) goes into a file written with the file-write tool and passes by
path. Where a form works only before isolation, the prose that hands it out says
so.

## The Run file

`run-file init <issue|slug> --from-profile` (`--criteria -` for an issue, before
isolation, [implement.md](implement.md#phase-1-criteria-the-run-owes)) is the
run's first write, placed by SKILL.md's [pipeline
step](../SKILL.md#the-pipeline). Init reads the profile's `Tripwires:`, its
Verification names, its reviewers and its `Legs:` into the checklist, prints
the record's path and the run's `scratch` root, and opens phase 0.

The file is the run's **record**, the source of truth for where the run is and
the home of the design and plan; it survives a mid-run context summary, so work
straight through one, each phase at its lane's width. Every later call finds it
from the issue alone, `--issue <issue>`, plus the same `--scratchpad` if init
took one. The task list is its **display**, one harness task per item: create
all ten from init's `items` in one parallel turn, then set phase 0 to its
`mirror`. `run-file next <n>` closes the open phase and opens `<n>`, and `open`,
`close` and `skip` flip one phase, each returning the `mirror` its task takes. A
Verification whose `Applies when:` you judged false takes `close 3 --result
<name>=n/a`. One the PR adds to the profile owes a result too, since the merge
gate judges the profile's headings: pass it to `close 3` with the rest, never to
`skip 3`, which settles only those init named. After phase 3 has closed or been
skipped, a Verification heading a later phase's fix adds takes the same `close 3
--result`. A **small-lane** run keeps all ten items and `skip`s each collapsed
phase; re-running `skip <n> "<reason>"` replaces a reason a wider diff outgrew,
though phase 3's settled results keep the first skip's reason. A harness that
refuses the task tools has answered: run on the file alone.

**Every attested line goes through `run-file note <section> <line> --issue
<issue>`** (`Round:`, `Stop:`, `Criterion <n>:`, `Noted:`, `Filed:`):
it appends one line under `## <section>` and creates one the record lacks,
where an editor or heredoc write to the file from a worktree-isolated session
draws a guard refusal.

**A phase-4 report is written to a Report file before one of its findings is
dispositioned**, `<scratch>/<role>/<role>-report.md`, or
`<scratch>/standards/standards-report-<n>.md` for round `<n>` of the
[self-review loop](self-review.md#the-self-review-loop) from round 2 on,
because a report held in context alone is lost to a compaction the Run file
survives. The `<role>-` prefix is required, since a runtime can refuse a
subagent's write to a file named `report*.md`
([runtime-map.md](runtime-map.md)). Each dispatch names the file, and takes back
only the path and a summary of at most five lines. No file at the named path
is a report that failed to arrive, a red that SKILL.md's stops govern, except a
review agent cut twice
[at the time limit](#while-a-subagent-is-out), whose round is
recorded and the run goes on. An inline pass writes the same file itself before
dispositioning. The Run file's
`## Design and plan` names every round's paths as each round is dispatched;
disposition from the file, and quote the merge summary's `Self-review` item
from it. Phase 7's [local review](review-unconverged.md#the-local-review) writes
`<scratch>/standards/standards-report-local.md` under the same rule, a path no
phase-4 round uses.

After a refusal that names a clobbered Run file and its rebuild, re-check the
task mirror against the file.
