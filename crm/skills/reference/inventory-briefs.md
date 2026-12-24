# Migration inventory: review briefs for what convert left (`crm inventory briefs`)

Run `crm inventory briefs` on the convert output (`reference/inventory-convert.md`) and finish from it
every `manual-review` entry and every open `manual_review` item of a `patched` one. Give it the target
inventory convert had, so each site lists the target's names. Start with the first brief in
`index.json`: it settles the most entries. Read the brief's JSON: the Markdown leaves fields out.

- **A brief groups sites by the shape of their statement, not by their fix.** Decide each site
  from its own function, callers and registrations, then carry a decision to the next site only
  where those agree.
- **`range`** is the file and lines of the function to change. On a form or ribbon site it is the
  function in the script, and `edit_file` is the XML that registers it: the fix can need both.
- **Edit a copy, or the repository's file once convert's patch is applied there.** Later verbs check
  the inventory and the convert output by hash, so leave both folders as written.
- **A change that reaches outside `range`** (a new parameter, a function that becomes asynchronous) is the
  user's to approve, since `check-edit` fails it on `in_range`. Hand them the list: every row of `callers`
  and `registrations`, with how each `reference` and `text` row (which pass the function on, or name it in
  a string) ends up calling it.
- **`intended_change`** records the user's decision. Where the right fix changes what the function
  does, ask the user, and on a yes write their reason there: `check-edit` then accepts `different` for
  that function alone.
- **`callers` is found by name.** Empty `callers` and `registrations` do not prove a function dead:
  check for a name built at run time. Both are always empty on a site with no named function, and a
  script that defines its own function of the same name is left out.
- **`caused` entries** repeat their site. Fix the site, then decide each one: a helper with a
  `function` of its own can need the same change, and a form, ribbon or page entry can still need its
  registration or its adapter.
- **`target_names`** gives the Web API spelling of the names the target has. Resolve an `unknown` or
  `not_answered` row as `check-edit`'s are (`reference/inventory-check-edit.md`). The list can miss a name
  the target lacks, so only `check-edit` on the edited script proves its names.
- **`converted_example`**, where there is one, is a function convert rewrote with the same kind of
  registration. Match how it takes and passes its context.
- **A `component-...` brief** holds entries with no statement (XML, page markup, a whole file, a
  project file): decide each from its `reason`.

Done when every site and every `caused` entry is fixed, reported as an unknown with its `reason`, or
handed to the user; each script or page you edited passed `check-edit --brief`
(`reference/inventory-check-edit.md`); and each `not_run` check, and each XML or project file you
edited, is reported as unproven.

The briefs hold the org's code: keep them out of the repository and out of issues.
