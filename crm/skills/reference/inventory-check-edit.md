# Migration inventory: judging a finished edit (`crm inventory check-edit`)

It reads files only, needs no profile and writes no code. Exit 0 covers `not_run` too, so read the
status of each check. It takes the same target inventory as convert (`reference/inventory.md` says how
to extract it).

## An edit made from a review brief

Give it the edited file, `--brief`, `--original` and the target inventory. **By default it runs the
code of both files with the user's rights:** get the user's agreement first, or give `--no-run` and
report `same_behavior` as unproven.

- `--original` is the untouched file the site's `range` names, under the folder its `in` says (the
  convert output or the inventory). On a form or ribbon site that is the script, not the XML.
- Fixed one site of several: name it with `--site`, else the open ones fail `finding_gone`.

Read `not_run` before `result`: a `pass` covers none of the checks listed there. Then by check:

- `finding_gone`: the patterns read comments too, so reword a comment that names the legacy call.
- `in_range`: undo the change at that `line`. Where the fix needs it, hand the site to the user.
- `no_dropped_code`: put the working replacement in; `line` is in the `original` where `in` says so.
- `same_behavior`: fix the code until the function reads the same. Where the difference is right, the
  user decides, through `intended_change` in the brief (`reference/inventory-briefs.md`).
- `finding_gone` `not_run` on a form or ribbon site: its finding is in the XML, so `assess` on a new
  extract is what proves it gone.

Done when `result` is `pass`, the names are resolved as below, and each other `not_run` check is
reported as unproven.

## The Web API names

For any other script you wrote, give it only the target inventory: it then checks names and runs no
code. For a script inside an HTML page, copy the script to a `.js` file first, since `web_api_names`
does not read a page.

On `not_run`, `reasons` says whether to fix the target inventory and run the check again, or that the script spells out no
name to look up. Then read every row of `names` by `state`:

- `unknown`: the name at that `line` is wrong for the target. Correct it from `reason` or from the
  target's metadata, and run the check again.
- `not_answered`: the target inventory cannot tell, so the name is unproven. Fix the inventory as
  `reason` says and run the check again.
- `unchecked`: the check could not look the name up, and `reason` says why. Check it by hand.

Done when no row reads `unknown` and every `not_answered` and `unchecked` row is resolved or
reported as unproven. That proves names only: it does not show that the script works.
