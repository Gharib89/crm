# Ship profile

Schema: 5

Every repo-specific fact `/ship-run` needs, one section per axis. Fourteen `##` headings, always present and in this order; a defaulted axis reads `None.` or `Default.` under its own heading. Facts sit on `Label:` lines and nowhere else, and the prose under a heading explains them. The `Schema:` line above is the profile schema `ship-run` checks at preflight; only a `setup-skills` re-run moves it.

<!-- setup-skills: fill every `Label:` line, replace each <...>, delete these comments. -->

## Host

Host: <github | ado>

## Worktree

Carry: <comma-separated gitignored files copied one-way into the worktree, or None.>
Bootstrap: <command run once after isolate in every lane, or None.>
Audit isolation: <optional: an executable path from the checkout root that gives an audit run its own database and ports, or None.>
Disposable: <optional: comma-separated patterns for ignored output cleanup may discard with the worktree (`name/` a directory at any depth, `dir/name/` that directory from the repo root, written literally, any other pattern a basename glob; preflight refuses an empty pattern, a leading `!` or `/`, a glob with an inner `/` such as `a/*.log`, and a nested `dir/name/` with a glob character or an empty, `.` or `..` segment), or None.>

<!-- Only small dotfiles belong on Carry (.env, *.local); dependency install belongs to the local gate. Dependency and cache output (node_modules/, __pycache__/) belongs on Disposable, never Carry. -->

## Local gate

Location: <scripts/local-gate.sh>
Small node: <the syntax of one test node for --small, with an example; then a docs-class line giving the path of the changed document, with an example>
Tripwires: <anything that must run before the gate, e.g. a bundle rebuild, or None.>

## CI

Legs: <one `name: what it proves` per line; these names are what `## Verification` may defer to>
No-checks legal: <yes | no, with the reason: a path-filtered workflow may legitimately report no checks, and a repo with no PR workflow reports none ever; `yes` with `Legs: None.` is what drops `ci-wait`'s no-checks grace to zero>
Push policy: <e.g. one push per review round; minutes are metered, or Default.>

<!-- Only workflows with a pull_request trigger are legs. Name other workflows in prose here as non-PR. -->

## Reviewers

Self-review cap: <the most phase-4 self-review rounds a run spends, a whole number of 1 or more; 3 by default>
<!-- Optional, beside the cap: `Subagent limit: <minutes>`, how long a subagent call runs before ship stops it and dispatches it once more, a whole number from 1 to 119; 30 where the line is absent. Write it only when the owner asks for another value. -->

<!-- Below the `Self-review cap:` line, zero or more `### <name>` blocks, or the single line `None.` A `<name>` is letters, digits, spaces, dots, underscores and hyphens, starting with a letter or digit: preflight refuses any other heading, since `close 7` reads the Run file's reviewer list name by name. Trigger fixes how a round starts; brand decides nothing. -->

### <reviewer name>

Login: <the login(s) it reviews under>
Trigger: <auto-once | on-push | on-request>
Request: <on-request only: the mechanic that requests a round, or `comment <phrase>` for a reviewer a PR comment triggers, else None.>
Workflow: <`comment <phrase>` only: the repo-relative path, from the checkout root, of the workflow file that comment starts, whose run is the round's window; or `native codex` for native Codex review, which runs none. Every other block: None.>
Cap: <on-request: max rounds, required, no default; on-push: max rounds, or None. for an uncapped loop; auto-once: None.>
Resolve: <on-push and on-request: how a dispositioned thread is resolved, else None.>
Gating: <yes | no>
Fallback-for: <the reviewer this one stands in for, driven only when that reviewer exits not reviewed, is capped with findings (its Cap: spent, the last round's fixes changing the tree) or stops not landed (a later round did not land after a fix changed the tree); on-request only, else None.>
Quota-check: <optional, on-request only: a command ship runs from the checkout's top before each request, the PR number its last argument; exit 0 requests, 1 skips the round as `not reviewed: quota` and drives the fallback, any other exit requests anyway; else None.>
Unserved-reply: <optional, read only under `Request: comment`: a phrase of the reply this reviewer posts to an account it does not serve (native Codex: `create a Codex account`). Preflight warns, and `request-review` posts nothing and exits 3 as `not reviewed: unserved`, when the reviewer's reply to the running account's latest request in the host's recent comments holds it; else None.>
Instructions: <path of the file this reviewer reads, or None.>

## Coding standards

<one doc path, e.g. docs/contributing/coding-standards.md>

<!-- The canonical file the self-review's Standards axis and every reviewer decline derive from. -->

## Verification

<!-- Zero or more `### <name>` blocks with exactly these seven lines (and optional `Timebox:`, `Paths:`, `Teardown:`, `Screenshots:` and `Baselines:` lines after `Claims to probe:`), or the single line `None.` -->

### <verification name>

Proves: <what this proves against the real thing the repo integrates with>
Applies when: <prose the agent judges at classification, not path globs>
Run: <the command>
Needs: <the environment it needs and how to detect it>
Without it: <hand-off | defer-to-ci | blocked>
Also proven by CI: <a leg named in ## CI; required when Without it is defer-to-ci, else None.>
Claims to probe: <the external-system claims to check before building on them>

## Versioning and changelog

Tooling: <semantic-release | changesets | manual | none>
Reads: <what release tooling reads: the squash subject, a tag, a file, or None.>
In-PR requirement: <anything that must land in the PR itself, e.g. a version bump CI enforces, or None.>
Subject constraints: <reserved prefixes or formats for the squash subject, or None.>

## PR

Template: <path; fill it through its own headings rather than a raw body that bypasses it> | None.

<!-- Optional: `Merge: on-clean-gate` or `Merge: Default.`, `Body-check: <path>` for the repo's own body checker, and `Merge-gate ruler: owner|super-agent`, per profile-schema.md's Optional lines. -->

<!-- `Closes #<issue>` and the seven sections `## Why the change`, `## Change outline`, `## Special things to note`, `## Needs attention`, `## Verification`, `## Review` and `## Attribution` are core in every repo, in that order. The closing reference sits above the first `## ` heading, where a section rewrite cannot reach it. -->

## Public surface

Default.

<!-- Default. means exported or published API, CLI flags, config schema, file formats. Enumerate instead when the repo's surface is wider (gate rules, palettes, bundle inputs). -->

## Triage

File as an issue labelled `<the needs-triage label from docs/agents/triage-labels.md>`.

## Docs sync

Targets: <artifacts coupled to a change: README.md, docs/, GLOSSARY.md, a shipped skill, examples/, an issue such as map issue #<n>, whose `## ` sections ship rewrites after the merge>
Agent-facing: <every path here whose reader is an agent, whether or not it is also a docs-sync target: docs/agents/, .claude/skills/>

## Current docs

Sources: <context7, plus Microsoft Learn where the stack is Microsoft>
Pinned: <libraries whose installed version matters, or None.>

## Cloud lane

PR cap: <number, default 3, or none>
Sandbox merge: <yes, or no; no is the default where the line is absent>
Bootstrap: <path of a sandbox setup script, safe to rerun and on a workstation, or None.>

<!-- The cloud bootstrap repairs the sandbox image; it runs at the start of every run in a cloud sandbox, attended or unattended, and of any `--unattended` run, local included, so it must be safe on a workstation. PR cap: is read by the unattended lane alone. Sandbox merge: is read by `merge`, which refuses with `cloud-sandbox` in a cloud sandbox (`CLAUDE_CODE_REMOTE=true`, attended or not) unless it says yes. -->
<!-- Optional: `Skip label: <label>`, the label on issues `select` passes over in a cloud sandbox, per profile-schema.md's Optional lines. -->
