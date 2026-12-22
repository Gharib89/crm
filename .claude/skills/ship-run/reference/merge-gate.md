# Phase 9: the merge gate

## Contents

- [The summary](#the-summary)
- [Attended: post, then wait](#attended-post-then-wait)

**Write the summary uncompressed.** A session-wide output style or personal
brevity rule does **not** apply to this summary. It is the evidence a human
approves an irreversible squash-merge on, and it carries that evidence itself:
in a cloud fire, the Run file lives in the sandbox clone and does not outlive
it. Keep organization identifiers, credentials and live-system names out of it;
the repo may be public.

## The summary

No layout is fixed: head it with the issue number, its title and `ship
<version>`. What it carries is fixed; other references use the names below.
**`run-file summary --issue <issue>` answers what the record holds.** The items
marked † take their recorded facts from its fields, never from your account of
the run: dispositions, denied calls and `Correction:` lines are in `evidence`,
linked issues in `deviations`. Report paths are in the Run file's `## Design
and plan`, a reviewer's trigger in the profile:

- **PR and lane**: the PR URL with its branch and base, what was asked in a
  line, and the lane, with any revocation and why.
- **Implementation**: what was built, the tests added or changed, and any
  tripwire that fired.
- **Deviations from plan** †: `deviations` verbatim, or that the plan held.
- **Unmet criteria**: `gate summary`'s `unmet_criteria_line` (a run with no
  `## Criteria` lists them from the issue), each with its reason; with any
  listed, read [Unmet criteria](merge-gate-branches.md#unmet-criteria) before
  merging.
- **Verification** †: each applicable verification's recorded result and what
  ran, or the reason the PR body gives for none applying.
- **Self-review** †: its rounds and stop, each phase-4 report with its path, and
  each finding with its disposition.
- **Review** †: each reviewer's trigger, exit and rounds, any calls it was
  denied with each run's link, each finding with its disposition (fixed in a
  commit, declined with the reason, filed), the reason a fallback ran, and any
  `Gating: yes` reviewer's declined finding as an override the human decides
  on, with its evidence.
- **Screenshots**: pruned first, per
  [screenshots.md](screenshots.md#pruning-them-phase-9).
- **Local gate**: each gate's status, at the head the verdict covers
  ([below](#attended-post-then-wait)).
- **Docs-sync**: the files it changed, or why it was skipped.
- **Tracker**: each drafted section verbatim, per
  [tracker-targets.md](tracker-targets.md).
- **CI**: each `Legs:` leg's state, any red check outside the legs and any
  check missing from `Legs:`.
- **Issues filed** †, each by number, title and link, **linked**, each by number
  and title, and each **noted** adjacent find.
- **Ship defects** †, each with the phase it was met in and its draft's title
  and path (or its number, filed here), **Ship notes** † and **Direct calls** †,
  below.
- **Timing** †: `timing`, verbatim.
- **Host protections**: `protections <pr>`'s `line`, verbatim, for the human
  alone: `unknown` or `no` adds no stop and no prompt.
- **Clean gate held by**: `gate summary`'s `clean_gate_held_by_line`, `none`
  on a clean gate.

It ends with the reply the human gives: "merge" to squash-merge, close the
issue and clean up ([with a waiver](merge-gate-branches.md#unmet-criteria) where
a criterion is unmet); with a Ship defect draft, "file defects" to file the
drafts at Gharib89/skills.

On a clean gate the summary ends with exactly the line below in place of the
reply lines, written once `merge` answers `merged: true`:

```
Merged on a clean gate: <PR url>
```

A posted message cannot be edited, so that line is posted last, after the
merge. In an opted-in run the reply lines appear only on `clean: false` or a
`merge` refusal, the refusal named under them. A step after the merge that
fails (a tracker write, cleanup) is reported beneath the merged line.

**Every item is grounded in a result from this run**: `CI` is `ci-wait`'s
output, `Issues filed` is this run's `file-issue` return values (filed numbers
on one side, the candidates it answered with instead on the other), and
`Verification` and the tests are the Run file's and phase 2's results. A value
you cannot point to a tool result for is written `unverified`: a find the run
reports filed or refused with no `file-issue` answer behind it is one. A † item
reads only what was noted, so **note each when it happens**: a `file-issue`
result, a Ship defect (`Ship-defect: phase <n>: <title>: <draft path>`, even one
fixed or filed during the run), a Ship note, a `Noted:` find. `Ship defects`
lists every gap in Ship that broke or misled the run: a gating call no mechanic
performs, or a mechanic or prose whose wrong answer the run acted on. Friction
the run worked around by judgment (a rule that did not fit the case, prose that
left it guessing) goes under `Ship notes` instead, one line each and no draft,
and so does a direct call made in two runs where this run can see the other, per
[mechanics.md](mechanics.md#which-calls-need-a-mechanic); record `Ship-note:
<what>` in the Run file when it is met. Every direct call goes under `Direct
calls`. Each defect carries a **drafted issue** for the source repo,
`Gharib89/skills`, written to `defect-<k>.md` beside the Run file when it is
met: a title, then a body naming Ship's version, the mechanic or prose at fault
and what the run did instead, and no organization identifier, credential or
client context, because the source repo is public. A gap in the ship profile
rather than in Ship is a **profile defect**: an adjacent find of this repo,
filed here through phase 2's dispositions and listed under `Issues filed`, not
under `Ship defects`.

**The body is the short form of this record** ([pr-body.md](pr-body.md)): each
body section is written from the same result as its summary item, so the two
cannot disagree. A `Self-review` report whose file is no longer on disk is
`unverified`. A Ship defect or Ship note met after phase 7's body rewrite is
written into `## Needs attention` with `update-pr-body` before the summary.

**A wrong title is fixed**, with `update-pr-title`, before the summary is
posted: the merge freezes it as the squash subject.

## Attended: post, then wait

Read the optional `Merge:` line under the profile's `## PR`. An absent line
or `Merge: Default.` means post the summary in the conversation and **wait**
for the exact word "merge"; a near miss is asked back. `Merge: on-clean-gate`
means evaluate the clean gate below
([unmet criteria](merge-gate-branches.md#unmet-criteria) hold it). Any other
value holds for the human as a profile error. An inline-lane run reads it as
`on-clean-gate` for its own PR. The unattended branch never evaluates this
option.

**Every run, attended or unattended, takes the summary's `Unmet criteria` and
`Clean gate held by` lines from `run-file gate summary <pr> --issue <issue>`**,
never from its own account of the run. For an opted-in attended run that answer
is the decision.

**Attended, a non-null `handoff` comes first**, whatever `clean` says: the run
cannot merge from where it runs. Post the summary ending on the answer's
`closing_line` and who merges, per its `remedy`, in place of the "merge" reply;
record no admission, and stop with its
[`reason`](merge-gate-branches.md#merge-refusals).

On `clean: true`, post the summary with no reply line, then run the merge
sequence below without waiting for a reply. On `clean: false`, post it with the
usual reply line, then wait for "merge". Exit 2 is an unreadable decision: name
the error and wait. An auto-merge flag is never used: the recorded gate
authorizes the merge.

**The gate's verdict is cited, not re-run, while it still describes the PR.**
Phase 5 records each verdict with `run-file gate record` against the head it ran
on; here, `run-file gate read --head <head_sha>`, the head `read-pr` returns,
answers `current`. On `current: true`, the `Local gate` item reads that
answer's `gates` object. On `current: false`, re-run the gate from the worktree
and record it again: this is the final head's gate, the one phase 7's round
fixes wait for. Where the gate cannot run here, the item names the head the
verdict ran on and how many commits behind the PR head it is, from that answer's
`behind`, or that the distance is unknown when `behind` is `null`.

**A check outside the legs that is not green** holds the gate only through local
checks reported `deferred-to-ci`, each of them: a deferral names no leg, so that
check may be its cover. `clean_gate_held_by_line` groups those holds by check;
`held_by` keeps each. An `unlisted` check is profile drift for the human to add
to `Legs:` or remove.

**On explicit approval or a clean opted-in gate**: if an `update-pr-title` or
`update-pr-body` ran after the settled `ci-wait` and answered anything but
`changed: false`, first re-run `ci-wait <pr> --sha <head> --save <issue|slug>`:
the edit re-fired the `edited` workflows. Either way, record what admits the
merge: `run-file gate admit clean <ci-file> --head <head> --issue <issue|slug>`
on a clean gate (`<ci-file>`: that `ci-wait.json`'s full path); on a held gate,
`human` in place of `clean <ci-file>` on the human's "merge", or
`waiver --ruling '<quote>'` quoting the
[ruler's](merge-gate-branches.md#who-rules-on-a-hold) waiver or ruling, never
`human`. A profile with no `Merge: on-clean-gate`, outside the inline lane,
holds the clean gate on its merge policy alone, so the human's "merge" on
otherwise clean evidence is admitted `human`, never `clean`. Then `merge <pr>
<issue|none> <head> [--worktree <path>] [--run <slug>]`, landing only `<head>`,
this gate's `read-pr` `head_sha`. Run each of `run-file.sh gate admit` and
`merge.sh` bare, as its own shell call from the worktree root: the project skill
folder's `ship-run/scripts/...` (the absolute base-directory path for an install
with no project copy) and literal arguments; ship's hook refuses any other form,
printing the bare one. A `none` run names its Run file's slug with `--run`. A
refusal merges nothing, even after a clean-gate decision, and its `remedy` says
how the run comes back here ([merge
refusals](merge-gate-branches.md#merge-refusals)).

Then each drafted tracker section ([tracker-targets.md](tracker-targets.md)). An
unfiled Ship defect draft goes into the closing message, as the [unattended
lane](unattended.md#the-merge-gate-post-to-the-pr-then-return) does, since
`cleanup` deletes it. Then `run-file close 9` and set the task to the returned
`mirror`, then leave the worktree, keeping it on disk (skip it if
[adopted](isolate.md#adopting-the-launched-worktree); `cleanup` owns the
removal), and last `cleanup <issue>`, or `cleanup none <head_ref>` (`read-pr`'s)
for a free-text run. A nonzero exit, or a `false` in `merge`'s or `cleanup`'s
JSON, re-runs that mechanic, bar `cleanup` answering `kept: "unsaved"`: report
it; a step nothing re-does is a Ship defect for the summary.

**If the human says no or wants changes**, or says "file defects", read
[merge-gate-branches.md](merge-gate-branches.md) before acting on it.
