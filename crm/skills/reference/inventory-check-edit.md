# Migration inventory: judging a finished edit (`crm inventory check-edit`)

Exit 0 covers `not_run` too, so read the status of each check. It takes the same target inventory as
convert (`reference/inventory.md` says how to extract it).

## An edit made from a review brief

Give it the edited file, `--brief`, `--original` and the target inventory. **By default it runs the
code of both files with the user's rights:** get the user's agreement first, or give `--no-run` and
report `same_behavior` as unproven.

- `--original` is the untouched file the site's `range` names, under the folder its `in` says (the
  convert output or the inventory). On a form or ribbon site that is the script, not the XML.
- Give every brief the file was edited for, by repeating `--brief`: an edit made for a brief you leave
  out fails `in_range`.
- Where some sites in the file are still open or are with a person, name each fixed one with `--site`,
  else the open ones fail `finding_gone`.

Read `not_run` before `result`: a `pass` covers none of the checks listed there. A failure's `line` is in
the file its `in` names, the edited one or the original. These checks need more than their `reason`:

- `finding_gone`: the patterns read comments too, so reword a comment that names the legacy call. On a form
  or ribbon site it reads `not_run`, since the finding is in the XML: `assess` on a new extract proves it gone.
- `in_range`: it reports the first change outside the range, so undo that one and compare the rest of the
  file with the original yourself. Where the fix needs the change, hand the site to the user.
- `web_api_names`: it reads the whole file, so it can fail on a name outside the range. Report that name
  to the user as its own task: correcting it here fails `in_range`.
- `no_dropped_code`: put the working replacement in, and delete legacy code you left in a comment. Where
  the statement has no use and deleting it is the whole fix, no edit passes this check: hand the site to
  the user with that reason. Keep one call per removed call: calls joined in a loop fail it.
- `same_behavior`: fix the code until the function reads the same. It judges a converted OData call only
  with the target inventory; where `reasons` still says the run cannot judge a request, compare the two
  requests it shows by hand and report the check as unproven. In a request moved to the Web API by hand,
  strip the braces that `getId()` puts around a record id: the Web API answers 400 to them. Where the difference is right, the
  user decides, through `intended_change` in the brief (`reference/inventory-briefs.md`).

Done when `result` is `pass`, the names are resolved as below, and each other `not_run` check is
reported as unproven.

## The Web API names

For any other script you wrote, give it only the target inventory: it then checks names and runs no
code. For a script inside an HTML page, copy the script to a `.js` file first, since `web_api_names`
does not read a page.

On `not_run`, `reasons` says whether to fix the target inventory and run the check again, or that the
script spells out no name to look up. Then read every row of `names` by `state`:

- `unknown`: the name at that `line` is wrong for the target. Correct it from `reason` or from the
  target's metadata, and run the check again.
- `not_answered`: the target inventory cannot tell, so the name is unproven. Fix the inventory as
  `reason` says and run the check again.
- `unchecked`: the check could not look the name up, and `reason` says why. Check it by hand.

Done when no row reads `unknown` and every `not_answered` and `unchecked` row is resolved or
reported as unproven. That proves names only: it does not show that the script works.
