# Phase 6: the PR body

## Contents

- [Opening it](#opening-it)
- [What the body carries](#what-the-body-carries)
- [The Change outline](#the-change-outline)
- [Special things to note: the folded deviations](#special-things-to-note-the-folded-deviations)
- [Needs attention: what the run left for someone](#needs-attention-what-the-run-left-for-someone)
- [Writing and reading it back](#writing-and-reading-it-back)

The body is written once at `open-pr` and rewritten by section after that, so it
is the one artifact of the run a human reads without the transcript. It is
written **for the reviewer**, not as the run's record: the merge summary is the
record, so nothing the body leaves out is lost.

## Opening it

`open-pr <issue> --title --body-file` pushes and prints a `create`, none where a
PR is open; run it as printed, as its own shell call, since a runtime can count
a PR only when the create is the whole call ([runtime-map.md](runtime-map.md));
then `open-pr <issue> --verify`, whose answer you check as the
[read-back](#writing-and-reading-it-back) in place of a `read-pr`. Then
`reflect <issue> <url>`, the `url` it answered. The title is a
Conventional-Commit subject stating the outcome the change delivers, honouring
`Subject constraints:`, fixed later with `update-pr-title`.

## What the body carries

The repo's template per the profile's `## PR`, filled through its own headings,
each kept verbatim; **with no template, the run writes the headings below
itself**, since a section added later lands after the footer. Every variant
carries:

- **`Closes #<issue>` on its own line above the first `## ` heading**, where no
  section rewrite reaches it. The create links the issue even when the body
  lacks the line.
- **`## Why the change`**: the problem and what becomes possible now.
- **`## Change outline`**: the behavioural fence [below](#the-change-outline).
- **`## Special things to note`**: the Door line first, so it is never
  `None.` ([below](#special-things-to-note-the-folded-deviations)).
- **`## Needs attention`**: what the run left for someone
  ([below](#needs-attention-what-the-run-left-for-someone)).
- **`## Verification`**: each applicable verification's recorded result and what
  ran, or `None applicable: <reason>`.
- **`## Screenshots`**, if any: [screenshots.md](screenshots.md).
- **`## Review`**, one line per reviewer: at open its exit where the lane
  already fixes it ([inline](small-lane.md#the-inline-lane)), else a placeholder
  the phase-7 exit fills ([review-loop.md](review-loop.md#the-exit)). Its long
  part, and Verification's, is collapsed on GitHub, per
  [pr-body-collapse.md](pr-body-collapse.md#collapsing-long-sections), when an
  entry carries more than three lines of detail.
- **The attribution footer**, where the environment provides one for pull
  request descriptions, in the body file `open-pr` is handed. The body **ends**
  with it, under a `## ` heading of its own that ship adds where no template
  carries one (`## Attribution`), after every section a later phase rewrites.

`Needs attention`, `Verification` and `Review` keep one line per entry, with
`None.` or `None applicable: <reason>` when there is none; past those, what a
section says, and at what length, is written for its reader.

## The Change outline

Draw it from the diff at phase 6, not from phase 2's design; a redraw is not a
deviation. The read-back's `outline_missing` lists the changed paths the
outline does not mention. A vendored skill's files count as mentioned by their
folder, `<name>/` in the project skill folder.

It is a `diff` fence over a call tree, control flow, pseudocode or component
tree, showing what the change **does**. Text forms only: Azure DevOps renders
neither mermaid nor HTML. **One behavioural fence per PR**, preferably 15 lines
or fewer. A **carrier file tree** may follow in a second fence, only when the
same edit lands in more than two files; the count and the budget are the first
fence's alone. Every node is a real symbol, each tree's root carries its file
path, its children are indented past the diff marker (`+  sub()`, never
`+└─ sub()`), and no line carries a line number: the first review-round push
rots them.

**The hatch is narrow.** The visible line `Shape: none, mechanical (<kind>).`
replaces the fence only where the reviewer's question is "did the text change
correctly", never "what does X now do", and it is visible so the self-review and
the reviewer can dispute the call. A comment reword that changes which outcome a
reader expects has a control-flow shape even though the diff is comments. The
small lane takes no exemption. `show-me` supplies the form: read its
`SKILL.md` in the project skill folder rather than load it, because its upstream
sets `disable-model-invocation`, which bars a skill load and not a read; the
constraints are ship's, and its menu of other uses is not.

## Special things to note: the folded deviations

What the reviewer must know before reading the diff: warnings, migrations,
compatibility constraints, deliberate omissions, and each adjacent find folded
into this PR ([implement.md](implement.md#phase-2-adjacent-finds)). **Every
material compatibility or operational risk is included**, related ones grouped
into one bullet.

**The first bullet is always the Door line**, in one of these shapes:

```text
- 🟢 Door: two-way. Blast radius: <who else feels it>.
- 🔴 Door: one-way. Blast radius: <who else feels it>.
```

One-way is a merge nobody can walk back: a released breaking change consumers
have already adopted, a data migration, a deleted artifact. Two-way is a
revert. The blast radius names who else feels it rather than grading it. The
circle lets a reviewer deciding whether to approve see the door at a glance, and
it renders as text on GitHub and Azure DevOps alike.

The deviations log stays verbatim in the merge summary. What reaches this
section is the subset that would change how the reviewer reads the diff,
**grouped by the claim or decision they share**: three departures forced by one
wrong number in the issue are one bullet about that number. A deviation nobody
reviewing the diff would act on does not appear.

## Needs attention: what the run left for someone

One line per issue the run filed or linked, `- #<n> <title>: <one line why it
matters>`, one per Ship defect met, `- Ship defect: <what>`, and one per Ship
note, `- Ship note: <what>`, beside them, so a retro finds the friction after
the run's files are gone. `None.` when there are none. An adjacent find appears
here only once filed: a folded one goes under `## Special things to note`, and a
noted one stays in the merge summary. It is written from the Run file's record,
not the deviations log.

## Writing and reading it back

**Every title or body write to an open PR ends with `read-pr <pr>`**, its
`headings` checked against the ones the body owes; `update-pr-body` adds a
missing one.
`update-pr-body <pr> --section <name> --body-file <path>` replaces one section
and writes its `## <name>` line itself, so the file holds the content alone.
**Sections ready together go in one call**, that flag pair repeated per section:
each changed body fires the `edited` workflows once, `changed: false` none.
`--preamble` replaces everything above the first heading, where the closing line
sits, carrying the old closing line over when the new content lacks one; a body
with no heading is preamble entire.

