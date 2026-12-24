# crm — CLI Contract

The vocabulary the `crm` CLI uses to talk to its callers — humans at a REPL and
coding agents in scripts. This context is about the *contract* (output shape,
exit codes), not D365 domain terms (which come from Microsoft: entity set,
FetchXML, solution, …).

## Language

### Output & failure

**Emit envelope**:
The single result a command produces via [`CLIContext.emit`](crm/cli.py) — either
a human rendering or, under `--json`, the `{ok, data?, error?, meta?}` object.
_Avoid_: response, output blob.

**Human render**:
The emit envelope's non-`--json` path: [`CLIContext.emit`](crm/cli.py)
hands `data` to `ReplSkin` ([`crm/utils/repl_skin.py`](crm/utils/repl_skin.py)) for
tables, key/value status lines and warnings; values are truncated by `_short_repr`
in [`crm/commands/_helpers/rendering.py`](crm/commands/_helpers/rendering.py) and
long lists capped with a "more items" line; then `CLIContext.hint` may print a
one-time next-step hint, its text keyed in `HINTS`
([`crm/core/hints.py`](crm/core/hints.py)). None of it reaches `--json` output.
_Avoid_: pretty output.

**Data payload**:
The `data` member of the emit envelope. A *curated, CLI-owned* shape
([ADR 0008](docs/adr/0008-cli-output-contract.md)) — not a
faithful passthrough of the raw D365 Web API response. The CLI normalizes it for
cross-command consistency: OData protocol keys (`@odata.context`, `@odata.etag`)
and paging links are stripped from `data` and, where useful, relocated to `meta`.
An agent learns one extraction rule, not one per command.
_Avoid_: response body, raw OData.

**Connection identity**:
Two `meta` keys injected automatically by [`CLIContext.emit`](crm/cli.py) onto
every **success** envelope from a command that resolved a backend connection —
`meta.profile` (the resolved profile name, reflecting any per-run `--profile`
override) and `meta.url` (the resolved Web API base URL,
e.g. `http://host/org/api/data/v9.1/`). Injected once at the central emit
chokepoint, not hand-set per command; where a command does pass its own
`meta.profile` (`profile add`), the gate below excludes that envelope, so
injection never overwrites it. Gating rules: (1) success envelopes only
— error envelopes keep their reserved `{status, code, category, retryable}` meta
shape unchanged; (2) a backend must have been resolved *this command* —
`connection_resolved` is reset per invocation so a subsequent REPL line over a
cached backend is not stamped; (3) `_backend` must still be live — `profile add`
invalidates it before `emit`, so its envelope is not stamped. Purely-local verbs
(`connection status`, `session`, `skill`, `profile list`, `self-update`, `repl`,
`scaffold`) never open a connection and therefore carry no connection identity.
Human output is unaffected.
_Avoid_: envelope identity (the term is "connection identity").

**Operational failure**:
A command that ran but did not achieve its effect — a D365 server error, a
client-side validation rejection, or a user-declined confirmation. Surfaces as
`emit(ok=false)` and exit code `1`.
_Avoid_: runtime error, command error, generic failure.

**Failure enrichment**:
Optional, additive detail a verb layers onto an operational failure — a fix-it
`hint` (appended to the error text; mirrored to `meta.hint` under `--json`)
and/or extra `meta` keys derived from the caught `D365Error`. The canonical
envelope is *reserved*: `meta`'s `{status, code, category, retryable}` and the
raw error text always come from the `D365Error` itself (`category` and
`retryable` from `classify_d365_error` in
[`crm/utils/d365_backend.py`](crm/utils/d365_backend.py)) and can never be
overwritten — the [`d365_errors` seam](crm/commands/_helpers/errors.py) raises if
an enrichment names a reserved key. Enrichment that costs extra reads self-gates
on `--json` at the caller (the *when-to-pay* gate), so the human render skips it.
The alternate-key hint is one instance.
_Avoid_: error detail, error context (name the specific enrichment).

**Alternate-key hint**:
A best-effort enrichment attached to an operational failure when a write hits
the alternate-key uniqueness code `0x80060892`: the entity's alternate keys,
their attributes, and the colliding `payload_values`, plus a `primary_id_hint`
when the payload also carries the primary id (the server returns the same code
for a PK collision). Owned by [`crm/core/entity.py`](crm/core/entity.py) so every
write path can reach it — emitted in `meta` on `entity create` (`--json`) and
per-row on bulk `data import` failures. The human render skips it to avoid the
extra metadata reads (the *when-to-pay* gate stays at the caller, not in core).
Self-contained: it swallows its own errors and never masks the original failure.
_Avoid_: duplicate error, key error detail.

**Next-step hint**:
Show-once *success*-path guidance ("what to try next") printed after a command's
normal output — e.g. `crm connection whoami` after `profile add`. Unlike
**failure enrichment**'s fix-it `hint`, it is **never** part of the emit envelope:
it renders only in human/REPL mode on a stdout TTY (`not json_mode`), delivered via
[`skin.hint`](crm/utils/repl_skin.py) through [`CLIContext.hint`](crm/cli.py) — never
`emit(meta=…)`. Each hint id fires at most once per `CRM_HOME` (seen ids persisted in
`hints_seen.json`); `CRM_NO_HINTS` (any value) disables the subsystem and touches no
store. Owned by [`crm/core/hints.py`](crm/core/hints.py). Agents never see it — they
have the skill and `crm describe` — so it adds no contract obligation (ADR 0008
untouched).
_Avoid_: tip, next-step guidance in JSON; do not conflate with the failure-path fix-it
`hint`.

**Usage error**:
A caller mistake that exits `2`. Classically one Click rejects before the command
body runs — unknown flag, bad parameter value, missing required argument (Click's
default). Also a **validation predicate** rejection on the CLI path: `usage_guard`
([`errors.py`](crm/commands/_helpers/errors.py)) maps the predicate's status-less
`D365Error` to a `click.UsageError`, so the *same rule* that is an **operational
failure** (exit `1`) on the `apply` / direct-core path is a usage error (exit `2`)
here — one rule, two exit codes by caller.
_Avoid_: validation error (that term is reserved for the operational-failure kind
raised inside the command body).

**Validation predicate**:
A pure rule check in `crm/core/*` (e.g. `check_formula_compat`, `parse_default` in
[`metadata_attrs.py`](crm/core/metadata_attrs.py)) that raises a status-less
`D365Error` on bad input — the *single authority* for a rule shared by the CLI and
`apply`. The CLI pre-checks it inside `usage_guard` (→ **usage error**, exit `2`,
before the backend); `apply` / direct-core callers reach it through `d365_errors`
(→ **operational failure**, exit `1`). Pure coercion with no second caller
(string→typed parsing unique to the CLI, e.g. the `--reorder` `ParamType`) stays at
the command seam instead of moving to core.
_Avoid_: validator, guard (name the predicate); ParamType (that is the coercion
adapter, not the rule).

**Exit-code contract**:
The promise that `0` = success, `1` = operational failure, `2` = usage error —
the signal a coding agent loops on. Detail beyond the code lives in the emit
envelope. Formalized in [ADR 0001](docs/adr/0001-cli-exit-code-contract.md).

**List payload**:
The data payload of a list-returning verb: always a **bare array** of row
objects in `data` (`data[0]` is the first row), for every list verb. OData
paging is relocated to `meta` — `meta.next_link` (from `@odata.nextLink`) and
`meta.count` (from `@odata.count`); a change-tracking query (`--track-changes`/
`--delta-token`) likewise relocates `meta.delta_link` (from `@odata.deltaLink`)
and the bare `meta.delta_token` lifted out of it — and per-row protocol keys
(`@odata.etag`, `@odata.*`) are stripped. No command returns the raw OData
envelope in `data`. A query capped to one server page is
self-describing: a cursor present ⇒ `meta.has_more: true` (the boolean form of
"`meta.next_link` is present") plus a `meta.warnings` advisory to page via
`meta.next_link` (or `--all`/`--max-records` on `query odata`), and a `--count`
sitting on the 5000 server ceiling with a cursor gets a second warning flagging
the count as a clamped lower bound. These cursor-driven signals reach `query
odata`/`saved`/`user`; `query fetchxml` pages via a fetch cookie, not a cursor,
so they never fire for it, and `--all`/`--max-records`/`--count` are `query
odata`-only.
_Avoid_: OData envelope, `data.value`, result wrapper.

**Normalized entity id**:
`_entity_id` (with companion `_entity_id_url`) — the CLI-synthesized, stable key
holding the affected record's GUID across the write verbs and single-record
reads, so chaining needs no per-entity primary-key knowledge. Leading underscore
marks it synthetic, distinct from the genuine PK attribute (`accountid`, …) that
still appears in a create/get full record. Present on: create (alongside the
full record), update, delete (`{deleted: true, _entity_id, _entity_id_url}`), and
`entity get`. **Not** injected per-row in list payloads — each list row carries
its own PK attribute.
_Avoid_: `id`, `recordid`, primary key (the PK is the D365 attribute; this is the
normalized synthetic key).

**Record render modes**:
A single record renders differently per output mode, each mode with a default and
one opt-out knob. **JSON**: default = the full curated record (`@odata.*` stripped,
`_entity_id` injected); `--minimal` trims it. **Human**: default = *concise* —
null/empty fields hidden, `@odata.*` suppressed, `_entity_id` hoisted first (the
primary-name attribute hoisted too only when metadata is already cached, never via
an added round-trip); `--full` expands to every field including nulls. So JSON
defaults verbose-for-agents, human defaults concise-for-people.
_Avoid_: verbose dump, minimal mode (name the specific knob: `--minimal` / `--full`).

**Shaped payload**:
The `data` payload after a client-side output shaper has run at the emit seam —
either the global `--fields KEY[,KEY...]` flag, which projects `data` down to the
named top-level keys (list rows, a single record, or — when every value is a list
of row-dicts and no requested field names a top-level key, e.g. `metadata
relationships` — inside each array, preserving the grouping), or the global
`--jq PROGRAM`
flag, which runs a jq program over `data` and puts its result back (a scalar like
`length`, or a `group_by`/`map` summary) — so an agent can fit a fat verb inside
its context budget. The two are **mutually exclusive** (using both is a usage
error, exit 2). Shaping is **post-curation** (runs after the **Data payload** /
**List payload** curation), **envelope-preserving** (only `data` changes;
`ok`/`error`/`meta` — including `next_link`/`count`/`warnings` — are untouched),
and **success-only** (error envelopes bypass shaping; dry-run previews are shaped
like any other data). A `--fields` name that matched no row/record adds a
`meta.warnings` typo tripwire; a non-object payload (e.g. a formxml string) passes
through `--fields` unchanged with a warning. `--jq` implies `--json`; an invalid
jq program is a usage error caught before any backend call, and a jq program that
fails at eval time yields an error envelope. Purely additive — no shaping flag
means byte-identical output. Human mode: `--fields` selects/orders the table
columns. Formalized in
[ADR 0023](docs/adr/0023-client-side-output-shaping.md), an addendum to ADR 0008.
_Avoid_: filter (that's a query `--filter`), `--select` (that's server-side field
selection in the request; shaping is client-side, post-response).

**Install method**:
How `crm` was installed, detected by `self-update` and surfaced as
`data.install_method` — a fixed vocabulary: `frozen` (PyInstaller binary),
`uv-tool`, `pipx`, `editable` (`pip install -e`), `pip-git` (`pip install git+…`),
`unknown`. It decides `self-update`'s action: swap-in-place (`frozen`),
consent-gated force-reinstall (`uv-tool`/`pipx`), or printed git guidance
(`editable`/`pip-git`/`unknown`). Detection is best-effort path/marker sniffing
([ADR 0027](docs/adr/0027-self-update-single-method-aware-entry-point.md)); an
ambiguous signal degrades to `unknown` (guidance, never a wrong auto-action).
_Avoid_: install type, install channel (the contract term is "install method").

### Invocation & options

**Global option**:
A root-declared option that applies to the whole invocation rather than one
command — `--json`, `--profile`, `--dry-run`, `--log-level`, `--stage-only`, … By
default a global option must precede the subcommand (`crm --json entity get …`);
a misplaced one gets a position hint. See **Dual-position global option** for the
five exceptions.
_Avoid_: floating flag, anywhere flag, persistent flag.

**Dual-position global option**:
The five global options valid **both** before and after the subcommand — `--json`,
`--fields`, `--jq`, `--profile`, `--dry-run`. Position is pure syntax with zero
semantic difference: `crm entity get accounts --json` is byte-identical to
`crm --json entity get accounts`. Implemented by injecting the five into every leaf
command ([ADR 0025](docs/adr/0025-dual-position-global-options.md)), not by argv
rewriting. Supplying one in **both** positions is a usage error (exit 2); the other
global options stay root-only.
_Disambiguation_: a D365 **global option set** (a shared picklist) is always written
"option set" in full — never shortened to "global option", which is this CLI-contract
term.

**State home**:
The one directory where crm keeps all local state: profiles, sessions, the audit
journal, caches, hints and registries, and REPL history. `CRM_HOME` relocates it;
unset or empty, it is `~/.crm`. Only a write creates it or its subdirectories; a
read never does.
_Avoid_: config dir, data dir, crm folder.

### Dry-run

**Dry-run preview**:
What a mutation returns under the global `--dry-run` flag instead of executing —
`data` carries `_dry_run: true` plus `would_*`/`_exists` keys describing the
skipped write (never the bare success key), and the envelope carries
`meta.dry_run: true`.
_Avoid_: request echo, stub response.

**Reads-execute rule**:
Under `--dry-run`, only mutations are previewed; reads (GET) always execute for
real. This is what lets a preview state live facts (`_exists`, `would_skip`)
instead of guesses. `--dry-run` means "no writes", not "no traffic".

**Multi-stage failure**:
An operational failure partway through a verb that writes in stages — the
envelope carries `meta.completed_steps` (what already happened, including any
ids minted) and `meta.failed_stage`. The error text states the recovery path;
re-running the whole verb is usually wrong once a stage has written
([ADR 0007](docs/adr/0007-record-clone-no-rollback-continue-and-report.md)).
_Avoid_: partial failure (ambiguous about whether anything was written).

### Read-only profile

**Read-only profile**:
A profile with `read_only` set — the backend refuses every org **mutation**
(non-GET Web API call, minus the read-safe action allowlist) with an operational
failure, while reads execute normally. A **guardrail, not a security boundary**:
the same-OS-user agent can hand-edit the profile JSON or mint a fresh writable
one — the real boundary is a server-side read-only security role
([ADR 0021](docs/adr/0021-read-only-profile-tty-gated-guardrail.md)). Setting it
is unrestricted (tighten anywhere); clearing it (`profile edit --no-read-only`)
requires an interactive TTY confirmation, so an agent with no TTY can't flip it
off via the CLI. A read-only refusal is an **operational failure** (`ok:false`,
exit 1) — never a **dry-run preview** (`ok:true`, exit 0); `--dry-run` is checked
first, so a read-only + dry-run mutation previews rather than refuses.
_Avoid_: locked profile, safe mode.

**CRM 2011 profile**:
A profile whose `platform` is `crm2011` (the default, `v9`, is the Web API on-prem
or Dataverse; a profile JSON without the key means `v9`). `crm profile add` saves
it when the Web API answers 404 on an NTLM profile and `RetrieveVersion` over the
SOAP `/web` endpoint answers a `5.x` build. It is **always read-only**: the flag is
forced on load and `profile edit --no-read-only` refuses, with no TTY escape. Only
`crm legacy`, `crm inventory extract` and the offline `crm inventory diff` run on it; a v9 or cloud command fails fast
naming `crm legacy`, and `crm legacy` refuses any other profile
([ADR 0031](docs/adr/0031-legacy-crm2011-read-only-soap-adapter.md)).
_Avoid_: legacy profile, SOAP profile, 2011 mode.

**Read-safe action**:
A named POST action exempt from the read-only refusal because it **extracts**
rather than mutates — the solution/translation export actions (`ExportSolution`,
`ExportSolutionAsync`, `DownloadSolutionExportData`, `ExportTranslation`). The
async export variants create a transient server-side `asyncoperation` row —
accepted, conceptually a read.
_Avoid_: whitelisted write.

### Sign-in

**Cloud profile**:
A profile whose target is Dataverse online, whatever its sign-in. Cloud-only gates
ask this question, never which scheme the profile uses.
_Avoid_: oauth profile.

**App sign-in**:
Signing in to a cloud org as an Entra app with a client secret. The org applies
its application user's security roles.
_Avoid_: client credentials (as a user-facing name), service principal login, S2S.

**Delegated sign-in**:
Signing in to a cloud org as a person, through an app the tenant registered for
that purpose. The org applies that person's own security roles. Only an explicit
login is interactive. Every other command reuses the cached sign-in or fails
asking for a new login
([ADR 0035](docs/adr/0035-delegated-entra-signin-per-tenant-app-encrypted-cache.md)).
_Avoid_: user auth, interactive auth, user OAuth.

### Apply / desired state

**Customization write**:
Any command that creates or edits a solution component — a table, column,
relationship, option set, form, view, chart, dashboard, sitemap, app, SLA, report,
web resource, plug-in registration, security role, connection role,
duplicate-detection rule, field-security profile, ribbon, a scaffolded table, a
cloned workflow, or an `apply` run. Every one files its component via
`MSCRM.SolutionUniqueName` and therefore **requires an explicit `--solution`**
(exit 2 without it, including under `--dry-run`) — a component with no named
solution is silently orphaned into only the system Default Solution
([ADR 0020](docs/adr/0020-require-explicit-solution-for-customization-writes.md)).
A deliberate Default-only write passes `--solution Default`. Distinct from a
**data-record write** (`crm create/update/delete <entity>`) and any read, which
have no solution target and are unaffected.
_Avoid_: metadata change (too narrow — it also covers plug-ins, roles, apply).

**Reconcile**:
What `apply` does to a component that already exists — read its live definition,
diff it against the spec entry, and converge: no-op if equal, update-in-place if
the divergence is updatable, refuse if destructive
([ADR 0014](docs/adr/0014-apply-convergent-desired-state-engine.md),
[ADR 0018](docs/adr/0018-apply-reconcile-wider-spec-surface.md)). Distinct from
the create path, which only seeds absent components.
_Avoid_: sync, merge, upsert.

**Adopt**:
What `apply`'s form converge does when a declared form tab or section names nothing
on the live form but exactly one unnamed live tab (or section, within its tab)
carries the same label, compared case-insensitively: it writes the declared `name`
onto that element and converges the block there, reported as a converged change
with a `name` diff. This is how a spec reaches the platform's default `General`
tab and section on a new table's main form. Zero or several same-label candidates
adopt nothing, and a named element is never adopted.
_Avoid_: claim, match (too loose: name matching is the normal path).

**Component-kind adapter**:
The single authority for one component kind inside the `apply` engine, behind a
four-slot interface — `validate` (the complete up-front block check),
`to_kwargs` (project the spec block onto its create builder), `find_live`
(read the live component), `reconcile` (diff into an ADR 0014 verdict). The
driver's walk owns only cross-kind sequencing (dependency order, planned-name
propagation, abort-on-failure); per-kind knowledge lives in the adapter.
Publisher and solution are **not** adapters — they are the target preamble a
customization write files into, not reconciled components.
_Avoid_: handler, plugin (means a D365 plug-in here), strategy.

**Export gap**:
An adapter spec key — or a whole registry kind — that `solution export-spec`
deliberately does not emit, declared as data in `export_spec.py`
(`EXPORT_GAPS` / `KINDS_NOT_EXPORTED`) with its reason and enforced by the
adapter↔export contract test. An undeclared, unemitted adapter key is a
contract-test failure, never a silent omission. Distinct from the runtime
`skipped` bucket (ADR 0019), which is per-run output; an export gap is a static
contract fact.
_Avoid_: "unsupported field" (gaps are deliberate, each with a recorded reason),
"skipped" (the runtime bucket).

**Updatable drift**:
A divergence between spec and live the platform allows editing in place; `apply`
writes only the divergent fields and reports them in the `updated` bucket. A spec
field left unset never drifts — omission is "leave as-is", not "set to empty".
_Avoid_: delta, diff.

**Replace-blocked**:
A divergence `apply` refuses because honouring it would require a destructive
drop-and-recreate — reported in the `replace_blocked` bucket with no write,
failing the run (`ok=false`, exit `1`). The operator performs the destructive
change deliberately, outside `apply`.
_Avoid_: conflict, immutable error.

**Identity divergence**:
The replace-blocked trigger — a change to a component's identity: entity
ownership, attribute data-type, a relationship's referenced/referencing entity,
`is_activity`. Not editable in place.
_Avoid_: breaking change.

**Enable-only capability**:
A table capability the platform switches on after creation but never off —
`has_notes`, `has_activities`. Enabling is **updatable drift**; an explicit
disable is **replace-blocked**.
_Avoid_: toggle (it is one-way).

**Plan**:
A saved, self-contained drift report — the resolved spec, its computed
per-component verdicts, sha256-pinned file payloads, and the target's identity
and **plan intent** — written by `--dry-run apply -o` and executed by
`apply --from-plan`. The unit of approval: what was approved is what runs
([ADR 0022](docs/adr/0022-plan-artifact-approval-gated-apply.md)).
_Avoid_: diff file, snapshot, changeset.

**Plan intent**:
The destructive and staging choices fixed when a **plan** is created —
`--prune`, `--allow-data-loss`, `--stage-only` — recorded in the plan and
replayed by `--from-plan`, never re-specified at apply time.
_Avoid_: apply flags.

**Stale plan**:
A **plan** whose recorded verdicts no longer match what reconcile recomputes
against the live org. `--from-plan` refuses it whole — zero writes, exit `1` —
and the remedy is always re-plan and re-approve.
_Avoid_: expired plan, plan conflict.

### Cloning

**Schema clone**:
A copy of a *definition* — entity schema (`metadata clone-entity`), form
(`form clone`), workflow (`workflow clone`). Operates on customization
metadata; never touches record data.
_Avoid_: bare "clone" without a qualifier.

**Record clone**:
A copy of a single *data row* (`entity clone`) — new record with the source's
attribute values, minus the never-copy set. Never touches schema.
_Avoid_: bare "clone" without a qualifier, duplicate, copy record.

**Clone pre-flight**:
Everything a record clone resolves and validates *before its first write* —
lookup target resolution (including polymorphic targets), override/unset field
validation. All failures are batched into one operational failure naming every
offending field; `--dry-run` runs the same pre-flight, so the preview is the
complete fix list against an untouched org. Scoped to the parent record:
child rows (`--with-children`) are validated per-row at clone time, and a
child failure is a multi-stage failure, not a pre-flight failure.
_Avoid_: validation pass, pre-check.

**Never-copy set**:
Attributes a record clone never copies even when metadata says they are
writable: row identities (Uniqueidentifier-typed), state/status (server
default wins on create), provenance- or privilege-gated fields
(`overriddencreatedon`), and `ownerid` (a clone is owned by its creator, like
any created record). Anything dropped is re-addable explicitly via `--override`.

**Data comparison**:
What `data compare` does with two row files (`data export` outputs or plain CSV):
pair rows by `--key` after normalizing values, and report the rows missing in B,
extra in B, mismatched, and ambiguous (a key repeated on either side or blank,
never paired). Offline: it reads no org. Differences exit 0 unless `--fail-on-diff`.
Not a **reconcile**, which converges a live component toward a spec; a
comparison only reports.
_Avoid_: reconcile, diff (that is `inventory diff` / `apply`'s plan), sync.

**Load window**:
The span between `data load-window begin` and `end` around an external load
(KingswaySoft, Azure Data Factory, `data import`). `begin` turns off, on the named
tables, the enabled plug-in steps whose assembly is not Microsoft-signed, the
activated classic workflows and the published duplicate-detection rules; `end`
turns back on only what `begin` turned off. Business rules, flows and auditing
are out of scope. The **load-window state file** is its restore record: written
before the first change (it must not exist), it holds the org id and URL, the
time, and each component's kind, id, name, table, prior state and outcome, so
`end` can run against the same org and be re-run after a partial failure.
_Avoid_: bypass (the cloud-only `BypassBusinessLogicExecution` option is a
different mechanism), maintenance mode, freeze.

### Workflow records

**Workflow definition**:
The authored, editable workflow row (type=1) — the thing a maintainer creates,
edits, activates, and deletes. All [workflow verbs](crm/core/workflow.py) operate
on definitions.
_Avoid_: parent draft (a definition is not always a draft), workflow record.

**Activation record**:
The server-created internal copy of a definition (type=2) that exists while the
definition is activated. Read-only from the caller's perspective: it cannot be
deleted, deactivated, or edited directly — operations resolve to its definition
([ADR 0013](docs/adr/0013-workflow-step-editing-onprem-direct-patch.md)).
_Avoid_: activation copy, activation row.

**Provenance wall**:
The platform's refusal to create, update, or publish a classic process
(workflow/business-rule/action — categories 0/2/3) whose `xaml` it does not
recognise as Web-application–authored. Backed by the read-only `iscrmuiworkflow`
flag and surfaced as `0x80045040` ("created outside the Microsoft Dynamics 365
Web application"). It is **provenance-sensitive, not target-sensitive**: a clone
or solution-import of *unmodified* designer xaml carries provenance and passes;
*hand-edited* xaml is rejected — verified on both orgs, via direct PATCH and via
solution import alike. On-prem has a deployment-administrator privilege escape
(`0x80045041 NotEnoughPrivilegesForXamlWorkflows`) when the org is configured to
permit non-UI XAML; cloud (Dataverse) has none, so hand-edited step authoring is
on-prem-only.
_Avoid_: "cloud block" (it is not cloud-only), "create wall" (it also blocks
update and publish).

### Customization XML

**Targeted structural editor**:
A verb that edits one component type's customization XML through its own
element grammar — it knows what a tab, a ribbon button, or a sitemap area
*is*, mutates only the intended nodes, and refuses to touch protected ones
(`classid`, fixed platform references). Today: `form` field add/remove/move,
`ribbon add-button`/`remove`, `view create`, `app build-sitemap`, `chart
create`. The only sanctioned shape for editing customization XML.
_Avoid_: generic XML primitive (a path/XPath editor that mutates arbitrary
nodes with no grammar — the silent-corruption surface the out-of-scope family
rejects), "XML surgery" (the codebase already does targeted XML editing;
"surgery" means the *unsupported* internal-serialization kind below).

**Internal-serialization surgery**:
Hand-writing or rewriting an *undocumented* internal serialization format with
no supported Web API write path — BPF `clientdata`/process XAML authoring
(#37), solution clone via export→GUID-regen→reimport (#166). Out of scope:
no supported API, broad silent-corruption surface, live-org-only verification.
Distinct from a targeted structural editor, which operates on documented
customization XML through a known grammar.

### Migration inventory

**Migration inventory**:
One extraction's complete, descriptive record of an org's customizations: every
component read, its raw artifacts, and the evidence of how complete the read was.
Its JSON index is the **inventory manifest**. A migration inventory describes what
is deployed; it is never a desired state to converge to
([ADR 0032](docs/adr/0032-inventory-descriptive-contract-keyed-by-component-key.md)).
Bare "inventory" elsewhere (`org brief`, `solution components --save`,
`workflow migration-assess`) means an informal listing, never this artifact.
_Avoid_: snapshot (the artifact is the same whatever stage it was taken at),
baseline (the role one plays in a comparison, not a kind of artifact),
spec (the apply desired state), org brief (a capped summary for orientation).

**Usage**:
One component's (entity, plug-in, workflow, custom column) `{state, signal, value, as_of, reason}`, read by a listing's `--in-use`
flag, or recorded per row in an inventory manifest by `inventory extract --with-usage`, or on a custom column by `--with-fill-counts` (signal `column_fill`: `used` once any row fills it, `value` its count, null above the aggregate query record limit). `state` is `used`, `unused` or `unknown`: `unknown` (a failed read, a source with no
signal) is never `unused`. Only positive evidence or a confirmed empty entity changes a
row. `--in-use` drops `unused` rows; `--exclude-unknown` also drops `unknown` ones.
Owned by [`crm/core/usage.py`](crm/core/usage.py).
_Avoid_: activity, in-use state (the field is `usage.state`).

**Component key**:
The natural identity of a component within its kind, such as an entity's logical
name, a web resource's name, or a plug-in type's assembly plus full type name, by
which two migration inventories' records are matched. A component's GUID is
recorded but never decides a match, since a migration route may not preserve it.
Two records sharing a key in one migration inventory are **ambiguous**, never
silently matched.
_Avoid_: id (means the GUID), name (not unique for every kind).

**Solution membership**:
A component is a member of a solution when the solution holds it directly or holds
the parent that carries it: an entity carries its forms and views, a plug-in
assembly its plug-in types, a step its images. It is what the solution exports. A
direct holding is one `solutioncomponent` row, which a migration inventory records
as a `solution_membership` record. CRM 2011 keeps no row for views and most entity
forms, so `crm legacy components --solution` reads them through their entity; on
v9 and cloud an entity held without its subcomponents carries only the ones the
solution lists on their own.
_Avoid_: solution contents.

**Kind coverage**:
How completely a migration inventory read one component kind: complete, partial,
unsupported, or failed, with the evidence that says so. A capped or truncated read
is partial, never complete.
_Avoid_: count, completeness flag.

**Extraction gap**:
Something the source org cannot expose to an extraction (an assembly stored on
disk or in the GAC, an ISV page, an external integration), recorded in the
migration inventory as an explicit entry rather than left out. Distinct from an **export
gap**, which is a deliberate omission of `solution export-spec`.
_Avoid_: missing component, export gap.

**Source map**:
One migration inventory's custom web resources and plug-ins matched to the files and
projects of an application repository checkout, each with a status (matched, stale,
ambiguous, candidate, missing source) and the evidence behind it. Only a content hash
or a declaration in the registered assembly's project is a match; a name alone is not.
_Avoid_: source code link, traceability matrix.

**Work package**:
One repair job: a connected group of components and their source files that must
change together, with the consumers they affect and what verifies the repair.
Shared libraries and assemblies belong to one package, not one per consumer.
_Avoid_: task, ticket, batch.

**Verification result**:
One verification requirement's recorded outcome (pass, fail, blocked, not tested) with
its evidence: the artifacts the check produced, each with its hash. A work package
states its verification requirements; a verification results file records their
results against one packages output. A pass without
evidence is not a pass: `crm inventory verify` counts it as not tested, and calls a work
package complete only when every requirement passed with evidence.
_Avoid_: test result (the check may be manual or a browser run), status.

**Negative control**:
A deliberately introduced regression whose check must fail, recorded to prove the check
can detect a broken repair. A control that passes has escaped: the check proves
nothing, so its requirement is not tested.
_Avoid_: negative test (a test of invalid input), canary.

**Compatibility rule**:
A check, qualified by the source and target versions it applies to and backed by
a cited Microsoft source, that classifies a component for one migration step
([ADR 0033](docs/adr/0033-second-shipped-skill-and-compatibility-rules-as-data.md)).
_Avoid_: check (too general), lint.

**Compatibility finding**:
The compatibility verdict on one component, from the rules that apply to it, with its evidence: a
blocker, deprecated (works today, removed later), optional modernization,
unknown, or clear (the rules that apply found nothing). An **uncovered kind** gets one
entry for the kind with its record count, never silence, and its records get no
"no rule" finding; a component of a covered kind that no rule selects gets an unknown
finding, never none.
_Avoid_: issue, warning, error.

**Uncovered kind**:
A component kind that no rule active in an assessment run names: a rule is active when it
names the target, its source version range holds the inventory's version, and the run gave
the input it needs (`--source-host`, or `--source-map` with `--repo`). The assessment rolls
it up to one `uncovered_kinds` entry with its record count and the reason "no rule".
_Avoid_: unsupported kind, unruled kind.

**Code conversion**:
Rewriting a component's legacy code to a target-compatible form by transforms whose every
edit is proven equivalent, run offline over a migration inventory and, when present, its source map
([ADR 0034](docs/adr/0034-deterministic-code-conversion-writes-patches-only.md)).
Web resource text comes from the migration inventory, C# from the mapped application
repository. Distinct from remediation, which also covers redesign work no rule can do.
_Avoid_: migration (the whole program), codemod (one rule's implementation), upgrade.

**Conversion patch**:
A unified diff of one component's code produced by code conversion. It changes
nothing until someone applies it.
_Avoid_: fix, remediation.

**Transform**:
The tested rewrite a compatibility rule names for code conversion. It applies only to a
component carrying that rule's finding.
_Avoid_: codemod, fixer, conversion rule.

**Manual-review entry**:
A place where a compatibility rule with a transform matched legacy code but the transform
could not prove an equivalent rewrite, recorded with its file, line, rule and reason and left unchanged. It may also carry a `snippet` of the statement, the rule's `replacement` and, for a `getUserRoles()` call, a `return_use`: optional fields a reader that ignores unknown fields can skip. An entry that only repeats another of its work package names that one as its cause.
_Avoid_: TODO, warning, low-confidence rewrite.

**Shape**:
What two manual-review entries share when the statements at their sites differ only in names and
literals: a hash of the full statement's syntax tokens, each name and literal masked. The same
shape does not mean the same fix.
_Avoid_: pattern, duplicate, similarity (no score is given).

**Review brief**:
The page `crm inventory briefs` writes for one shape, or for one component whose entries have no
statement: each site's function, callers, registrations, target names and verification
requirements, for a person or an agent to decide the fix from. An entry with a cause is listed
under it. A brief holds the source org's code and proposes no edit.
_Avoid_: agent brief (the triage comment on an issue), task, suggestion.

**Residual site**:
A place where a compatibility rule still matches a file's text after code conversion, counted per
file and rule on the patched text, or on the extracted text of a file with no patch. A rule with
no transform has residual sites too, and so does a site no manual-review entry explains. A site
that two rules match counts once for each.
_Avoid_: leftover, remaining issue, manual-review entry (a site a transform refused, with its reason).

**Side-by-side run**:
Running an original script and its edited version, offline, against the same recording
stand-in with the same inputs, and comparing what each function did
([ADR 0039](docs/adr/0039-node-is-an-optional-external-tool.md)). A function reads `equal`
(at least one recorded effect, all the same), `different` or `not_exercised` (no effect, or a request the run cannot judge).
`equal` proves no change in behaviour for the inputs tried, never that a code conversion is
complete: a leftover `Xrm.Page` site reads `equal`. An OData v2 request and the Web API request that
took its place are compared by what they ask for, which needs a target inventory.
_Avoid_: regression test, simulation, parity check.

**Planted fault**:
A small wrong edit the side-by-side run puts in its own copy of an edited script, in memory, to see whether
the comparison notices. A caught fault makes a function read `different`; a missed one shows
code that an `equal` does not cover.
_Avoid_: mutation, mutant, injected bug.

**Edit check**:
Judging one file that a person or an agent edited, offline, without writing code or giving a score
([ADR 0034](docs/adr/0034-deterministic-code-conversion-writes-patches-only.md)): against its review
brief and the file it started from, or only against a target inventory. Each check reads `pass`,
`fail` or `not_run` (it lacked what it needs). A name the script
uses reads `unknown` (the target lacks it), `not_answered` (the inventory cannot tell) or
`unchecked` (the check could not look it up). A pass never covers a `not_run` check or an
`unchecked` name, and never makes a package complete.
_Avoid_: lint, validation, script score.

**Intended change**:
The reason a person writes in a review brief's site when its fix is meant to change what the function
does. The edit check then lets that function alone read `different`.
_Avoid_: exception, waiver, override.

**Ribbon diff**:
The customizer's own ribbon changes for one entity or the application, as a solution
imports them. Distinct from the compiled ribbon, the effective merge of system and
custom definitions that the org renders, which cannot be imported. An inventory records
it as the `ribbon_diff` kind, read from a solution export.
_Avoid_: ribbon (ambiguous between the two), RibbonDiffXml (the element, not the concept).

## Relationships

- Every **operational failure** is an **emit envelope** with `ok=false` and exits `1`.
- A **failure enrichment** only *adds* to an **operational failure** — it never
  alters the reserved `{status, code, category, retryable}` or the raw error text.
- A **usage error** is rejected by Click and exits `2`. Without `--json` it prints
  raw Click text; under `--json` the root group renders it as an `{ok: false, error}`
  envelope on stdout (still exit `2`, never `1`) — it does not flow through `emit`.
- The **exit-code contract** is the union: `{0 success, 1 operational failure, 2 usage error}`.
- A **validation predicate** is one rule with two exit codes by caller: a **usage
  error** (exit `2`) when the CLI pre-checks it via `usage_guard`, an **operational
  failure** (exit `1`) when `apply` / direct-core reaches it via `d365_errors`.
- A **clone pre-flight** failure is an **operational failure** (exit `1`) that
  occurs before any write — the org is untouched.
- An **activation record** always belongs to exactly one **workflow definition**
  (its parent); deleting or deactivating the definition removes it.
- A **dry-run preview** is a successful **emit envelope** (`ok: true`, exit `0`)
  with `meta.dry_run: true` — a previewed write is not an **operational failure**.
- A **reconcile** read runs under a **dry-run preview** (the reads-execute rule):
  only its write is suppressed, so the preview surfaces **updatable drift** as a
  field-level diff and **replace-blocked** components without touching the org.

## Example dialogue

> **Agent author:** "If `entity create` hits a 412 from the server, what does my script see?"
> **Maintainer:** "An **operational failure** — exit `1`, and the **emit envelope** carries `meta.status: 412`. If instead you passed a flag that doesn't exist, that's a **usage error**, exit `2`, before the command even runs."

## Flagged ambiguities

- "validation error" was used for both a bad `--flag` (Click, exit 2) and an
  in-command rejection (emit, exit 1). Resolved by *when* the check fires: a
  caller mistake caught **before any backend call** — a bad flag or a bad flag
  *combination* like `--bind-id` without `--bind-set` — is a **usage error**
  (exit 2, #713); an in-command rejection that depends on **server data** (e.g.
  `--solution X is not a managed solution`) is an **operational failure** (exit 1).
- "preview" meant both the request echo a read returned under `--dry-run` and
  the would-write description a mutation returned. Resolved by the
  **reads-execute rule**: reads are never previewed; **dry-run preview** refers
  only to mutations.
