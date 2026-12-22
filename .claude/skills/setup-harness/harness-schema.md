# Harness profile schema

One `## Schema N` entry per number, oldest first, each listing the structural changes from N-1. A setup-harness re-run reads this file to migrate a profile whose `Schema:` line trails the skill's `metadata.harness-schema`: apply every entry between the two numbers in order, leave the prose under existing headings to the human, and rewrite the `Schema:` line last.

## Schema 1

The first schema.

- `# Harness profile`, then `Schema: 1` before the first `##`.
- Six `##` headings, always present, in this order: Claude Code, Check entry point, Budgets, Cloud, Local-only, Declined.
- `## Claude Code`: `Floor: <major>.<minor>.<patch>`, the lowest Claude Code the harness hooks are written for.
- `## Check entry point`: `Location: <path>`, the check entry point's repo-relative path.
- `## Budgets`: `Edit:`, `Turn:`, `Commit:`, `Full:`, `Cloud setup:`, each `default` or `override <N>s: <reason>`.
- `## Cloud`: `Verdict: cloud-first | local-only: <reason>`, `Setup: <path> | None.`, `Allowlist: <hosts> | None.`, `Proof: <sha> | unproven`.
- `## Local-only`: `Local-only: <part>: <reason>`, repeatable, or `Local-only: None.`
- `## Declined`: `Declined: <proposal>: <reason>`, repeatable, or `Declined: None.`

## Schema 2

A candidate root the human marks a root is recorded, so a re-run reads it instead of asking again.

- A seventh `##` heading, `## Roots`, between `## Cloud` and `## Local-only`: `Root: <manifest>: <reason>`, repeatable, or `Root: None.`, each `<manifest>` the repo-relative path of a lockless manifest the human marked a root.
- Migration: insert `## Roots` before `## Local-only`, holding the migrating run's `Root:` lines, or `Root: None.` when it records none. A Schema 1 profile recorded ignored candidate roots as `Declined: <path> as a root`, `<path>` possibly a directory, but never its marked roots. The migration rewrites each such line whose `<path>` is a directory to one line per lockless manifest that directory holds, keeping its reason, and the migrating run picks its new candidate roots as if those lines were already written, so an ignored candidate root stays answered; it asks again each candidate root still without a `Declined: <manifest> as a root` line, and those answers are the profile's first `Root:` lines.

## Schema 3

A tree the harness must not read, such as test fixtures that are bad or byte-exact by design, is recorded, so detection skips it and the runner leaves it alone.

- An eighth `##` heading, `## Excluded`, between `## Cloud` and `## Roots`: `Excluded: <path prefix>: <reason>`, repeatable, or `Excluded: None.`, each `<path prefix>` a repo-relative directory ending in `/`.
- Migration: insert `## Excluded` before `## Roots`, holding the migrating run's `Excluded:` lines, or `Excluded: None.` when it records none. The migrating run asks each fixture tree ([reference/detection.md](reference/detection.md)) with neither an `Excluded:` nor a `Declined: <path prefix> as excluded` line, and removes each `Declined: <manifest> as a root` line whose manifest an answer excludes, since detection no longer reads it.

## Schema 4

The secrets scanner the harness wires as a commit hook is recorded, so `setup-skills` installs no second copy of it and a re-run proposes nothing for a hook already in place.

- A ninth `##` heading, `## Secrets`, between `## Cloud` and `## Excluded`: `Scanner: <scanner> | None.`, `<scanner>` the `###` name of the [catalog/secrets.md](catalog/secrets.md) tool whose commit hook the runner config carries and whose install the cloud setup holds. `setup-skills` reads this line with no schema check, so it is frozen across schemas, as `Location:` and `Setup:` are.
- Migration: insert `## Secrets` before `## Excluded`, holding `Scanner: None.`. The migrating run then detects the secrets entry as on a first run: a runner config already carrying a scanner's commit hook is the repo's own evidence, kept, its install row added where the cloud setup lacks it, and `Scanner:` names it; otherwise the hook is an Offer, and a decline with a reason is recorded `Declined: <scanner> pre-commit hook: <reason>`.
