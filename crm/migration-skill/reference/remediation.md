# Remediation: from work packages to small patches

Steps 4 and 5 of the workflow. Run `crm inventory packages <inventory>
--source-map <map> --findings <assess file> --out <folder>` once per target,
from that target's findings file, so each package carries its compatibility
findings.

## Read the output

The summary gives the package counts, the `compatibility` counts and the
`packages_sha256` that verification names (`reference/verification.md`). In the
package folder:

- **A package file** (`<package id>.json`) holds `source`, `consumers`,
  `findings`, `edges`, `expected_behavior` and `verification`. A shared library
  and its consumers are one package.
- **`index.json`** lists the packages and everything no package holds:
  `compatibility.unplaced` (findings whose component sits in no package) and the
  unknown edges from nodes no package holds. List each as its own task or a
  manual-review entry; none is dropped.
- **`usage`** on a package or finding is not read when absent, and stays under
  every filter. A derived `unused` (an entity with no records) is unconfirmed:
  the data may have been deleted or migrated. A package or finding dropped by
  `--in-use` or `--exclude-unknown` is unassessed, its blockers with it: name
  the flags and the summary's `usage_filtered` in the report.
- **An unknown edge** inside a package is a reference the graph could not resolve
  (a dynamic name, an ISV page, another host's URL). It is an unknown, never a
  pass.
- **`expected_behavior`** reads `unknown` until a scenario seeds the package.
  Ask the user for the expected behavior, put each answer in a scenarios file
  and re-run `packages` with `--scenarios`, before tests are written.

## Write one task per finding, six fields each

1. **Component and source references**: the `source` entries. A `candidate`,
   `stale` or `missing_source` reference is named as such, with its open
   question (`reference/source-mapping.md`).
2. **Affected consumers**: the package's `consumers`.
3. **Explanation and documentation**: the finding's reason, its evidence and the
   Microsoft Learn link from its `sources`.
4. **Proposed transformation**: the smallest change that removes the finding.
5. **Confidence and unknowns**: how sure the change is and what would change
   that, including any unknown edge in the package.
6. **Tests needed**: the package's `verification` requirement ids and the kind of
   test each needs.

A task missing a field names it as an unknown.

For the code convert left, the review brief is the task (below). It gives each site's code, callers,
reason and requirement ids. Add the rest per site, since the same shape does not mean the same fix:
the package's `source` and `consumers`, the finding's Microsoft Learn link, the proposed transformation
and the confidence.

## Patch small, build, then deploy

- One task per patch, one concern per diff, so each change reviews on its own
  and traces to one package task.
- A shared library or project changes once, in its package; its consumers are
  checked, not edited again.
- Run the repository's own build and checks on the patched tree before anything
  is deployed. Deployment to the target follows `reference/verification.md`.
- A new extraction changes `packages_sha256`, and a results file recorded
  against the old one is refused: re-run `map-source`, `assess` and `packages`
  from the new inventory.

## Convert code that a rule can rewrite

Run `crm inventory convert` after `assess` and `packages`. The `crm` skill's
convert page (`inventory-convert.md`) owns which calls it rewrites and how
`ledger.json` reads. Give it the target inventory `reference/inventory.md`
describes. Clear `target_warnings` before you work the ledger: fix the target inventory
and run convert again; `assess` and `packages` stand, since they do not read it. Where a
warning stays after a correct extract, or no better extract can be had, record it as an
unknown and keep its `manual-review` entries as tasks. Then work from the ledger:

- **A `patched` entry is a proposal** until the package's verification
  requirements pass. Review it, apply it and prove the tree carries it (below),
  then build.
- **Each review brief is a task.** Run `crm inventory briefs` with the target inventory convert had.
  Its briefs cover every `manual-review` entry and every `manual_review` item of a `patched` entry,
  by code shape or, with no statement, by component. Work them in `index.json` order, dropping
  none and patching none by guessing, as the `crm` skill's briefs page (`inventory-briefs.md`) says.
  Make the hand edits in the repository after step 4 of "The loop after convert":
  `check-applied` reads an edited file as `diverged`.
- **Each entry's `notes`** go in the report as a later step: the calls rely on an API
  Microsoft lists as deprecated or does not support.
- **Each package under `adapters`** needs the adapter uploaded and published
  before its patched scripts run.
- **Each `residual_sites` row whose `sites` is not 0** (`null` included) is covered by a task,
  also when no entry explains it.
- A component with no ledger entry still needs its remediation task.

Done when `target_warnings` is empty or each warning is a recorded unknown, every package task, every `unplaced` finding and every unknown edge in
`index.json` has its six fields or a named unknown, every brief in the briefs' `index.json` has
each site and each of its `caused` entries decided, named as an unknown or handed to a person, and every `residual_sites` row whose `sites` is not 0 has a task.

## The loop after convert

Convert, `briefs`, `compare-behavior`, `check-edit` and `check-applied` never write to the repository or
an org: the steps that do are yours, each behind its gate. Do them in order and
stop at the first gate that fails.

1. Review each diff. Gate: you read it.
2. `crm inventory compare-behavior` on the convert output, with the target inventory convert took, once the user agrees to run
   the scripts' code on this machine. Gate: each `different` function is explained and
   the user accepts it. A `not_exercised` function and a `not_covered` or `not_run`
   script prove nothing: note them for the tests in step 6 and go on. Do the same when
   the user declines. Skip the step when convert patched no web resource (the command
   exits 1 and says so).
3. `git apply --check`, then `git apply`, in the repository. Gate: the check
   passes; a failed check means re-run `map-source` and convert again, or edit by hand.
4. `crm inventory check-applied`. Gate: exit 0 and `checked` above 0. A pass with
   `checked` 0 proves nothing (every entry was `not_checkable`; `nothing_checked`
   is `true` when the ledger held a patch): re-run `map-source` against the
   application repository and convert again, or, with no repository, record that
   nothing was proven and treat each patch as unverified. A `diverged` file means
   re-run convert from a fresh extract of the deployed code; `not_checkable` rows stay tasks.
5. Work each review brief through "The loop for one brief" (below). Run `crm inventory check-edit` with
   only the target inventory on each other script you wrote. Where such a script replaces an older one,
   also run `crm inventory compare-behavior` on the two, under step 2's agreement and gate. Then build
   and check in the repository's own toolchain. Gate: the build is green; each script passes or is with a
   person; and each `unchecked` name, `not_answered` name and `not_run` check is resolved as the `crm`
   skill's edit check page (`inventory-check-edit.md`) says or is a recorded unknown.
6. Continue in `reference/verification.md`: confirm the target, deploy, re-extract,
   `map-source`, record results, `verify`.

## The loop for one brief: at most three tries

Ask once, before the first try, for the user's agreement to run the scripts' code on this machine. When
they decline, add `--no-run` and record `same_behavior` as an unknown.

1. **Take** the first brief, in the order of the briefs' `index.json`, that has a site not yet settled, and
   one script or page its sites' `range` names. The check reads neither XML nor a project file: edit those
   from the entry's `reason`, and record them as unproven until `reference/verification.md` proves them.
2. **Edit** that file inside each site's `range`, from the site's own facts.
3. **Check** with `crm inventory check-edit <edited file> --brief <brief> --original <file>
   --target-inventory <target>`, with one more `--brief` for each brief the file was edited for before. The
   `crm` skill's edit check page (`inventory-check-edit.md`) says how to read each check.
4. **On `fail`**, save a copy of the attempt and its output outside the repository, fix what the `failures`
   name and check again. A run whose `result` is `fail` is one try for that file; a run that stops on an
   input it cannot read is not. **The third `fail` ends the loop:** put the failing site's function back as
   the `--original` file has it, hand the site to a person with the brief and the three saved attempts, and
   check the file's other sites once more with `--site`. Hand a site over at once when its fix needs a script
   change outside `range`.

Repeat for each file of the brief, then for the next brief. Done when each site has a `result` of `pass`,
is with a person, or is a recorded unknown, and each `not_run` check is a recorded unknown. A pass is not
`complete`: that comes from `reference/verification.md`.

## Plug-in projects: retarget, then build outside convert

`convert --repo` retargets the project of a plug-in assembly the source map
matched to exactly one project, and once each library project those reference (an entry of
`kind` `project`); apply the `.patched.csproj` by copying it over the project, a library
together with the projects its `used_by` lists. A project in `used_by` with no patch of its
own is a task: build it against the retargeted library. The
`manual-review` lines of a project (a `Microsoft.Xrm.Client` reference in use, an
ILMerge step, a whole-file entry) are in its `component-...` brief. Builds happen
outside convert, on the build worker; a failed build is a task on that project.
