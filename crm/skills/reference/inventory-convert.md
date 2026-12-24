# Migration inventory: convert code, brief what is left, check it applied, compare its behaviour, check its names

These verbs need no profile and never write to the repository or an org. Assess, whose
findings convert reads, is in `reference/inventory-assess.md`; the `crm-migration` skill,
when installed, says how a migration plan works the ledger.

## Converting code a rule can rewrite (`crm inventory convert`)

Run `crm inventory convert` after `assess` and `packages`; it writes only into a new
`--out` folder (`--help` has the inputs). A finding gets a patch only when its rule
names a transform. Every transform reads JavaScript web resources. The `Xrm.Page.context`,
`getServerUrl()` and OData v2 rows below also read an HTML page's inline scripts, and the
form handler row patches form XML. All of one file's rules land in one patch (one ledger
entry per rule). Plug-in projects are the one C# step (below). Which rows of
Microsoft's client API deprecation table convert:

| Rewritten (`patched`) | Manual review, code untouched |
|---|---|
| `Xrm.Page.context.getClientUrl()` and the other same-name methods to `Xrm.Utility.getGlobalContext()` | any other use of `Xrm.Page.context`, an alias |
| `getUserName`, `getUserId`, `getUserLcid`, `getOrgLcid`, `getOrgUniqueName`, `getIsAutoSaveEnabled` to the `userSettings` or `organizationSettings` property; `getTimeZoneOffsetMinutes()` to `userSettings` | a call with arguments |
| `getServerUrl()` on `Xrm.Page.context`, `Xrm.Utility.getGlobalContext()` or `GetGlobalContext()` to `getClientUrl()` (the 2011 equivalence is the rule's judgment: prove it with `inventory verify`) | any other receiver, a `GetGlobalContext` the file defines itself, a call with arguments |
| nothing for `getUserRoles()` | every `getUserRoles()` call: roles become `{id, name}` lookups, not GUID strings, so each read of the list needs review |
| `row.getData().getEntity()` to `row.data.entity` | `getData()` or `getEntity()` alone |
| `Xrm.Mobile.offline` record methods to `Xrm.WebApi.offline` | `isOfflineEnabled`, other uses |
| no-argument `data.entity.save()` to `data.save()` (now asynchronous) | `save("saveandnew")` |
| nothing | `Xrm.Utility.openEntityForm`, `openQuickCreate`, `openWebResource`, `alertDialog`, `confirmDialog`, `isActivityType`: signature or sync behaviour changes |
| nothing | `addOnKeyPress`, `removeOnKeyPress`, `fireOnKeyPress`, `showAutoComplete`, `hideAutoComplete`: only a custom control replaces them |
| nothing | every reference to the 2011 `Organization.svc` or `Discovery.svc` endpoint: each SOAP site needs a hand rewrite to the Web API (a synchronous call becomes asynchronous, with another response shape); a file whose only match is a comment, or an HTML page, gets one whole-file `manual-review` entry |
| given a target inventory, in a script web resource or an HTML page's inline script, a `GET` on a variable bound only to `new XMLHttpRequest()` in the same function, to `OrganizationData.svc` with a `$select`, onto `/api/data/v9.0/<set>`, the URL inline or built in variables (each followed to its one assignment in the same file, its literals rewritten at that assignment); the sync or async flag is kept and a generated `crm-odata-v2-adapter.js` returns the v2 response shape | a receiver bound to anything else, a `$filter` value built at run time outside a string or guid literal, `$expand`, `$skip` (the Web API pages by `@odata.nextLink`), no `$select`, a `$.ajax` call, an entity or attribute missing from the target inventory (names are never pluralised), an entity record with no `entity_set_name` (a CRM 2011 or older extract records none: re-extract the v9 target), a URL variable the follow cannot take (a function parameter, one assigned from a call's return value, assigned more than once (`+=` included), assigned in a function that does not enclose the call, never assigned or assigned from itself, or one that is not a plain variable: a `let` or `const` declared in a nested block, a destructured declaration), a non-literal entity set name, a followed variable that a non-converting call or other use also reads (all or nothing: the `manual-review` entry names the variable) |
| given a target inventory, an OData v2 write under the `GET` row's receiver, URL-follow and target inventory rules: a create (`POST` to `<Set>Set`) stays `POST`; an update or a delete (`POST` to `<Set>Set(guid'...')` with one `X-HTTP-Method` `MERGE` or `DELETE` header statement on the same request in the same function) becomes `PATCH` or `DELETE`, the header statement removed; the adapter translates the v2 body at send | what the `GET` row lists, bar the `$select` rule; an `X-HTTP-Method` value that is not a literal `MERGE` or `DELETE`, or one set more than once, in another function, not as a statement of its own, in a branch or loop the `open` statement is not in, or with anything but a literal `setRequestHeader` call or an `on` handler assignment (`req.onload = function ...`) on the request between the `open` and it, or after an `open` call that is not a statement of its own; a create to a keyed URL, an update or a delete without a key; a write URL with a query option; `$batch` or `$links`; a target inventory whose `attribute` records lack `schema_name` (or a date's `date_behavior`, or a lookup relationship's `navigation_property`): the reason says to re-extract it |
| a registered form handler gets `executionContext` and `formContext`, its `Xrm.Page.<member>` becomes `formContext.<member>`, each helper it calls (any depth) gains a `formContext` parameter that every call passes, and the form XML sets `passExecutionContext` on every registration | `Xrm.Page` in a nested callback, code no handler reaches, a helper whose name is used outside its file, a callback or recursive use, an `async` handler, a handler with another caller or an already-passing registration |
| a ribbon command function on a form gets a `primaryControl` parameter and the ribbon diff adds `PrimaryControl` as the action's first `CrmParameter` (the others keep their order) | a grid, subgrid, home page or application command, a function that is also a form handler or has a `CustomRule`, a differing command or an effective-ribbon action no diff carries as another caller, an already-passing action |

A shadowed `Xrm`, a qualified one such as `window.Xrm`, an optional chain and a call that
spans lines are manual review for every row. The exception is a context call through
`parent.Xrm` or `window.parent.Xrm`, rewritten with its qualifier kept:

- **In a page** it is rewritten only when the dependency graph shows the page on a form (a
  dashboard is not one) and no other opener of it, because `parent.Xrm` works only in a form
  container. The graph misses a page opened through `navigateTo`, by a name built at run
  time or from a component the extract left out (one outside the `--solution` scope, or a
  managed one in a whole-org extract without `--include-system`), and convert does not read a script the page loads from outside the inventory, which
  could replace `parent` or `Xrm`: check for these before you apply the patch. A `reason` about
  coverage, or a file that is unreadable or changed, is missing evidence: extract again before
  you judge the page (the whole org with `--include-system`, when it names a managed
  solution's ribbon diff), and check
  by hand a component the `reason` still names. Otherwise the
  `reason` names the opener, or says that no form holds the page: decide there whether the
  page moves onto a form or changes to `ClientGlobalContext.js.aspx` and `GetGlobalContext()`.
- **In a script** nothing checks where it loads: confirm each page that loads it is on a form.
- **An unqualified `Xrm` in a page** is rewritten only when the page loads
  `ClientGlobalContext.js.aspx`; Microsoft does not support it, so prove the page in a browser.
- **Form access from a page** (`parent.Xrm.Page.getAttribute`) and a context call outside its
  inline scripts (an `onclick` attribute) are `manual_review` items at their own lines while
  the page's other context calls are patched, so a `patched` entry can hold open items.

Read `ledger.json`:

- **`patched`** entries carry a diff per component: a proposal to review and apply,
  never proof the component works.
- **`manual-review`** entries (work them from their review briefs, below; file, line, rule, reason; `snippet`, `replacement` and
  `return_use` where known) are code the transform could not prove equivalent: an
  alias, a getUserRoles call, form access from an HTML page, a page whose rule only
  reads scripts (one whole-file entry), or a rewrite the emit gate rejected. `snippet`
  is the statement at the site, `replacement` the rule's documented fix, so finish the
  edit from them rather than rediscovering the constraint. In an HTML page follow
  `reason` instead: the `Xrm.Page` rule's `replacement` describes form handlers and
  ribbon commands, which a page has none of. On a `getUserRoles()` entry, `return_use` says how the
  list is read: `assigned`, `returned` and `argument` need the value's later reads
  traced; `member` needs each read checked against the `{id, name}` lookups (a GUID
  comparison from `.indexOf(id)` or `[0]` changes to `.id`; a `.length` count does
  not); `discarded` can be deleted; `other` needs the site read by hand and each use
  traced as for `assigned`.
- **`notes`** on an entry says its calls rely on an API Microsoft lists as deprecated
  (`parent.Xrm`) or does not support (an unqualified `Xrm` in a page). Report the
  replacement it names as a later step; the entry's `manual_review` items stay open.
- The repository diff exists only for a web resource the source map matched by hash. It
  keeps the repository file's CRLF endings and BOM, read from the map's `text_form`, so
  `git apply` takes it as written. A map from before that field gives an LF diff: re-run
  `map-source`.
- **`target_warnings`** (also `meta.warnings`) says why the target inventory cannot support
  the OData v2 rewrite. Read it first: on a warning, fix the target inventory as it says and
  re-run convert before working the ledger, since each `reason` that names `target_warnings`
  can clear with it. A table still named after a correct extract is not in the target: its
  calls are manual review. `[]` means no warning; no key means convert ran with no target
  inventory, so every v2 call is manual review.
- **`adapters`** lists each package that needs `crm-odata-v2-adapter.js`. Run convert with
  `--adapter-resource <name>` (its web resource name in the target; `{package}` expands per
  package): `crm webresource push --ledger` uploads the adapter only under a recorded name
  (`reference/webresource-ribbon.md`), and each form that loads a
  patched script lists the adapter just before its first patched library, in one patch
  with any handler fix, and the entry records the name as `web_resource`. An HTML page
  gets an adapter `<script src>` just before its first script with a rewritten OData v2
  call, a library or an inline script, in one patch. Without the flag, or where the
  registration cannot be proven (adapter listed after, no patched script, packages
  differ, the page's script tags unreadable), the form, page or ribbon command is a
  manual-review entry and the page's inline OData rewrite is dropped with it, because a
  rewritten call without the adapter throws. A ribbon command gets an action calling
  `CrmODataV2.load` from the adapter just before its first patched action, one per
  command, in one patch with any `PrimaryControl` fix. A `CustomRule` that calls a
  patched library is not patched (a rule runs at render, before any action): its
  manual-review entry names the rule and its commands, so load the adapter for it by
  hand. On an on-prem target, run a
  patched ribbon command to prove it loads the adapter. The adapter returns the first
  page only: v2's `d.__next` has no counterpart, so a caller that follows pages needs
  review.
- **A converted write fails closed.** The adapter throws an `Error` that starts
  `CrmODataV2:` and ends `nothing was sent` on a body it cannot translate (an attribute
  the target inventory lacks, a value in the wrong v2 shape, a date string that is not
  ISO 8601 on a real calendar day, a number past 15 significant digits, a null owner
  lookup or a null on a lookup that no single navigation property clears (a null lookup
  is `null` or `{Id: null, LogicalName: null}`), any null lookup when the target
  inventory is on-premises, a multi-select, file or image column) and on an `X-HTTP-Method` header
  set at run time. In verification that error is a manual-review item on the call
  site, not a server fault. On-premises v9 rejects `<nav>@odata.bind: null` and leaves
  the lookup set on `<nav>: null`, so a script that clears a lookup there needs a hand
  rewrite (a `DELETE` on `<record>/<nav>/$ref` clears it). An update sends
  `If-Match: *`, so a missing record fails (not found) instead of being created, and a
  create returns the new record in the v2 `{ d: ... }` shape.
- **`call_graph`** counts, per package, the helpers threaded, the `Xrm.Page` functions
  no handler reaches (`unreachable`) and the helpers a name used outside their file
  holds back (`boundary`); the last two are manual-review entries.
- **`residual_sites`** is the legacy code still left: per file and rule, the sites the rule still
  finds after the patches, a rule with no transform included. Measure progress by it, since a
  site can be left with no `manual-review` entry. `sites` `null` means not counted (`reason`
  says why; the summary's `uncounted` is their number): treat it as open work. Rules overlap
  on a site, so compare per rule, never as one total. Only matches in a file's text are in it:
  take registration, plug-in project, binary and field findings, and an `unknown` that names no
  rule, from the findings file.
- A component with no entry had no transformable finding; its `residual_sites` rows still count
  what the other rules found.

### Plug-in projects

A plug-in project is converted when the source map matched its assembly to exactly one
project and `--repo` names the checkout. Its ledger entry is `kind` `plugin_assembly`,
keyed by the assembly, one per work package, `rule` and `transform` both
`csproj-sdk-net462`, the id of the `assess` blocker on the same project. Apply the
`.patched.csproj` by copying it over the project, or apply the diff, which keeps the
project's CRLF endings and BOM.

A library project those projects reference gets one entry of its own, `kind` `project` and
keyed by its path. Apply it together with the projects in its `used_by`, which lists every
project that references it: one that is not a plug-in (a console tool) has no patch, so
check that it still builds against the library's new framework.

- `notes` say what the retarget decided: a `Microsoft.Xrm.Client` reference removed because
  no compiled file names the namespace and no referenced project uses it (restore it if the
  code loads the assembly by reflection, or a build fails with `CS0012` on it), and that `net462` is the supported floor while Microsoft advises 4.8.
- `patched` entries with `manual-review` lines: a `Microsoft.Xrm.Client` reference in use, or
  whose use could not be ruled out (the reason names the file or the cause), an ILMerge
  step, or a reference to a project outside `--repo` or whose path only a build resolves. Each
  stays as written.
- A whole-file `manual-review` entry with no patch: the project is not a class library,
  is already SDK-style, or is unreadable.
- The build stays outside convert. A Linux host with the .NET SDK is enough (a pilot
  built 9 of 9 converted projects that way). Add no
  `Microsoft.NETFramework.ReferenceAssemblies` line: the SDK adds that package itself. If a
  build fails with `MSB3644`, the restore feed does not serve it: fix the feed, not the project.

## Working what convert left (`crm inventory briefs`)

Run `crm inventory briefs` on the convert output and finish the `manual-review` entries from it.
Give it the target inventory convert had, so each site lists the target's names. Start with the
first brief in `index.json`: it settles the most entries.

- **A brief groups sites by the shape of their statement, not by their fix.** Decide each site
  from its own function, callers and registrations, then carry a decision to the next site only
  where those agree.
- **`caused` entries** only repeat their site. Fix the site, then look at each one: a helper listed
  there with a `function` of its own can need the same change, and a form or ribbon entry
  says in `reason` what its registration still waits for.
- **Edit `edit_file`**, inside `range`. A change that needs an edit outside it (a new parameter,
  a function that becomes asynchronous) goes to every row of `callers` too: `reference`, `text`
  and `markup` rows are uses a search for calls misses.
- **`callers` is found by name.** Empty `callers` and `registrations` mean nothing in the
  inventory names the function, which is not proof that it is dead: check for a name built at run time.
- **`target_names`** rows that read `unknown` or `not_answered` are resolved as under `check-edit` below.
- **`converted_example`** shows how convert rewrote a function registered the same way. Match its form.
- **A `component-...` brief** holds entries with no statement: read each `reason`.

The briefs hold the org's code: keep them out of the repository and out of issues.

## Checking the repository carries the patches (`crm inventory check-applied`)

`crm inventory check-applied <convert out> --repo <checkout>` is the gate between
applying the patches and building. It gives each ledger entry that patches a repository
file one status, from the file's normalized hash (no BOM, LF):

- `applied`: the file equals the patched text.
- `not_applied`: it equals the original: the patch was left out.
- `diverged`: it equals neither: the file was edited since extraction; re-run convert
  from a fresh extract.
- `missing`: the file is not there (moved or deleted).
- `not_checkable`: no repository file (a manual-review entry, or a patch for an
  inventory artifact only); it does not affect the exit code.

Exit 0 means every checkable entry is `applied`; 1 otherwise. Read `checked` too: with
`checked` 0 the exit 0 proves nothing, and `nothing_checked` is `true` when the ledger
held a patch (a warning on stderr names the reason counts).

## Comparing behaviour before and after an edit (`crm inventory compare-behavior`)

Run it on a convert output before applying the patches, and on each script finished by hand.
**It runs the scripts' code with the user's rights:** get the user's agreement first.

Exit 0 can mean nothing was compared. Read each script's `status` first, since `counts` leaves
out a script that was not compared, then each function's `state`:

- `status` `not_covered` (an OData edit, an HTML page): it needs another test.
- `status` `not_run`: `reason` says why. When `ran` is `false`, copy the `--out` folder to a
  machine with Node.js 18 or later and run `node harness.cjs` in it, then read `behavior.json`
  there. An older Node.js on this machine fails the command (exit 1) instead.
- `different`: explain its `first_difference` before the edit goes further.
- `equal`: holds for the inputs tried, so read `share_run` for how much of the script they
  reached, and `stopped` for the part of a call that was not compared. A value
  left in the script's own variables is not compared: read an edit to one by hand. It does
  not show that the script works on a form; `assess` finds the legacy calls still in it.
- `not_exercised`: report it as unproven, with its `reason`.
- An added context parameter gets the context wherever it stands: check the form or ribbon
  registration passes it.
- `only_in_edited` names functions that had no original to compare with.

To cite a script's `evidence` in a verification result, pass the file to
`crm inventory results record --evidence` (`reference/inventory-packages.md`).

## Checking the names in an edited script (`crm inventory check-edit`)

Run it on each script you wrote or finished by hand, before deploying it. For a script inside
an HTML page, copy the script to a `.js` file first. It takes the same target inventory as
convert (`reference/inventory.md` says how to extract it).

Exit 0 covers `not_run` too. In `checks`, read `status` first: on `not_run`, `reasons` says
whether to fix the target inventory and run the check again, or that the script spells out no
name to look up. Then read every row of `names` by `state`:

- `unknown`: the name at that `line` is wrong for the target. Correct it from `reason` or from the
  target's metadata, and run the check again.
- `not_answered`: the target inventory cannot tell, so the name is unproven. Fix the inventory as
  `reason` says and run the check again.
- `unchecked`: the check could not look the name up, and `reason` says why. Check it by hand.

Done when no row reads `unknown` and every `not_answered` and `unchecked` row is resolved or
reported as unproven. That proves names only: it does not show that the script works.
