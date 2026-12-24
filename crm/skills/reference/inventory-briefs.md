# Migration inventory: review briefs for what convert left (`crm inventory briefs`)

Run `crm inventory briefs` on the convert output (`reference/inventory-convert.md`) and finish the `manual-review` entries from it.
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
- **`target_names`** rows that read `unknown` or `not_answered` are resolved as `check-edit`'s are
  (`reference/inventory-convert.md`).
- **`converted_example`** shows how convert rewrote a function registered the same way. Match its form.
- **A `component-...` brief** holds entries with no statement: read each `reason`.

The briefs hold the org's code: keep them out of the repository and out of issues.
