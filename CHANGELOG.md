# Changelog

All notable changes to `crm` are documented in this file.

The format is loosely based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).
Releases from 0.12.0 on are cut automatically by python-semantic-release from
Conventional Commit messages; new version sections are inserted below this line.

<!-- version list -->

## v1.137.2 (2026-12-24)

### Bug Fixes

- **inventory**: Keep a substitution in any quotes a dynamic opener name
  ([#1469](https://github.com/Gharib89/crm/pull/1469),
  [`7600e8d`](https://github.com/Gharib89/crm/commit/7600e8d07e2050d91f8ae045f5f9b35abacbb2f6))

- **inventory**: Read a template-literal or entity-quoted opener name as a literal
  ([#1469](https://github.com/Gharib89/crm/pull/1469),
  [`7600e8d`](https://github.com/Gharib89/crm/commit/7600e8d07e2050d91f8ae045f5f9b35abacbb2f6))


## v1.137.1 (2026-12-24)

### Bug Fixes

- **inventory**: Bound an unbalanced value's reference to the bracket's line
  ([#1468](https://github.com/Gharib89/crm/pull/1468),
  [`6fc44e8`](https://github.com/Gharib89/crm/commit/6fc44e8a757cd330885e7d54cb665be7509d81ff))

- **inventory**: End a webresourceName value at the quote that closes an attribute
  ([#1468](https://github.com/Gharib89/crm/pull/1468),
  [`6fc44e8`](https://github.com/Gharib89/crm/commit/6fc44e8a757cd330885e7d54cb665be7509d81ff))

- **inventory**: Graph sees a page opened through webresourceName
  ([#1468](https://github.com/Gharib89/crm/pull/1468),
  [`6fc44e8`](https://github.com/Gharib89/crm/commit/6fc44e8a757cd330885e7d54cb665be7509d81ff))

- **inventory**: Keep an unbalanced webresourceName value dynamic
  ([#1468](https://github.com/Gharib89/crm/pull/1468),
  [`6fc44e8`](https://github.com/Gharib89/crm/commit/6fc44e8a757cd330885e7d54cb665be7509d81ff))

- **inventory**: Read a webresourceName that ends at a page's script or attribute
  ([#1468](https://github.com/Gharib89/crm/pull/1468),
  [`6fc44e8`](https://github.com/Gharib89/crm/commit/6fc44e8a757cd330885e7d54cb665be7509d81ff))

- **inventory**: Read the webresourceName shapes the self-review found
  ([#1468](https://github.com/Gharib89/crm/pull/1468),
  [`6fc44e8`](https://github.com/Gharib89/crm/commit/6fc44e8a757cd330885e7d54cb665be7509d81ff))

- **inventory**: See a page opened through navigateTo webresourceName
  ([#1468](https://github.com/Gharib89/crm/pull/1468),
  [`6fc44e8`](https://github.com/Gharib89/crm/commit/6fc44e8a757cd330885e7d54cb665be7509d81ff))


## v1.137.0 (2026-12-24)

### Bug Fixes

- **inventory**: Compare-behavior compares the options of a fetch it answers
  ([#1466](https://github.com/Gharib89/crm/pull/1466),
  [`0cc513e`](https://github.com/Gharib89/crm/commit/0cc513e9f359b486e8263eb7adcf638798dbb307))

- **inventory**: Compare-behavior judges a filter on a value of the form again
  ([#1466](https://github.com/Gharib89/crm/pull/1466),
  [`0cc513e`](https://github.com/Gharib89/crm/commit/0cc513e9f359b486e8263eb7adcf638798dbb307))

- **inventory**: Compare-behavior keeps fetch options apart from request fields
  ([#1466](https://github.com/Gharib89/crm/pull/1466),
  [`0cc513e`](https://github.com/Gharib89/crm/commit/0cc513e9f359b486e8263eb7adcf638798dbb307))

- **inventory**: Compare-behavior never reads an unjudged request as equal
  ([#1466](https://github.com/Gharib89/crm/pull/1466),
  [`0cc513e`](https://github.com/Gharib89/crm/commit/0cc513e9f359b486e8263eb7adcf638798dbb307))

- **inventory**: Compare-behavior refuses a ledger entry whose package is no text
  ([#1466](https://github.com/Gharib89/crm/pull/1466),
  [`0cc513e`](https://github.com/Gharib89/crm/commit/0cc513e9f359b486e8263eb7adcf638798dbb307))

- **inventory**: Compare-behavior tells refused requests of one line apart
  ([#1466](https://github.com/Gharib89/crm/pull/1466),
  [`0cc513e`](https://github.com/Gharib89/crm/commit/0cc513e9f359b486e8263eb7adcf638798dbb307))

- **inventory**: Compare-behavior's table says why a request was not judged
  ([#1466](https://github.com/Gharib89/crm/pull/1466),
  [`0cc513e`](https://github.com/Gharib89/crm/commit/0cc513e9f359b486e8263eb7adcf638798dbb307))

### Documentation

- **inventory**: Describe OData comparison and planted faults
  ([#1466](https://github.com/Gharib89/crm/pull/1466),
  [`0cc513e`](https://github.com/Gharib89/crm/commit/0cc513e9f359b486e8263eb7adcf638798dbb307))

### Features

- **inventory**: Compare-behavior covers OData edits and planted faults
  ([#1466](https://github.com/Gharib89/crm/pull/1466),
  [`0cc513e`](https://github.com/Gharib89/crm/commit/0cc513e9f359b486e8263eb7adcf638798dbb307))


## v1.136.0 (2026-12-24)

### Bug Fixes

- **inventory**: Check-edit accepts a changed guard and alias, and sees calls that never ran
  ([#1464](https://github.com/Gharib89/crm/pull/1464),
  [`e2e13da`](https://github.com/Gharib89/crm/commit/e2e13da933ee93490ee0950d13c5534a4cf02eec))

- **inventory**: Check-edit credits a guard and an alias once, and sees changed parts that never ran
  ([#1464](https://github.com/Gharib89/crm/pull/1464),
  [`e2e13da`](https://github.com/Gharib89/crm/commit/e2e13da933ee93490ee0950d13c5534a4cf02eec))

- **inventory**: Check-edit prints each reason in full
  ([#1464](https://github.com/Gharib89/crm/pull/1464),
  [`e2e13da`](https://github.com/Gharib89/crm/commit/e2e13da933ee93490ee0950d13c5534a4cf02eec))

- **inventory**: Check-edit reads not_run or fail where it passed unjudged edits
  ([#1464](https://github.com/Gharib89/crm/pull/1464),
  [`e2e13da`](https://github.com/Gharib89/crm/commit/e2e13da933ee93490ee0950d13c5534a4cf02eec))

### Documentation

- **inventory**: The edit check against a review brief and its three-try loop
  ([#1464](https://github.com/Gharib89/crm/pull/1464),
  [`e2e13da`](https://github.com/Gharib89/crm/commit/e2e13da933ee93490ee0950d13c5534a4cf02eec))

### Features

- **inventory**: Check-edit judges a finished edit against its review brief
  ([#1464](https://github.com/Gharib89/crm/pull/1464),
  [`e2e13da`](https://github.com/Gharib89/crm/commit/e2e13da933ee93490ee0950d13c5534a4cf02eec))

### Testing

- **inventory**: Clear a made-up site's function without losing its type
  ([#1464](https://github.com/Gharib89/crm/pull/1464),
  [`e2e13da`](https://github.com/Gharib89/crm/commit/e2e13da933ee93490ee0950d13c5534a4cf02eec))


## v1.135.0 (2026-12-24)

### Bug Fixes

- **inventory**: Find callers that reach a function through window or parent
  ([#1463](https://github.com/Gharib89/crm/pull/1463),
  [`18813ec`](https://github.com/Gharib89/crm/commit/18813ec9ab6cbe2081c5dfa375b3ad99a312a65a))

- **inventory**: Give each review entry its own id and check what briefs reads
  ([#1463](https://github.com/Gharib89/crm/pull/1463),
  [`18813ec`](https://github.com/Gharib89/crm/commit/18813ec9ab6cbe2081c5dfa375b3ad99a312a65a))

- **inventory**: Keep a form marked unread when another one shares its key
  ([#1463](https://github.com/Gharib89/crm/pull/1463),
  [`18813ec`](https://github.com/Gharib89/crm/commit/18813ec9ab6cbe2081c5dfa375b3ad99a312a65a))

- **inventory**: Keep the requirement of a form or ribbon read only in part
  ([#1463](https://github.com/Gharib89/crm/pull/1463),
  [`18813ec`](https://github.com/Gharib89/crm/commit/18813ec9ab6cbe2081c5dfa375b3ad99a312a65a))

- **inventory**: List every requirement of a function's forms and ribbons
  ([#1463](https://github.com/Gharib89/crm/pull/1463),
  [`18813ec`](https://github.com/Gharib89/crm/commit/18813ec9ab6cbe2081c5dfa375b3ad99a312a65a))

- **inventory**: Read a $select after other options and guess no table
  ([#1463](https://github.com/Gharib89/crm/pull/1463),
  [`18813ec`](https://github.com/Gharib89/crm/commit/18813ec9ab6cbe2081c5dfa375b3ad99a312a65a))

- **inventory**: Report a name only against the table the code says it is of
  ([#1463](https://github.com/Gharib89/crm/pull/1463),
  [`18813ec`](https://github.com/Gharib89/crm/commit/18813ec9ab6cbe2081c5dfa375b3ad99a312a65a))

- **inventory**: Show no unfinished function as converted, keep causes in one script
  ([#1463](https://github.com/Gharib89/crm/pull/1463),
  [`18813ec`](https://github.com/Gharib89/crm/commit/18813ec9ab6cbe2081c5dfa375b3ad99a312a65a))

### Documentation

- **inventory**: Correct what the review briefs pages claim
  ([#1463](https://github.com/Gharib89/crm/pull/1463),
  [`18813ec`](https://github.com/Gharib89/crm/commit/18813ec9ab6cbe2081c5dfa375b3ad99a312a65a))

- **inventory**: Review briefs in the how-to, glossary and shipped skills
  ([#1463](https://github.com/Gharib89/crm/pull/1463),
  [`18813ec`](https://github.com/Gharib89/crm/commit/18813ec9ab6cbe2081c5dfa375b3ad99a312a65a))

- **skills**: Give the review briefs their own skill page
  ([#1463](https://github.com/Gharib89/crm/pull/1463),
  [`18813ec`](https://github.com/Gharib89/crm/commit/18813ec9ab6cbe2081c5dfa375b3ad99a312a65a))

### Features

- **inventory**: Crm inventory briefs groups manual-review entries by code shape
  ([#1463](https://github.com/Gharib89/crm/pull/1463),
  [`18813ec`](https://github.com/Gharib89/crm/commit/18813ec9ab6cbe2081c5dfa375b3ad99a312a65a))

- **inventory**: Review briefs group manual-review entries by code shape
  ([#1463](https://github.com/Gharib89/crm/pull/1463),
  [`18813ec`](https://github.com/Gharib89/crm/commit/18813ec9ab6cbe2081c5dfa375b3ad99a312a65a))

- **inventory**: The convert ledger names each review entry's cause and shape
  ([#1463](https://github.com/Gharib89/crm/pull/1463),
  [`18813ec`](https://github.com/Gharib89/crm/commit/18813ec9ab6cbe2081c5dfa375b3ad99a312a65a))

### Testing

- **inventory**: Type the broken ribbon fixture ([#1463](https://github.com/Gharib89/crm/pull/1463),
  [`18813ec`](https://github.com/Gharib89/crm/commit/18813ec9ab6cbe2081c5dfa375b3ad99a312a65a))


## v1.134.0 (2026-12-24)

### Bug Fixes

- **inventory**: Check-edit follows an address held in a name the script never declares
  ([#1462](https://github.com/Gharib89/crm/pull/1462),
  [`bb29c0b`](https://github.com/Gharib89/crm/commit/bb29c0b7c8a8ce472f9800d973d97819e2ccf447))

- **inventory**: Check-edit follows an address on through a second name and reads a shorthand
  property ([#1462](https://github.com/Gharib89/crm/pull/1462),
  [`bb29c0b`](https://github.com/Gharib89/crm/commit/bb29c0b7c8a8ce472f9800d973d97819e2ccf447))

- **inventory**: Check-edit follows no name through a call that can change it
  ([#1462](https://github.com/Gharib89/crm/pull/1462),
  [`bb29c0b`](https://github.com/Gharib89/crm/commit/bb29c0b7c8a8ce472f9800d973d97819e2ccf447))

- **inventory**: Check-edit lists an address that gets more text elsewhere and rules no lookup out
  unread ([#1462](https://github.com/Gharib89/crm/pull/1462),
  [`bb29c0b`](https://github.com/Gharib89/crm/commit/bb29c0b7c8a8ce472f9800d973d97819e2ccf447))

- **inventory**: Check-edit lists run-time text joined to the end of a finished URL part
  ([#1462](https://github.com/Gharib89/crm/pull/1462),
  [`bb29c0b`](https://github.com/Gharib89/crm/commit/bb29c0b7c8a8ce472f9800d973d97819e2ccf447))

- **inventory**: Check-edit lists what it cannot follow and no longer fails valid scripts
  ([#1462](https://github.com/Gharib89/crm/pull/1462),
  [`bb29c0b`](https://github.com/Gharib89/crm/commit/bb29c0b7c8a8ce472f9800d973d97819e2ccf447))

- **inventory**: Check-edit reads a version built in pieces and excuses only the key that changes
  ([#1462](https://github.com/Gharib89/crm/pull/1462),
  [`bb29c0b`](https://github.com/Gharib89/crm/commit/bb29c0b7c8a8ce472f9800d973d97819e2ccf447))

- **inventory**: Check-edit rules no column out from a --solution target and reads later alternate
  keys ([#1462](https://github.com/Gharib89/crm/pull/1462),
  [`bb29c0b`](https://github.com/Gharib89/crm/commit/bb29c0b7c8a8ce472f9800d973d97819e2ccf447))

### Features

- **inventory**: Check-edit finds Web API names the target does not have
  ([#1462](https://github.com/Gharib89/crm/pull/1462),
  [`bb29c0b`](https://github.com/Gharib89/crm/commit/bb29c0b7c8a8ce472f9800d973d97819e2ccf447))


## v1.133.1 (2026-12-23)

### Bug Fixes

- **inventory**: Keep a Microsoft.Xrm.Client reference when a build task adds compiled files
  ([#1461](https://github.com/Gharib89/crm/pull/1461),
  [`f921178`](https://github.com/Gharib89/crm/commit/f9211783b5cda6981a19d86f269d8eac45379f10))

- **inventory**: Keep a Microsoft.Xrm.Client reference when a link, a build file or an alias hides
  its use ([#1461](https://github.com/Gharib89/crm/pull/1461),
  [`f921178`](https://github.com/Gharib89/crm/commit/f9211783b5cda6981a19d86f269d8eac45379f10))

- **inventory**: Keep a Microsoft.Xrm.Client reference when a referenced library uses it
  ([#1461](https://github.com/Gharib89/crm/pull/1461),
  [`f921178`](https://github.com/Gharib89/crm/commit/f9211783b5cda6981a19d86f269d8eac45379f10))

- **inventory**: Keep a Microsoft.Xrm.Client reference when a referenced project does not parse
  ([#1461](https://github.com/Gharib89/crm/pull/1461),
  [`f921178`](https://github.com/Gharib89/crm/commit/f9211783b5cda6981a19d86f269d8eac45379f10))

- **inventory**: Keep a project reference's review line right after an encoded line break
  ([#1461](https://github.com/Gharib89/crm/pull/1461),
  [`f921178`](https://github.com/Gharib89/crm/commit/f9211783b5cda6981a19d86f269d8eac45379f10))

- **inventory**: Read a project reference list over lines, and name one only a build resolves
  ([#1461](https://github.com/Gharib89/crm/pull/1461),
  [`f921178`](https://github.com/Gharib89/crm/commit/f9211783b5cda6981a19d86f269d8eac45379f10))

- **inventory**: Read every referenced library, and report a project whose encoding is unsupported
  ([#1461](https://github.com/Gharib89/crm/pull/1461),
  [`f921178`](https://github.com/Gharib89/crm/commit/f9211783b5cda6981a19d86f269d8eac45379f10))

- **inventory**: The plug-in project retarget drops an unused Microsoft.Xrm.Client, swaps the
  workflow assembly and follows library projects
  ([#1461](https://github.com/Gharib89/crm/pull/1461),
  [`f921178`](https://github.com/Gharib89/crm/commit/f9211783b5cda6981a19d86f269d8eac45379f10))

- **inventory**: Treat a project that names its SDK in an element as SDK-style
  ([#1461](https://github.com/Gharib89/crm/pull/1461),
  [`f921178`](https://github.com/Gharib89/crm/commit/f9211783b5cda6981a19d86f269d8eac45379f10))

- **inventory**: Treat a project that names its SDK on an import as SDK-style
  ([#1461](https://github.com/Gharib89/crm/pull/1461),
  [`f921178`](https://github.com/Gharib89/crm/commit/f9211783b5cda6981a19d86f269d8eac45379f10))

### Testing

- **inventory**: Match the unlistable folder on Windows paths too
  ([#1461](https://github.com/Gharib89/crm/pull/1461),
  [`f921178`](https://github.com/Gharib89/crm/commit/f9211783b5cda6981a19d86f269d8eac45379f10))


## v1.133.0 (2026-12-23)

### Bug Fixes

- **inventory**: Convert checks the artifacts its page placement proof reads
  ([#1460](https://github.com/Gharib89/crm/pull/1460),
  [`796fec7`](https://github.com/Gharib89/crm/commit/796fec771f1f6d0bb4bdfdd51514a852027c02b4))

- **inventory**: Convert finds a page's library when its address has the org in it
  ([#1460](https://github.com/Gharib89/crm/pull/1460),
  [`796fec7`](https://github.com/Gharib89/crm/commit/796fec771f1f6d0bb4bdfdd51514a852027c02b4))

- **inventory**: Convert names the library behind each unproven page global
  ([#1460](https://github.com/Gharib89/crm/pull/1460),
  [`796fec7`](https://github.com/Gharib89/crm/commit/796fec771f1f6d0bb4bdfdd51514a852027c02b4))

- **inventory**: Convert proves a page's Xrm and parent against the scripts it loads
  ([#1460](https://github.com/Gharib89/crm/pull/1460),
  [`796fec7`](https://github.com/Gharib89/crm/commit/796fec771f1f6d0bb4bdfdd51514a852027c02b4))

- **inventory**: Convert reads a solution extract's ribbon diffs as opener evidence
  ([#1460](https://github.com/Gharib89/crm/pull/1460),
  [`796fec7`](https://github.com/Gharib89/crm/commit/796fec771f1f6d0bb4bdfdd51514a852027c02b4))

- **inventory**: Convert reads undeclared and subscript globals of a page's libraries
  ([#1460](https://github.com/Gharib89/crm/pull/1460),
  [`796fec7`](https://github.com/Gharib89/crm/commit/796fec771f1f6d0bb4bdfdd51514a852027c02b4))

- **inventory**: Convert takes no page placement proof from an incomplete extract
  ([#1460](https://github.com/Gharib89/crm/pull/1460),
  [`796fec7`](https://github.com/Gharib89/crm/commit/796fec771f1f6d0bb4bdfdd51514a852027c02b4))

- **inventory**: Convert wants every ribbon diff of a solution extract before it proves a page
  ([#1460](https://github.com/Gharib89/crm/pull/1460),
  [`796fec7`](https://github.com/Gharib89/crm/commit/796fec771f1f6d0bb4bdfdd51514a852027c02b4))

### Documentation

- **inventory**: List both extract scopes that hide a page's opener in the skill
  ([#1460](https://github.com/Gharib89/crm/pull/1460),
  [`796fec7`](https://github.com/Gharib89/crm/commit/796fec771f1f6d0bb4bdfdd51514a852027c02b4))

- **inventory**: Name the extract scope that shows a page's managed openers
  ([#1460](https://github.com/Gharib89/crm/pull/1460),
  [`796fec7`](https://github.com/Gharib89/crm/commit/796fec771f1f6d0bb4bdfdd51514a852027c02b4))

### Features

- **inventory**: Convert rewrites context calls in HTML pages and through parent.Xrm
  ([#1460](https://github.com/Gharib89/crm/pull/1460),
  [`796fec7`](https://github.com/Gharib89/crm/commit/796fec771f1f6d0bb4bdfdd51514a852027c02b4))


## v1.132.0 (2026-12-23)

### Bug Fixes

- **inventory**: Results init refuses a malformed edge reason and never overwrites a new file
  ([#1458](https://github.com/Gharib89/crm/pull/1458),
  [`eb6f70e`](https://github.com/Gharib89/crm/commit/eb6f70e32993d79677cef470dda99c840db0ab15))

- **inventory**: Results marks unresolved references, locks records and refuses empty values
  ([#1458](https://github.com/Gharib89/crm/pull/1458),
  [`eb6f70e`](https://github.com/Gharib89/crm/commit/eb6f70e32993d79677cef470dda99c840db0ab15))

- **inventory**: Results record refuses a linked results file
  ([#1458](https://github.com/Gharib89/crm/pull/1458),
  [`eb6f70e`](https://github.com/Gharib89/crm/commit/eb6f70e32993d79677cef470dda99c840db0ab15))

### Documentation

- **inventory**: Migration skill records a check that could not run as blocked
  ([#1458](https://github.com/Gharib89/crm/pull/1458),
  [`eb6f70e`](https://github.com/Gharib89/crm/commit/eb6f70e32993d79677cef470dda99c840db0ab15))

- **inventory**: Results init and record in the how-to and both skills
  ([#1458](https://github.com/Gharib89/crm/pull/1458),
  [`eb6f70e`](https://github.com/Gharib89/crm/commit/eb6f70e32993d79677cef470dda99c840db0ab15))

### Features

- **inventory**: Results init and record write the verification results file
  ([#1458](https://github.com/Gharib89/crm/pull/1458),
  [`eb6f70e`](https://github.com/Gharib89/crm/commit/eb6f70e32993d79677cef470dda99c840db0ab15))


## v1.131.2 (2026-12-23)

### Bug Fixes

- **inventory**: Convert warns once when the target inventory cannot support the OData v2 rewrite
  ([#1457](https://github.com/Gharib89/crm/pull/1457),
  [`02618a2`](https://github.com/Gharib89/crm/commit/02618a2ef85522d916a5ca941f68a2583ed6c927))

- **inventory**: List the tables of calls that build their URL in a variable, and sharpen the target
  inventory docs ([#1457](https://github.com/Gharib89/crm/pull/1457),
  [`02618a2`](https://github.com/Gharib89/crm/commit/02618a2ef85522d916a5ca941f68a2583ed6c927))

- **inventory**: Read only the chains an OData v2 URL flows into, and a long one without recursion
  ([#1457](https://github.com/Gharib89/crm/pull/1457),
  [`02618a2`](https://github.com/Gharib89/crm/commit/02618a2ef85522d916a5ca941f68a2583ed6c927))

### Documentation

- **inventory**: Say how to extract a conversion target and read its warnings
  ([#1457](https://github.com/Gharib89/crm/pull/1457),
  [`02618a2`](https://github.com/Gharib89/crm/commit/02618a2ef85522d916a5ca941f68a2583ed6c927))

### Testing

- **inventory**: Cover a long string chain that holds the OData v2 URL
  ([#1457](https://github.com/Gharib89/crm/pull/1457),
  [`02618a2`](https://github.com/Gharib89/crm/commit/02618a2ef85522d916a5ca941f68a2583ed6c927))

- **inventory**: Shorten the long-chain URL case
  ([#1457](https://github.com/Gharib89/crm/pull/1457),
  [`02618a2`](https://github.com/Gharib89/crm/commit/02618a2ef85522d916a5ca941f68a2583ed6c927))


## v1.131.1 (2026-12-23)

### Bug Fixes

- **inventory**: Convert reports the legacy sites it left, per file and rule
  ([#1456](https://github.com/Gharib89/crm/pull/1456),
  [`c0b51a9`](https://github.com/Gharib89/crm/commit/c0b51a9d7e86dadbbdf31c35c2336e86785e1199))

- **inventory**: Count residual sites with assess's own search and say what is not counted
  ([#1456](https://github.com/Gharib89/crm/pull/1456),
  [`c0b51a9`](https://github.com/Gharib89/crm/commit/c0b51a9d7e86dadbbdf31c35c2336e86785e1199))

### Documentation

- **inventory**: Define residual sites and how to read them
  ([#1456](https://github.com/Gharib89/crm/pull/1456),
  [`c0b51a9`](https://github.com/Gharib89/crm/commit/c0b51a9d7e86dadbbdf31c35c2336e86785e1199))

- **inventory**: Name every case residual sites leave out or cannot count
  ([#1456](https://github.com/Gharib89/crm/pull/1456),
  [`c0b51a9`](https://github.com/Gharib89/crm/commit/c0b51a9d7e86dadbbdf31c35c2336e86785e1199))


## v1.131.0 (2026-12-23)

### Bug Fixes

- **inventory**: Compare-behavior finds destructured and aliased functions and keeps error-like text
  ([#1455](https://github.com/Gharib89/crm/pull/1455),
  [`779352e`](https://github.com/Gharib89/crm/commit/779352e7c906cd3a71a5310c2b3ac1082316652e))

- **inventory**: Compare-behavior finds functions added to Date, Math and the form
  ([#1455](https://github.com/Gharib89/crm/pull/1455),
  [`779352e`](https://github.com/Gharib89/crm/commit/779352e7c906cd3a71a5310c2b3ac1082316652e))

- **inventory**: Compare-behavior keeps the start of a harness error, where Node names the cause
  ([#1455](https://github.com/Gharib89/crm/pull/1455),
  [`779352e`](https://github.com/Gharib89/crm/commit/779352e7c906cd3a71a5310c2b3ac1082316652e))

- **inventory**: Compare-behavior leaves script variables out and finds functions added to built-ins
  ([#1455](https://github.com/Gharib89/crm/pull/1455),
  [`779352e`](https://github.com/Gharib89/crm/commit/779352e7c906cd3a71a5310c2b3ac1082316652e))

- **inventory**: Compare-behavior records state, prototypes and rejections instead of reading equal
  ([#1455](https://github.com/Gharib89/crm/pull/1455),
  [`779352e`](https://github.com/Gharib89/crm/commit/779352e7c906cd3a71a5310c2b3ac1082316652e))

- **inventory**: Compare-behavior records timers, shared variables, window moves and removed
  listeners ([#1455](https://github.com/Gharib89/crm/pull/1455),
  [`779352e`](https://github.com/Gharib89/crm/commit/779352e7c906cd3a71a5310c2b3ac1082316652e))

- **inventory**: Compare-behavior runs inside an ES module project and shows why a harness did not
  start ([#1455](https://github.com/Gharib89/crm/pull/1455),
  [`779352e`](https://github.com/Gharib89/crm/commit/779352e7c906cd3a71a5310c2b3ac1082316652e))

### Documentation

- **inventory**: Compare-behavior how-to, ADR 0039, glossary and shipped skills
  ([#1455](https://github.com/Gharib89/crm/pull/1455),
  [`779352e`](https://github.com/Gharib89/crm/commit/779352e7c906cd3a71a5310c2b3ac1082316652e))

### Features

- **inventory**: Compare-behavior runs the original and the edited script side by side
  ([#1455](https://github.com/Gharib89/crm/pull/1455),
  [`779352e`](https://github.com/Gharib89/crm/commit/779352e7c906cd3a71a5310c2b3ac1082316652e))


## v1.130.0 (2026-12-23)

### Bug Fixes

- **webresource**: Refuse a ledger name that is not valid Unicode text
  ([#1453](https://github.com/Gharib89/crm/pull/1453),
  [`aeb64d3`](https://github.com/Gharib89/crm/commit/aeb64d349091274b86aedd7542ebadbdf0221e2c))

- **webresource**: Refuse a malformed convert ledger and correct the push recovery advice
  ([#1453](https://github.com/Gharib89/crm/pull/1453),
  [`aeb64d3`](https://github.com/Gharib89/crm/commit/aeb64d349091274b86aedd7542ebadbdf0221e2c))

- **webresource**: Refuse a NUL in a ledger path on Windows too
  ([#1453](https://github.com/Gharib89/crm/pull/1453),
  [`aeb64d3`](https://github.com/Gharib89/crm/commit/aeb64d349091274b86aedd7542ebadbdf0221e2c))

### Documentation

- **skills**: Settle the adapter before hand-finished scripts in the migration deploy step
  ([#1453](https://github.com/Gharib89/crm/pull/1453),
  [`aeb64d3`](https://github.com/Gharib89/crm/commit/aeb64d349091274b86aedd7542ebadbdf0221e2c))

- **webresource**: Document push from the convert ledger
  ([#1453](https://github.com/Gharib89/crm/pull/1453),
  [`aeb64d3`](https://github.com/Gharib89/crm/commit/aeb64d349091274b86aedd7542ebadbdf0221e2c))

### Features

- **webresource**: Push a work package's patched web resources from the convert ledger
  ([#1453](https://github.com/Gharib89/crm/pull/1453),
  [`aeb64d3`](https://github.com/Gharib89/crm/commit/aeb64d349091274b86aedd7542ebadbdf0221e2c))


## v1.129.10 (2026-12-23)

### Bug Fixes

- **rules**: Assess flags web resources that depend on browser XSLT
  ([#1454](https://github.com/Gharib89/crm/pull/1454),
  [`8a17740`](https://github.com/Gharib89/crm/commit/8a1774069f64d7953eafd706479f943bd852e6cc))

- **rules**: Keep lines and time bounds on malformed web resource markup
  ([#1454](https://github.com/Gharib89/crm/pull/1454),
  [`8a17740`](https://github.com/Gharib89/crm/commit/8a1774069f64d7953eafd706479f943bd852e6cc))

- **rules**: Parse an event handler with its entities decoded, then restore its columns
  ([#1454](https://github.com/Gharib89/crm/pull/1454),
  [`8a17740`](https://github.com/Gharib89/crm/commit/8a1774069f64d7953eafd706479f943bd852e6cc))

- **rules**: Read malformed pages, XML and non-UTF-8 text the way a browser does
  ([#1454](https://github.com/Gharib89/crm/pull/1454),
  [`8a17740`](https://github.com/Gharib89/crm/commit/8a1774069f64d7953eafd706479f943bd852e6cc))

- **rules**: Read raw-text HTML elements as text in the XSLT rules
  ([#1454](https://github.com/Gharib89/crm/pull/1454),
  [`8a17740`](https://github.com/Gharib89/crm/commit/8a1774069f64d7953eafd706479f943bd852e6cc))

### Documentation

- **rules**: Say what to do with an unreadable script and where rule sources live
  ([#1454](https://github.com/Gharib89/crm/pull/1454),
  [`8a17740`](https://github.com/Gharib89/crm/commit/8a1774069f64d7953eafd706479f943bd852e6cc))

### Testing

- **rules**: Make the DOCTYPE timing cases reach the page reader
  ([#1454](https://github.com/Gharib89/crm/pull/1454),
  [`8a17740`](https://github.com/Gharib89/crm/commit/8a1774069f64d7953eafd706479f943bd852e6cc))


## v1.129.9 (2026-12-23)

### Bug Fixes

- **inventory**: Convert an object-literal method only when nothing else can replace its object
  ([#1452](https://github.com/Gharib89/crm/pull/1452),
  [`7f92a89`](https://github.com/Gharib89/crm/commit/7f92a89fb0f1f98833792a9bbb5762b2e9a6f7cf))

- **inventory**: Convert patches forms that hold InternalHandlers and reads object-literal handlers
  ([#1452](https://github.com/Gharib89/crm/pull/1452),
  [`7f92a89`](https://github.com/Gharib89/crm/commit/7f92a89fb0f1f98833792a9bbb5762b2e9a6f7cf))

- **inventory**: Keep a literal in manual review when an attached function or an alias can reach it
  ([#1452](https://github.com/Gharib89/crm/pull/1452),
  [`7f92a89`](https://github.com/Gharib89/crm/commit/7f92a89fb0f1f98833792a9bbb5762b2e9a6f7cf))

- **inventory**: Keep a literal whose methods reach it through a computed or passed this in manual
  review ([#1452](https://github.com/Gharib89/crm/pull/1452),
  [`7f92a89`](https://github.com/Gharib89/crm/commit/7f92a89fb0f1f98833792a9bbb5762b2e9a6f7cf))

- **inventory**: Keep a literal whose owner is a local or a parameter in manual review
  ([#1452](https://github.com/Gharib89/crm/pull/1452),
  [`7f92a89`](https://github.com/Gharib89/crm/commit/7f92a89fb0f1f98833792a9bbb5762b2e9a6f7cf))

### Chores

- **harness**: Bring the check scripts up to setup-harness 0.20.1
  ([#1450](https://github.com/Gharib89/crm/pull/1450),
  [`382b624`](https://github.com/Gharib89/crm/commit/382b6245c0c2ea7cae100f957c29b2d40e49febf))

- **harness**: Cloud proof at 9ae49a5b ([#1450](https://github.com/Gharib89/crm/pull/1450),
  [`382b624`](https://github.com/Gharib89/crm/commit/382b6245c0c2ea7cae100f957c29b2d40e49febf))

- **skills**: Refresh derived skills ([#1430](https://github.com/Gharib89/crm/pull/1430),
  [`da540b5`](https://github.com/Gharib89/crm/commit/da540b5d6f1ab51d888e61c1dba623a1fa7e5958))


## v1.129.8 (2026-12-23)

### Bug Fixes

- **inventory**: Count a static member read through ?. and document #if handling
  ([#1428](https://github.com/Gharib89/crm/pull/1428),
  [`de514ed`](https://github.com/Gharib89/crm/commit/de514ed0b335346f9cbee0c45bfc25f579973926))

- **inventory**: Never read an unsplit conditional as clean
  ([#1428](https://github.com/Gharib89/crm/pull/1428),
  [`de514ed`](https://github.com/Gharib89/crm/commit/de514ed0b335346f9cbee0c45bfc25f579973926))

- **inventory**: Read a nested positional pattern as a pattern
  ([#1428](https://github.com/Gharib89/crm/pull/1428),
  [`de514ed`](https://github.com/Gharib89/crm/commit/de514ed0b335346f9cbee0c45bfc25f579973926))

- **inventory**: Read a positional pattern inside a tuple as a pattern
  ([#1428](https://github.com/Gharib89/crm/pull/1428),
  [`de514ed`](https://github.com/Gharib89/crm/commit/de514ed0b335346f9cbee0c45bfc25f579973926))

- **inventory**: Read the arguments of a method named var
  ([#1428](https://github.com/Gharib89/crm/pull/1428),
  [`de514ed`](https://github.com/Gharib89/crm/commit/de514ed0b335346f9cbee0c45bfc25f579973926))

- **inventory**: Read tree-sitter-c-sharp 0.25's C# syntax and allow 0.25
  ([#1428](https://github.com/Gharib89/crm/pull/1428),
  [`de514ed`](https://github.com/Gharib89/crm/commit/de514ed0b335346f9cbee0c45bfc25f579973926))

- **inventory**: Read tree-sitter-c-sharp 0.25's C# syntax, #else branches included, and allow 0.25
  ([#1428](https://github.com/Gharib89/crm/pull/1428),
  [`de514ed`](https://github.com/Gharib89/crm/commit/de514ed0b335346f9cbee0c45bfc25f579973926))


## v1.129.7 (2026-12-23)

### Bug Fixes

- **evals**: Match runs by actual model and effort, score turn-cap hits
  ([#1429](https://github.com/Gharib89/crm/pull/1429),
  [`70be60a`](https://github.com/Gharib89/crm/commit/70be60a72c49c48cc2346228fd0453fa800c00f1))

- **evals**: Match skill-eval runs by actual model and effort, score turn-cap hits
  ([#1429](https://github.com/Gharib89/crm/pull/1429),
  [`70be60a`](https://github.com/Gharib89/crm/commit/70be60a72c49c48cc2346228fd0453fa800c00f1))

- **evals**: Read the preflight verdict from the final reply only
  ([#1429](https://github.com/Gharib89/crm/pull/1429),
  [`70be60a`](https://github.com/Gharib89/crm/commit/70be60a72c49c48cc2346228fd0453fa800c00f1))

- **evals**: Tell a resume with an unreadable model to resume again
  ([#1429](https://github.com/Gharib89/crm/pull/1429),
  [`70be60a`](https://github.com/Gharib89/crm/commit/70be60a72c49c48cc2346228fd0453fa800c00f1))

### Chores

- **harness**: Move the harness profile to schema 4 and refresh its scripts
  ([#1424](https://github.com/Gharib89/crm/pull/1424),
  [`91abbce`](https://github.com/Gharib89/crm/commit/91abbce8bd84eac1a658dcb515dcd437bb7fabb0))

- **skills**: Refresh derived skills ([#1421](https://github.com/Gharib89/crm/pull/1421),
  [`e6ad38f`](https://github.com/Gharib89/crm/commit/e6ad38f0ab0126fecbe3b55605d69a3608a16bdb))

### Documentation

- Give agents one rule for docs edits and drop stale facts
  ([#1427](https://github.com/Gharib89/crm/pull/1427),
  [`758b89b`](https://github.com/Gharib89/crm/commit/758b89b569d795ceecf8cf88bfbc08df7828528a))

### Testing

- **evals**: Pin the start-a-new-run advice of a refused resume
  ([#1429](https://github.com/Gharib89/crm/pull/1429),
  [`70be60a`](https://github.com/Gharib89/crm/commit/70be60a72c49c48cc2346228fd0453fa800c00f1))


## v1.129.6 (2026-12-22)

### Bug Fixes

- Cap tree-sitter-c-sharp below 0.25, which misreads C# deconstruction
  ([#1423](https://github.com/Gharib89/crm/pull/1423),
  [`0c00625`](https://github.com/Gharib89/crm/commit/0c006257c5f22309fb116e8bdfc20fa45d912c64))

### Chores

- **skills**: Refresh derived skills ([#1420](https://github.com/Gharib89/crm/pull/1420),
  [`db11a86`](https://github.com/Gharib89/crm/commit/db11a863c5a93ef4bc347eafa8ae5212a409e352))


## v1.129.5 (2026-11-27)

### Bug Fixes

- Drop a redundant empty --fetchxml check and amend stale docs
  ([#1419](https://github.com/Gharib89/crm/pull/1419),
  [`3970f81`](https://github.com/Gharib89/crm/commit/3970f818c5f2b7a52daeb49843b884f036a6422e))

- Reject an explicit empty value on defaulted optional flags too
  ([#1419](https://github.com/Gharib89/crm/pull/1419),
  [`3970f81`](https://github.com/Gharib89/crm/commit/3970f818c5f2b7a52daeb49843b884f036a6422e))

- Reject an explicit empty value on optional text and path flags
  ([#1419](https://github.com/Gharib89/crm/pull/1419),
  [`3970f81`](https://github.com/Gharib89/crm/commit/3970f818c5f2b7a52daeb49843b884f036a6422e))

### Documentation

- Drop a stale empty --order-by claim from view create
  ([#1419](https://github.com/Gharib89/crm/pull/1419),
  [`3970f81`](https://github.com/Gharib89/crm/commit/3970f818c5f2b7a52daeb49843b884f036a6422e))

- Extend the flag-guard rule to a lone empty optional flag
  ([#1419](https://github.com/Gharib89/crm/pull/1419),
  [`3970f81`](https://github.com/Gharib89/crm/commit/3970f818c5f2b7a52daeb49843b884f036a6422e))

- Note that clearing flags still take an empty value in the skill
  ([#1419](https://github.com/Gharib89/crm/pull/1419),
  [`3970f81`](https://github.com/Gharib89/crm/commit/3970f818c5f2b7a52daeb49843b884f036a6422e))

- Record the empty-value change as an ADR 0037 amendment
  ([#1419](https://github.com/Gharib89/crm/pull/1419),
  [`3970f81`](https://github.com/Gharib89/crm/commit/3970f818c5f2b7a52daeb49843b884f036a6422e))


## v1.129.4 (2026-11-27)

### Bug Fixes

- Address self-review round 1 for the flag-pair guards
  ([#1418](https://github.com/Gharib89/crm/pull/1418),
  [`26a587f`](https://github.com/Gharib89/crm/commit/26a587fb08eac3dec09fb9c21e3a3477514749b6))

- Address self-review round 2 for the flag-pair guards
  ([#1418](https://github.com/Gharib89/crm/pull/1418),
  [`26a587f`](https://github.com/Gharib89/crm/commit/26a587fb08eac3dec09fb9c21e3a3477514749b6))

- Count an empty value as given in every flag-pair guard
  ([#1418](https://github.com/Gharib89/crm/pull/1418),
  [`26a587f`](https://github.com/Gharib89/crm/commit/26a587fb08eac3dec09fb9c21e3a3477514749b6))

- Count an empty value as given in the remaining flag-pair guards
  ([#1418](https://github.com/Gharib89/crm/pull/1418),
  [`26a587f`](https://github.com/Gharib89/crm/commit/26a587fb08eac3dec09fb9c21e3a3477514749b6))

- Keep pyright's str type on the entity and ribbon pair guards
  ([#1418](https://github.com/Gharib89/crm/pull/1418),
  [`26a587f`](https://github.com/Gharib89/crm/commit/26a587fb08eac3dec09fb9c21e3a3477514749b6))

- Reject a lone empty --fetchxml in dup bulk-detect
  ([#1418](https://github.com/Gharib89/crm/pull/1418),
  [`26a587f`](https://github.com/Gharib89/crm/commit/26a587fb08eac3dec09fb9c21e3a3477514749b6))

### Documentation

- Extend the flag-pair guard convention to the split and stripped shapes
  ([#1418](https://github.com/Gharib89/crm/pull/1418),
  [`26a587f`](https://github.com/Gharib89/crm/commit/26a587fb08eac3dec09fb9c21e3a3477514749b6))

- Note that an empty --fetchxml in dup bulk-detect is a usage error
  ([#1418](https://github.com/Gharib89/crm/pull/1418),
  [`26a587f`](https://github.com/Gharib89/crm/commit/26a587fb08eac3dec09fb9c21e3a3477514749b6))


## v1.129.3 (2026-11-27)

### Bug Fixes

- Address self-review round 1 for the exactly-one guard
  ([#1416](https://github.com/Gharib89/crm/pull/1416),
  [`356a45d`](https://github.com/Gharib89/crm/commit/356a45d03afa935ef2ef293f88961d3f902e028b))

- Reject an empty value in exactly-one flag guards
  ([#1416](https://github.com/Gharib89/crm/pull/1416),
  [`356a45d`](https://github.com/Gharib89/crm/commit/356a45d03afa935ef2ef293f88961d3f902e028b))

### Documentation

- Name require_exactly_one as the exactly-one guard convention
  ([#1416](https://github.com/Gharib89/crm/pull/1416),
  [`356a45d`](https://github.com/Gharib89/crm/commit/356a45d03afa935ef2ef293f88961d3f902e028b))

### Refactoring

- Remove coverage-only tests and the dead batch body check
  ([#1413](https://github.com/Gharib89/crm/pull/1413),
  [`30b6f09`](https://github.com/Gharib89/crm/commit/30b6f095c8b9b1dc4dd35ec6e87c2ef369dabb68))


## v1.129.2 (2026-11-25)

### Bug Fixes

- Add would_* keys to entity dry-run previews and reject an empty assign-role principal
  ([#1411](https://github.com/Gharib89/crm/pull/1411),
  [`1d1d0bb`](https://github.com/Gharib89/crm/commit/1d1d0bbd573adb3ce0116add69fd87537d26c13d))

- Keep exactly-one exclusivity when a role principal flag is empty
  ([#1411](https://github.com/Gharib89/crm/pull/1411),
  [`1d1d0bb`](https://github.com/Gharib89/crm/commit/1d1d0bbd573adb3ce0116add69fd87537d26c13d))

### Chores

- **tests**: Drop dead CRM_DOTENV setup ([#1409](https://github.com/Gharib89/crm/pull/1409),
  [`4fe260c`](https://github.com/Gharib89/crm/commit/4fe260cfea69045ca00c40e693cd65207b839b3a))

- **tests**: Drop dead CRM_DOTENV setup from unit tests
  ([#1409](https://github.com/Gharib89/crm/pull/1409),
  [`4fe260c`](https://github.com/Gharib89/crm/commit/4fe260cfea69045ca00c40e693cd65207b839b3a))

### Documentation

- **skill**: Drop moved topics from intros, add sibling back-pointers
  ([#1408](https://github.com/Gharib89/crm/pull/1408),
  [`14be18a`](https://github.com/Gharib89/crm/commit/14be18a2cec028ffc9785770d9945f5c3ae886f1))

- **skill**: Keep the apply spec example on the plain apply page
  ([#1408](https://github.com/Gharib89/crm/pull/1408),
  [`14be18a`](https://github.com/Gharib89/crm/commit/14be18a2cec028ffc9785770d9945f5c3ae886f1))

- **skill**: Point views.md at apply-spec view declarations
  ([#1408](https://github.com/Gharib89/crm/pull/1408),
  [`14be18a`](https://github.com/Gharib89/crm/commit/14be18a2cec028ffc9785770d9945f5c3ae886f1))

- **skill**: Split the five over-budget crm skill reference files
  ([#1408](https://github.com/Gharib89/crm/pull/1408),
  [`14be18a`](https://github.com/Gharib89/crm/commit/14be18a2cec028ffc9785770d9945f5c3ae886f1))

### Refactoring

- **tests**: Delete comments (ADR 0036) ([#1407](https://github.com/Gharib89/crm/pull/1407),
  [`37c54ab`](https://github.com/Gharib89/crm/commit/37c54ab69d96cc4634c981f42b2ec1f897d70eab))

- **tests**: Tighten folded docstrings from self-review (ADR 0036)
  ([#1407](https://github.com/Gharib89/crm/pull/1407),
  [`37c54ab`](https://github.com/Gharib89/crm/commit/37c54ab69d96cc4634c981f42b2ec1f897d70eab))

### Testing

- **docs**: Audit the inventory convert docs examples
  ([#1410](https://github.com/Gharib89/crm/pull/1410),
  [`f895e9e`](https://github.com/Gharib89/crm/commit/f895e9ee7ac1aa49e1d7aeec26078bb32d02b97a))


## v1.129.1 (2026-11-25)

### Bug Fixes

- **repl**: Skip hidden options in flag completion
  ([#1405](https://github.com/Gharib89/crm/pull/1405),
  [`d60340d`](https://github.com/Gharib89/crm/commit/d60340d56aa900004e34519304472044b5b29941))

### Documentation

- **adr**: REPL completion now hides hidden aliases
  ([#1405](https://github.com/Gharib89/crm/pull/1405),
  [`d60340d`](https://github.com/Gharib89/crm/commit/d60340d56aa900004e34519304472044b5b29941))

### Testing

- **repl**: Hidden options are not offered by flag completion
  ([#1405](https://github.com/Gharib89/crm/pull/1405),
  [`d60340d`](https://github.com/Gharib89/crm/commit/d60340d56aa900004e34519304472044b5b29941))


## v1.129.0 (2026-11-25)

### Bug Fixes

- **entity**: Mark the disassociate dry-run preview with would_disassociate
  ([#1403](https://github.com/Gharib89/crm/pull/1403),
  [`0e7e069`](https://github.com/Gharib89/crm/commit/0e7e069c5fb5862ba4c3394be3811a062e84e96b))

- **security**: Mark the unassign-role dry-run preview with would_unassign
  ([#1403](https://github.com/Gharib89/crm/pull/1403),
  [`0e7e069`](https://github.com/Gharib89/crm/commit/0e7e069c5fb5862ba4c3394be3811a062e84e96b))

- **security**: Reject an empty unassign-role principal; list the unassign verbs in the README
  ([#1403](https://github.com/Gharib89/crm/pull/1403),
  [`0e7e069`](https://github.com/Gharib89/crm/commit/0e7e069c5fb5862ba4c3394be3811a062e84e96b))

### Documentation

- **security**: Say the not-held unassign case is unmeasured on-premises
  ([#1403](https://github.com/Gharib89/crm/pull/1403),
  [`0e7e069`](https://github.com/Gharib89/crm/commit/0e7e069c5fb5862ba4c3394be3811a062e84e96b))

### Features

- **security**: Add security unassign-role and fieldsec unassign
  ([#1403](https://github.com/Gharib89/crm/pull/1403),
  [`0e7e069`](https://github.com/Gharib89/crm/commit/0e7e069c5fb5862ba4c3394be3811a062e84e96b))

### Testing

- **e2e**: Pass a solution to the fieldsec unassign live test; document a not-held unassign
  ([#1403](https://github.com/Gharib89/crm/pull/1403),
  [`0e7e069`](https://github.com/Gharib89/crm/commit/0e7e069c5fb5862ba4c3394be3811a062e84e96b))


## v1.128.10 (2026-11-25)

### Bug Fixes

- **tests**: Add multiselect, image and file to the live add-attribute kinds
  ([#1402](https://github.com/Gharib89/crm/pull/1402),
  [`f89c8dd`](https://github.com/Gharib89/crm/commit/f89c8dda08ef45220f075d6b9188511f2c8d460c))

### Documentation

- **tests**: TEST.md reflects the per-kind attribute test's on-prem-only tolerance
  ([#1402](https://github.com/Gharib89/crm/pull/1402),
  [`f89c8dd`](https://github.com/Gharib89/crm/commit/f89c8dda08ef45220f075d6b9188511f2c8d460c))

### Testing

- **e2e**: Cover multiselect, image and file in the live add-attribute test
  ([#1402](https://github.com/Gharib89/crm/pull/1402),
  [`f89c8dd`](https://github.com/Gharib89/crm/commit/f89c8dda08ef45220f075d6b9188511f2c8d460c))

- **e2e**: Fail app lifecycle when the account view lookup finds nothing
  ([#1401](https://github.com/Gharib89/crm/pull/1401),
  [`d67608f`](https://github.com/Gharib89/crm/commit/d67608f808c790cd446bfc912db5752b178ac1ef))


## v1.128.9 (2026-11-25)

### Bug Fixes

- **evals**: Pin encoding and a timeout on the reviewer subprocess
  ([#1400](https://github.com/Gharib89/crm/pull/1400),
  [`8ba3b6b`](https://github.com/Gharib89/crm/commit/8ba3b6bae878ca5debcba60a52969aff9ec8a637))

### Chores

- **skills**: Merge-gate states Codex primary and Claude Code its fallback
  ([#1395](https://github.com/Gharib89/crm/pull/1395),
  [`0831620`](https://github.com/Gharib89/crm/commit/0831620ecb46900661e42cefdbf7ea9866bc58e1))

- **skills**: Refresh derived skills, make Codex the primary reviewer
  ([#1395](https://github.com/Gharib89/crm/pull/1395),
  [`0831620`](https://github.com/Gharib89/crm/commit/0831620ecb46900661e42cefdbf7ea9866bc58e1))

- **skills**: Rename ship to ship-run in the skill lists the sweep missed
  ([#1395](https://github.com/Gharib89/crm/pull/1395),
  [`0831620`](https://github.com/Gharib89/crm/commit/0831620ecb46900661e42cefdbf7ea9866bc58e1))

- **skills**: The Claude Code brief and merge-gate describe the fallback round
  ([#1395](https://github.com/Gharib89/crm/pull/1395),
  [`0831620`](https://github.com/Gharib89/crm/commit/0831620ecb46900661e42cefdbf7ea9866bc58e1))

### Refactoring

- **ribbon**: Drop dead None guard in hide-button by binding command_id per method branch
  ([#1396](https://github.com/Gharib89/crm/pull/1396),
  [`111aa82`](https://github.com/Gharib89/crm/commit/111aa82e8a3c9b94a2afb018282d2c82962f817f))

- **ribbon**: Narrow hide-button command_id by method branch, drop dead None guard
  ([#1396](https://github.com/Gharib89/crm/pull/1396),
  [`111aa82`](https://github.com/Gharib89/crm/commit/111aa82e8a3c9b94a2afb018282d2c82962f817f))

- **tests**: Delete comments (ADR 0036) ([#1398](https://github.com/Gharib89/crm/pull/1398),
  [`f4f3754`](https://github.com/Gharib89/crm/commit/f4f37545a77f1eedfc0564e3e36418d33075f115))

- **tests**: Delete comments in test_inventory_security_kinds..test_ribbon (ADR 0036)
  ([#1398](https://github.com/Gharib89/crm/pull/1398),
  [`f4f3754`](https://github.com/Gharib89/crm/commit/f4f37545a77f1eedfc0564e3e36418d33075f115))

- **tests**: Delete comments in test_ribbon_cmd..test_xml_edit (ADR 0036)
  ([#1399](https://github.com/Gharib89/crm/pull/1399),
  [`2e6bfc3`](https://github.com/Gharib89/crm/commit/2e6bfc319acb2a35357b545f40b497a7bd3193f0))

- **tests**: Fix stale and mis-cased docstrings from the comment fold
  ([#1398](https://github.com/Gharib89/crm/pull/1398),
  [`f4f3754`](https://github.com/Gharib89/crm/commit/f4f37545a77f1eedfc0564e3e36418d33075f115))

- **tests**: Keep why the exports autouse fixture is imported in v6 kinds
  ([#1398](https://github.com/Gharib89/crm/pull/1398),
  [`f4f3754`](https://github.com/Gharib89/crm/commit/f4f37545a77f1eedfc0564e3e36418d33075f115))

- **tests**: Name the right relationship in a stock-scope docstring
  ([#1398](https://github.com/Gharib89/crm/pull/1398),
  [`f4f3754`](https://github.com/Gharib89/crm/commit/f4f37545a77f1eedfc0564e3e36418d33075f115))

- **tests**: Re-home three dropped whys from the comment sweep
  ([#1399](https://github.com/Gharib89/crm/pull/1399),
  [`2e6bfc3`](https://github.com/Gharib89/crm/commit/2e6bfc319acb2a35357b545f40b497a7bd3193f0))

- **tests**: Tighten two folded docstrings ([#1398](https://github.com/Gharib89/crm/pull/1398),
  [`f4f3754`](https://github.com/Gharib89/crm/commit/f4f37545a77f1eedfc0564e3e36418d33075f115))

### Testing

- Annotate the autouse isolation test for strict pyright
  ([#1397](https://github.com/Gharib89/crm/pull/1397),
  [`2aa9bf0`](https://github.com/Gharib89/crm/commit/2aa9bf0e022e4c735a05931274822b076e9b8173))

- Make isolated_home autouse so no unit test reads the real CRM_HOME
  ([#1397](https://github.com/Gharib89/crm/pull/1397),
  [`2aa9bf0`](https://github.com/Gharib89/crm/commit/2aa9bf0e022e4c735a05931274822b076e9b8173))


## v1.128.8 (2026-11-23)

### Bug Fixes

- **solution**: Refresh parity docstrings, test nested Workflows container
  ([#1393](https://github.com/Gharib89/crm/pull/1393),
  [`3907034`](https://github.com/Gharib89/crm/commit/3907034c6c45a50404ad887ecff8cff09447d9f2))

- **solution**: Validate checks root-component parity for security roles and processes
  ([#1393](https://github.com/Gharib89/crm/pull/1393),
  [`3907034`](https://github.com/Gharib89/crm/commit/3907034c6c45a50404ad887ecff8cff09447d9f2))


## v1.128.7 (2026-11-23)

### Bug Fixes

- **metadata**: Add-attribute rejects an explicit default label on a non-boolean kind
  ([#1394](https://github.com/Gharib89/crm/pull/1394),
  [`c0bc43e`](https://github.com/Gharib89/crm/commit/c0bc43ed57ca0ce2885bff468bd9fcca8b4437b2))


## v1.128.6 (2026-11-23)

### Bug Fixes

- **form**: Form labels reads for real under --dry-run
  ([#1392](https://github.com/Gharib89/crm/pull/1392),
  [`967a164`](https://github.com/Gharib89/crm/commit/967a1641a2ccc979a5b2d3223b10ca3159fa6430))

### Refactoring

- **apply**: Read prune component types from SOLUTION_COMPONENT_TYPES
  ([#1391](https://github.com/Gharib89/crm/pull/1391),
  [`9776d8a`](https://github.com/Gharib89/crm/commit/9776d8a294ae2c896162db5a65182ebe8d1dcebe))

- **core**: Give each duplicated constant in crm/core one definition
  ([#1391](https://github.com/Gharib89/crm/pull/1391),
  [`9776d8a`](https://github.com/Gharib89/crm/commit/9776d8a294ae2c896162db5a65182ebe8d1dcebe))

- **core**: Give each duplicated constant one definition
  ([#1391](https://github.com/Gharib89/crm/pull/1391),
  [`9776d8a`](https://github.com/Gharib89/crm/commit/9776d8a294ae2c896162db5a65182ebe8d1dcebe))

### Testing

- **e2e**: Form labels under --dry-run returns the live tree
  ([#1392](https://github.com/Gharib89/crm/pull/1392),
  [`967a164`](https://github.com/Gharib89/crm/commit/967a1641a2ccc979a5b2d3223b10ca3159fa6430))


## v1.128.5 (2026-11-23)

### Bug Fixes

- **apply**: Report max_length shrink, form label overrides, removed dashboards and dual web
  resource sources ([#1390](https://github.com/Gharib89/crm/pull/1390),
  [`ca24d13`](https://github.com/Gharib89/crm/commit/ca24d131e6874e38ba2e405df928d308f2a13ea6))

- **apply**: Report max_length shrinks, form label overrides, removed dashboards and dual web
  resource sources ([#1390](https://github.com/Gharib89/crm/pull/1390),
  [`ca24d13`](https://github.com/Gharib89/crm/commit/ca24d131e6874e38ba2e405df928d308f2a13ea6))

### Documentation

- A max_length shrink is replace_blocked; export-spec projects form field labels
  ([#1390](https://github.com/Gharib89/crm/pull/1390),
  [`ca24d13`](https://github.com/Gharib89/crm/commit/ca24d131e6874e38ba2e405df928d308f2a13ea6))

- **skill**: State both attribute replace_blocked causes in one sentence
  ([#1390](https://github.com/Gharib89/crm/pull/1390),
  [`ca24d13`](https://github.com/Gharib89/crm/commit/ca24d131e6874e38ba2e405df928d308f2a13ea6))

### Refactoring

- **apply**: Reuse DASHBOARD_TYPE, pin the shrink reason, document the field label
  ([#1390](https://github.com/Gharib89/crm/pull/1390),
  [`ca24d13`](https://github.com/Gharib89/crm/commit/ca24d131e6874e38ba2e405df928d308f2a13ea6))

- **tests**: Delete legacy comments in unit tests conftest.py to test_core.py (ADR 0036)
  ([#1389](https://github.com/Gharib89/crm/pull/1389),
  [`72d1a30`](https://github.com/Gharib89/crm/commit/72d1a308a691758d5364411495804661043f0141))

- **tests**: Drop a stale and three tautological test_apply docstrings, fix rewrap breaks
  ([#1389](https://github.com/Gharib89/crm/pull/1389),
  [`72d1a30`](https://github.com/Gharib89/crm/commit/72d1a308a691758d5364411495804661043f0141))

### Testing

- **e2e**: Assert apply refuses a live max_length shrink
  ([#1390](https://github.com/Gharib89/crm/pull/1390),
  [`ca24d13`](https://github.com/Gharib89/crm/commit/ca24d131e6874e38ba2e405df928d308f2a13ea6))


## v1.128.4 (2026-11-23)

### Bug Fixes

- **form**: Make the no-language label pick explicit and reflow the quirk doc
  ([#1381](https://github.com/Gharib89/crm/pull/1381),
  [`0cc78e7`](https://github.com/Gharib89/crm/commit/0cc78e78affc2332881bcc0931f1083b5fe7f67f))

- **form**: Sync the label-language quirk doc and cover the projector read
  ([#1381](https://github.com/Gharib89/crm/pull/1381),
  [`0cc78e7`](https://github.com/Gharib89/crm/commit/0cc78e78affc2332881bcc0931f1083b5fe7f67f))

- **form**: Write form and dashboard labels in the caller's UI language
  ([#1381](https://github.com/Gharib89/crm/pull/1381),
  [`0cc78e7`](https://github.com/Gharib89/crm/commit/0cc78e78affc2332881bcc0931f1083b5fe7f67f))

### Documentation

- **form**: Say form and dashboard labels are written in the caller's UI language
  ([#1381](https://github.com/Gharib89/crm/pull/1381),
  [`0cc78e7`](https://github.com/Gharib89/crm/commit/0cc78e78affc2332881bcc0931f1083b5fe7f67f))

### Refactoring

- **evals**: Delete legacy comments in evals, scripts, .claude hooks and setup.py (ADR 0036)
  ([#1385](https://github.com/Gharib89/crm/pull/1385),
  [`5c4ee18`](https://github.com/Gharib89/crm/commit/5c4ee18ae1e8b6fcbced33440724ab8786a6a1d6))

- **evals**: Tighten moved docstrings and ADR 0038 after self-review
  ([#1385](https://github.com/Gharib89/crm/pull/1385),
  [`5c4ee18`](https://github.com/Gharib89/crm/commit/5c4ee18ae1e8b6fcbced33440724ab8786a6a1d6))

- **scripts**: Attach e2e_all's sys.path why to REPO; fix ADR 0038's pin search
  ([#1385](https://github.com/Gharib89/crm/pull/1385),
  [`5c4ee18`](https://github.com/Gharib89/crm/commit/5c4ee18ae1e8b6fcbced33440724ab8786a6a1d6))

- **scripts**: Keep e2e_all's --help text unchanged
  ([#1385](https://github.com/Gharib89/crm/pull/1385),
  [`5c4ee18`](https://github.com/Gharib89/crm/commit/5c4ee18ae1e8b6fcbced33440724ab8786a6a1d6))


## v1.128.3 (2026-11-23)

### Bug Fixes

- **inventory**: Hide listed types behind tuple and LINQ bindings, make ribbon_actions public
  ([#1380](https://github.com/Gharib89/crm/pull/1380),
  [`b65eb5d`](https://github.com/Gharib89/crm/commit/b65eb5d563a1b4973807fc5bcfae52a7bcd70cb3))

### Chores

- **ci**: Let the dry-run semgrep rule see a marker beside a ** spread
  ([#1377](https://github.com/Gharib89/crm/pull/1377),
  [`487262c`](https://github.com/Gharib89/crm/commit/487262cd4b21948c40caaeeb633501da296fa6b1))

### Documentation

- **adr**: Scope ADR 0037's completion claim and chart alias reach (review)
  ([#1375](https://github.com/Gharib89/crm/pull/1375),
  [`ad60654`](https://github.com/Gharib89/crm/commit/ad60654e6a6f692f6b8e7782f9b54cb4a5af39d9))

### Refactoring

- **commands**: Dedupe the relationship schema-name why, reword the examples picker why
  (self-review) ([#1375](https://github.com/Gharib89/crm/pull/1375),
  [`ad60654`](https://github.com/Gharib89/crm/commit/ad60654e6a6f692f6b8e7782f9b54cb4a5af39d9))

- **commands**: Delete comments in crm/commands, crm/utils and crm/cli.py (ADR 0036)
  ([#1375](https://github.com/Gharib89/crm/pull/1375),
  [`ad60654`](https://github.com/Gharib89/crm/commit/ad60654e6a6f692f6b8e7782f9b54cb4a5af39d9))

- **commands**: Delete legacy comments in crm/commands, crm/utils and crm/cli.py (ADR 0036)
  ([#1375](https://github.com/Gharib89/crm/pull/1375),
  [`ad60654`](https://github.com/Gharib89/crm/commit/ad60654e6a6f692f6b8e7782f9b54cb4a5af39d9))

- **commands**: Move local whys to their commands, correct ADR 0037 (self-review)
  ([#1375](https://github.com/Gharib89/crm/pull/1375),
  [`ad60654`](https://github.com/Gharib89/crm/commit/ad60654e6a6f692f6b8e7782f9b54cb4a5af39d9))

- **inventory**: Build the pairs lazily in _bound and document the let/join rule
  ([#1380](https://github.com/Gharib89/crm/pull/1380),
  [`b65eb5d`](https://github.com/Gharib89/crm/commit/b65eb5d563a1b4973807fc5bcfae52a7bcd70cb3))

- **tests**: Delete comments in crm/tests/e2e (ADR 0036)
  ([#1383](https://github.com/Gharib89/crm/pull/1383),
  [`cc43476`](https://github.com/Gharib89/crm/commit/cc43476d477f1c84899e358b67cfd4a358460f62))

- **tests**: Delete legacy comments in crm/tests/e2e (ADR 0036)
  ([#1383](https://github.com/Gharib89/crm/pull/1383),
  [`cc43476`](https://github.com/Gharib89/crm/commit/cc43476d477f1c84899e358b67cfd4a358460f62))


## v1.128.2 (2026-11-23)

### Bug Fixes

- **query**: Repeat the whole Prefer header on every page of --all, --max-records and export
  ([#1373](https://github.com/Gharib89/crm/pull/1373),
  [`0c78b99`](https://github.com/Gharib89/crm/commit/0c78b993d9bcd9df56c6293866517ace0c527fe6))

### Chores

- Ratchet the comment baseline for test_query.py
  ([#1373](https://github.com/Gharib89/crm/pull/1373),
  [`0c78b99`](https://github.com/Gharib89/crm/commit/0c78b993d9bcd9df56c6293866517ace0c527fe6))

### Continuous Integration

- Ban new code comments with a ratchet, add /delete-comment, clear crm/core
  ([#1370](https://github.com/Gharib89/crm/pull/1370),
  [`d2f6596`](https://github.com/Gharib89/crm/commit/d2f65965b4902d0aa54b53ccc8aea933d6782cf2))

### Testing

- **query**: Count live GETs in the paging e2e ([#1373](https://github.com/Gharib89/crm/pull/1373),
  [`0c78b99`](https://github.com/Gharib89/crm/commit/0c78b993d9bcd9df56c6293866517ace0c527fe6))


## v1.128.1 (2026-11-23)

### Bug Fixes

- **workflow**: Make the action/BPF clone refusal a permanent decision
  ([#1372](https://github.com/Gharib89/crm/pull/1372),
  [`e208fd3`](https://github.com/Gharib89/crm/commit/e208fd3c00b3aa9d0cc402cc6d92c98222de28f4))


## v1.128.0 (2026-11-19)

### Bug Fixes

- **inventory**: An SLA records its entity's name; environment variables keep only the default
  ([#1351](https://github.com/Gharib89/crm/pull/1351),
  [`277526d`](https://github.com/Gharib89/crm/commit/277526d4a568237b4c2b74d4cfb0d3df23f6e038))

### Documentation

- **adr**: Finish the schema v6 key list and record the on-prem measurement
  ([#1351](https://github.com/Gharib89/crm/pull/1351),
  [`277526d`](https://github.com/Gharib89/crm/commit/277526d4a568237b4c2b74d4cfb0d3df23f6e038))

- **inventory**: Docs-sync for the schema v6 kinds
  ([#1351](https://github.com/Gharib89/crm/pull/1351),
  [`277526d`](https://github.com/Gharib89/crm/commit/277526d4a568237b4c2b74d4cfb0d3df23f6e038))

### Features

- **inventory**: SLAs, model-driven apps, alternate keys, environment variables and connection
  references as inventory kinds ([#1351](https://github.com/Gharib89/crm/pull/1351),
  [`277526d`](https://github.com/Gharib89/crm/commit/277526d4a568237b4c2b74d4cfb0d3df23f6e038))

### Refactoring

- **inventory**: One name for the kinds and reads crm2011 lacks
  ([#1351](https://github.com/Gharib89/crm/pull/1351),
  [`277526d`](https://github.com/Gharib89/crm/commit/277526d4a568237b4c2b74d4cfb0d3df23f6e038))


## v1.127.0 (2026-11-19)

### Bug Fixes

- **inventory**: A column of an empty table reads unused without a read
  ([#1350](https://github.com/Gharib89/crm/pull/1350),
  [`39005af`](https://github.com/Gharib89/crm/commit/39005af76aecbf80238cc1b4693c289c8f3c5a7a))

### Code Style

- **inventory**: Wrap the _attach_fill docstring
  ([#1350](https://github.com/Gharib89/crm/pull/1350),
  [`39005af`](https://github.com/Gharib89/crm/commit/39005af76aecbf80238cc1b4693c289c8f3c5a7a))

### Documentation

- **inventory**: Document extract --with-fill-counts
  ([#1350](https://github.com/Gharib89/crm/pull/1350),
  [`39005af`](https://github.com/Gharib89/crm/commit/39005af76aecbf80238cc1b4693c289c8f3c5a7a))

- **migration-skill**: A data hand-off page for tools, Dataverse traps and load verbs
  ([#1349](https://github.com/Gharib89/crm/pull/1349),
  [`d28c753`](https://github.com/Gharib89/crm/commit/d28c75347a8b82ab2c86d5b30eca89d321fa3a70))

- **migration-skill**: Drop the path to the crm skill's bulk page from the hand-off page
  ([#1349](https://github.com/Gharib89/crm/pull/1349),
  [`d28c753`](https://github.com/Gharib89/crm/commit/d28c75347a8b82ab2c86d5b30eca89d321fa3a70))

- **migration-skill**: Name where the source baseline comes from on a crm2011 source
  ([#1349](https://github.com/Gharib89/crm/pull/1349),
  [`d28c753`](https://github.com/Gharib89/crm/commit/d28c75347a8b82ab2c86d5b30eca89d321fa3a70))

- **migration-skill**: Qualify the createdon route, pin profiles on crm steps, name what load-window
  turns off ([#1349](https://github.com/Gharib89/crm/pull/1349),
  [`d28c753`](https://github.com/Gharib89/crm/commit/d28c75347a8b82ab2c86d5b30eca89d321fa3a70))

- **migration-skill**: Reflow trap 1 ([#1349](https://github.com/Gharib89/crm/pull/1349),
  [`d28c753`](https://github.com/Gharib89/crm/commit/d28c75347a8b82ab2c86d5b30eca89d321fa3a70))

- **migration-skill**: Trap 1 reads as column mismatches in a compare, audit history sits outside it
  ([#1349](https://github.com/Gharib89/crm/pull/1349),
  [`d28c753`](https://github.com/Gharib89/crm/commit/d28c75347a8b82ab2c86d5b30eca89d321fa3a70))

- **skill**: Tighten the column fill bullet (writing-for-agents pass)
  ([#1350](https://github.com/Gharib89/crm/pull/1350),
  [`39005af`](https://github.com/Gharib89/crm/commit/39005af76aecbf80238cc1b4693c289c8f3c5a7a))

### Features

- **inventory**: Column fill counts as attribute usage, opt-in on extract
  ([#1350](https://github.com/Gharib89/crm/pull/1350),
  [`39005af`](https://github.com/Gharib89/crm/commit/39005af76aecbf80238cc1b4693c289c8f3c5a7a))

### Refactoring

- **inventory**: Name the probe gap by kind and description
  ([#1350](https://github.com/Gharib89/crm/pull/1350),
  [`39005af`](https://github.com/Gharib89/crm/commit/39005af76aecbf80238cc1b4693c289c8f3c5a7a))

- **inventory**: Share the checkpointed usage probe and count fetch
  ([#1350](https://github.com/Gharib89/crm/pull/1350),
  [`39005af`](https://github.com/Gharib89/crm/commit/39005af76aecbf80238cc1b4693c289c8f3c5a7a))

- **inventory**: Type the checkpointed probe answers
  ([#1350](https://github.com/Gharib89/crm/pull/1350),
  [`39005af`](https://github.com/Gharib89/crm/commit/39005af76aecbf80238cc1b4693c289c8f3c5a7a))

### Testing

- **inventory**: Assert the fill probe's extraction gap
  ([#1350](https://github.com/Gharib89/crm/pull/1350),
  [`39005af`](https://github.com/Gharib89/crm/commit/39005af76aecbf80238cc1b4693c289c8f3c5a7a))

- **inventory**: Live e2e for extract --with-fill-counts
  ([#1350](https://github.com/Gharib89/crm/pull/1350),
  [`39005af`](https://github.com/Gharib89/crm/commit/39005af76aecbf80238cc1b4693c289c8f3c5a7a))

- **inventory**: Read fill counts from a solution with columns
  ([#1350](https://github.com/Gharib89/crm/pull/1350),
  [`39005af`](https://github.com/Gharib89/crm/commit/39005af76aecbf80238cc1b4693c289c8f3c5a7a))


## v1.126.0 (2026-11-19)

### Bug Fixes

- **data**: Filter load-window steps by object type code, which primaryobjecttypecode takes
  ([#1347](https://github.com/Gharib89/crm/pull/1347),
  [`7313097`](https://github.com/Gharib89/crm/commit/731309766485489591880237e491c1d111530c71))

- **data**: Harden load-window state handling and share the object type code read
  ([#1347](https://github.com/Gharib89/crm/pull/1347),
  [`7313097`](https://github.com/Gharib89/crm/commit/731309766485489591880237e491c1d111530c71))

- **data**: Refuse a load-window state file with a wrong-typed kind or outcome
  ([#1347](https://github.com/Gharib89/crm/pull/1347),
  [`7313097`](https://github.com/Gharib89/crm/commit/731309766485489591880237e491c1d111530c71))

- **data**: Require a GUID id in a load-window state file and share the read-only refusal
  ([#1347](https://github.com/Gharib89/crm/pull/1347),
  [`7313097`](https://github.com/Gharib89/crm/commit/731309766485489591880237e491c1d111530c71))

- **data**: Satisfy the local gate on load-window
  ([#1347](https://github.com/Gharib89/crm/pull/1347),
  [`7313097`](https://github.com/Gharib89/crm/commit/731309766485489591880237e491c1d111530c71))

### Documentation

- **data**: Document crm data load-window, the Load window glossary entry and the skill workflow
  ([#1347](https://github.com/Gharib89/crm/pull/1347),
  [`7313097`](https://github.com/Gharib89/crm/commit/731309766485489591880237e491c1d111530c71))

### Features

- **data**: Crm data load-window begin/end turns off custom logic for a load and restores it
  ([#1347](https://github.com/Gharib89/crm/pull/1347),
  [`7313097`](https://github.com/Gharib89/crm/commit/731309766485489591880237e491c1d111530c71))

### Refactoring

- **data**: Name the load-window component check by its fields
  ([#1347](https://github.com/Gharib89/crm/pull/1347),
  [`7313097`](https://github.com/Gharib89/crm/commit/731309766485489591880237e491c1d111530c71))


## v1.125.0 (2026-11-19)

### Documentation

- **inventory**: Document the five schema v5 kinds; findings v2 schema names them
  ([#1348](https://github.com/Gharib89/crm/pull/1348),
  [`c30c5cd`](https://github.com/Gharib89/crm/commit/c30c5cdcc94e15fdb3d710a6d81f6e1165f33868))

### Features

- **inventory**: Package each new kind, v5 fixtures, ADR 0032 amendment
  ([#1348](https://github.com/Gharib89/crm/pull/1348),
  [`c30c5cd`](https://github.com/Gharib89/crm/commit/c30c5cdcc94e15fdb3d710a6d81f6e1165f33868))

- **inventory**: Security roles, field security profiles, duplicate rules, email templates and
  connection roles as inventory kinds ([#1348](https://github.com/Gharib89/crm/pull/1348),
  [`c30c5cd`](https://github.com/Gharib89/crm/commit/c30c5cdcc94e15fdb3d710a6d81f6e1165f33868))

- **inventory**: WIP extract security roles, field security profiles, duplicate rules, email
  templates and connection roles ([#1348](https://github.com/Gharib89/crm/pull/1348),
  [`c30c5cd`](https://github.com/Gharib89/crm/commit/c30c5cdcc94e15fdb3d710a6d81f6e1165f33868))

### Refactoring

- **inventory**: One canonical JSON helper for extract and assess
  ([#1348](https://github.com/Gharib89/crm/pull/1348),
  [`c30c5cd`](https://github.com/Gharib89/crm/commit/c30c5cdcc94e15fdb3d710a6d81f6e1165f33868))

### Testing

- **inventory**: Live e2e asserts each schema v5 kind is read complete
  ([#1348](https://github.com/Gharib89/crm/pull/1348),
  [`c30c5cd`](https://github.com/Gharib89/crm/commit/c30c5cdcc94e15fdb3d710a6d81f6e1165f33868))


## v1.124.0 (2026-11-19)

### Bug Fixes

- **data**: Keep leading-zero codes as text in data compare and tighten its input rules
  ([#1346](https://github.com/Gharib89/crm/pull/1346),
  [`f2793e9`](https://github.com/Gharib89/crm/commit/f2793e95bc2423586e7247fdf4156bc6a622e96c))

- **data**: Match a whole cell in data compare's number and GUID rules
  ([#1346](https://github.com/Gharib89/crm/pull/1346),
  [`f2793e9`](https://github.com/Gharib89/crm/commit/f2793e95bc2423586e7247fdf4156bc6a622e96c))

- **data**: Never pair rows on a blank key in data compare
  ([#1346](https://github.com/Gharib89/crm/pull/1346),
  [`f2793e9`](https://github.com/Gharib89/crm/commit/f2793e95bc2423586e7247fdf4156bc6a622e96c))

- **data**: Read only the exported boolean spellings in data compare, and report a non-UTF-8 file
  ([#1346](https://github.com/Gharib89/crm/pull/1346),
  [`f2793e9`](https://github.com/Gharib89/crm/commit/f2793e95bc2423586e7247fdf4156bc6a622e96c))

- **data**: Validate --map targets, keep an omitted field unknown, stream CSV imports
  ([#1346](https://github.com/Gharib89/crm/pull/1346),
  [`f2793e9`](https://github.com/Gharib89/crm/commit/f2793e95bc2423586e7247fdf4156bc6a622e96c))

### Chores

- **ci**: Collect the evals/ offline suite in the default pytest run
  ([#1337](https://github.com/Gharib89/crm/pull/1337),
  [`188d835`](https://github.com/Gharib89/crm/commit/188d8358a6eab022448d7b8b27abc48ba48909af))

- **ci**: Name the evals scope in the remaining suite-scope docs
  ([#1337](https://github.com/Gharib89/crm/pull/1337),
  [`188d835`](https://github.com/Gharib89/crm/commit/188d8358a6eab022448d7b8b27abc48ba48909af))

- **ci**: Skip the POSIX-only evals tree on Windows
  ([#1337](https://github.com/Gharib89/crm/pull/1337),
  [`188d835`](https://github.com/Gharib89/crm/commit/188d8358a6eab022448d7b8b27abc48ba48909af))

- **skills**: Refresh derived skills from Gharib89/skills main (ship 0.69.0)
  ([#1336](https://github.com/Gharib89/crm/pull/1336),
  [`e5cee33`](https://github.com/Gharib89/crm/commit/e5cee332f9de25efadfb251144a123c5a3cad182))

### Documentation

- **data**: Document crm data compare in README, how-to, the crm skill and GLOSSARY
  ([#1346](https://github.com/Gharib89/crm/pull/1346),
  [`f2793e9`](https://github.com/Gharib89/crm/commit/f2793e95bc2423586e7247fdf4156bc6a622e96c))

- **data**: State the omitted-field rule in data compare's help, and when read_csv_raw fills its
  header ([#1346](https://github.com/Gharib89/crm/pull/1346),
  [`f2793e9`](https://github.com/Gharib89/crm/commit/f2793e95bc2423586e7247fdf4156bc6a622e96c))

- **standards**: An edit to a rule stated in several places updates every copy
  ([#1338](https://github.com/Gharib89/crm/pull/1338),
  [`a7d0478`](https://github.com/Gharib89/crm/commit/a7d04786d6f84ac5cad0f4ee3df3668f68e7c5a9))

- **standards**: Keep the CodeRabbit sentence on its own line
  ([#1338](https://github.com/Gharib89/crm/pull/1338),
  [`a7d0478`](https://github.com/Gharib89/crm/commit/a7d04786d6f84ac5cad0f4ee3df3668f68e7c5a9))

### Features

- **data**: Crm data compare, an offline comparison of two row files by key
  ([#1346](https://github.com/Gharib89/crm/pull/1346),
  [`f2793e9`](https://github.com/Gharib89/crm/commit/f2793e95bc2423586e7247fdf4156bc6a622e96c))


## v1.123.3 (2026-11-18)

### Bug Fixes

- **data**: Clear a null lookup through $ref on an on-premises import
  ([#1331](https://github.com/Gharib89/crm/pull/1331),
  [`eac2e98`](https://github.com/Gharib89/crm/commit/eac2e98227b0cbfd75da4428368cacdea513fb33))

- **data**: Keep an import $batch within the request cap, one on-prem split helper
  ([#1331](https://github.com/Gharib89/crm/pull/1331),
  [`eac2e98`](https://github.com/Gharib89/crm/commit/eac2e98227b0cbfd75da4428368cacdea513fb33))

- **records**: Clear a null lookup through $ref on an on-premises entity write
  ([#1331](https://github.com/Gharib89/crm/pull/1331),
  [`eac2e98`](https://github.com/Gharib89/crm/commit/eac2e98227b0cbfd75da4428368cacdea513fb33))

- **records**: Clear a null lookup through $ref on an on-premises write
  ([#1331](https://github.com/Gharib89/crm/pull/1331),
  [`eac2e98`](https://github.com/Gharib89/crm/commit/eac2e98227b0cbfd75da4428368cacdea513fb33))

- **records**: Keep a failed changeset part's error code, one $ref builder
  ([#1331](https://github.com/Gharib89/crm/pull/1331),
  [`eac2e98`](https://github.com/Gharib89/crm/commit/eac2e98227b0cbfd75da4428368cacdea513fb33))

- **records**: Report a failed changeset part, and tighten the skill's null-lookup note
  ([#1331](https://github.com/Gharib89/crm/pull/1331),
  [`eac2e98`](https://github.com/Gharib89/crm/commit/eac2e98227b0cbfd75da4428368cacdea513fb33))

### Code Style

- **backend**: Close entity_id_result's docstring on its own line
  ([#1331](https://github.com/Gharib89/crm/pull/1331),
  [`eac2e98`](https://github.com/Gharib89/crm/commit/eac2e98227b0cbfd75da4428368cacdea513fb33))

### Documentation

- **batch**: State the $batch request cap once ([#1331](https://github.com/Gharib89/crm/pull/1331),
  [`eac2e98`](https://github.com/Gharib89/crm/commit/eac2e98227b0cbfd75da4428368cacdea513fb33))

- **records**: Say how each target clears a null lookup
  ([#1331](https://github.com/Gharib89/crm/pull/1331),
  [`eac2e98`](https://github.com/Gharib89/crm/commit/eac2e98227b0cbfd75da4428368cacdea513fb33))

- **skill**: Fit the null-lookup note in records.md's byte cap
  ([#1331](https://github.com/Gharib89/crm/pull/1331),
  [`eac2e98`](https://github.com/Gharib89/crm/commit/eac2e98227b0cbfd75da4428368cacdea513fb33))

### Testing

- **e2e**: Entity update with a null lookup clears it
  ([#1331](https://github.com/Gharib89/crm/pull/1331),
  [`eac2e98`](https://github.com/Gharib89/crm/commit/eac2e98227b0cbfd75da4428368cacdea513fb33))


## v1.123.2 (2026-11-18)

### Bug Fixes

- **inventory**: Name on-prem v9 in the extract help's ribbon-table sentence
  ([#1330](https://github.com/Gharib89/crm/pull/1330),
  [`368ca11`](https://github.com/Gharib89/crm/commit/368ca11c4fa5965eb829b59d2e4ec4bc451f631e))

- **inventory**: Read the ribbon tables on an on-prem org that refuses the Default export
  ([#1330](https://github.com/Gharib89/crm/pull/1330),
  [`368ca11`](https://github.com/Gharib89/crm/commit/368ca11c4fa5965eb829b59d2e4ec4bc451f631e))


## v1.123.1 (2026-11-18)

### Bug Fixes

- **solution**: Name the attribute the package-era finding was read from
  ([#1329](https://github.com/Gharib89/crm/pull/1329),
  [`845b6fe`](https://github.com/Gharib89/crm/commit/845b6fe12d1320b9f0b7b7b34204cfc45a074096))

- **solution**: Validate flags a CRM 2011 package that every org refuses
  ([#1329](https://github.com/Gharib89/crm/pull/1329),
  [`845b6fe`](https://github.com/Gharib89/crm/commit/845b6fe12d1320b9f0b7b7b34204cfc45a074096))


## v1.123.0 (2026-11-16)

### Bug Fixes

- **inventory**: A converted write clears a lookup given as v2 {Id: null}
  ([#1326](https://github.com/Gharib89/crm/pull/1326),
  [`66c462a`](https://github.com/Gharib89/crm/commit/66c462a659ed16ed3f123d84fa0625bffaaf573c))

- **inventory**: A converted write throws on a null lookup for an on-premises target
  ([#1326](https://github.com/Gharib89/crm/pull/1326),
  [`66c462a`](https://github.com/Gharib89/crm/commit/66c462a659ed16ed3f123d84fa0625bffaaf573c))

- **inventory**: A null owner keeps its own reason on an on-premises target
  ([#1326](https://github.com/Gharib89/crm/pull/1326),
  [`66c462a`](https://github.com/Gharib89/crm/commit/66c462a659ed16ed3f123d84fa0625bffaaf573c))

- **inventory**: Allow only literal headers and handlers before a converted header
  ([#1326](https://github.com/Gharib89/crm/pull/1326),
  [`66c462a`](https://github.com/Gharib89/crm/commit/66c462a659ed16ed3f123d84fa0625bffaaf573c))

- **inventory**: An X-HTTP-Method header on another function's own request is not this one's
  ([#1326](https://github.com/Gharib89/crm/pull/1326),
  [`66c462a`](https://github.com/Gharib89/crm/commit/66c462a659ed16ed3f123d84fa0625bffaaf573c))

- **inventory**: Emit a converted call's method upper-case and refuse a write past 15 digits
  ([#1326](https://github.com/Gharib89/crm/pull/1326),
  [`66c462a`](https://github.com/Gharib89/crm/commit/66c462a659ed16ed3f123d84fa0625bffaaf573c))

- **inventory**: Keep a conditional X-HTTP-Method header as manual review
  ([#1326](https://github.com/Gharib89/crm/pull/1326),
  [`66c462a`](https://github.com/Gharib89/crm/commit/66c462a659ed16ed3f123d84fa0625bffaaf573c))

- **inventory**: Name the lookup kind a null cannot clear without an article
  ([#1326](https://github.com/Gharib89/crm/pull/1326),
  [`66c462a`](https://github.com/Gharib89/crm/commit/66c462a659ed16ed3f123d84fa0625bffaaf573c))

- **inventory**: Prove nothing sends between a converted open and its header
  ([#1326](https://github.com/Gharib89/crm/pull/1326),
  [`66c462a`](https://github.com/Gharib89/crm/commit/66c462a659ed16ed3f123d84fa0625bffaaf573c))

- **inventory**: Refuse a non-ISO date and a header outside open-to-send
  ([#1326](https://github.com/Gharib89/crm/pull/1326),
  [`66c462a`](https://github.com/Gharib89/crm/commit/66c462a659ed16ed3f123d84fa0625bffaaf573c))

- **inventory**: Refuse a replaced request method and a compound open before a converted header
  ([#1326](https://github.com/Gharib89/crm/pull/1326),
  [`66c462a`](https://github.com/Gharib89/crm/commit/66c462a659ed16ed3f123d84fa0625bffaaf573c))

### Documentation

- **inventory**: Convert's OData v2 coverage includes writes
  ([#1326](https://github.com/Gharib89/crm/pull/1326),
  [`66c462a`](https://github.com/Gharib89/crm/commit/66c462a659ed16ed3f123d84fa0625bffaaf573c))

### Features

- **inventory**: Convert OData v2 writes (POST, MERGE, DELETE) to the Web API
  ([#1326](https://github.com/Gharib89/crm/pull/1326),
  [`66c462a`](https://github.com/Gharib89/crm/commit/66c462a659ed16ed3f123d84fa0625bffaaf573c))

### Refactoring

- **inventory**: Say why a converted write skips the hole check
  ([#1326](https://github.com/Gharib89/crm/pull/1326),
  [`66c462a`](https://github.com/Gharib89/crm/commit/66c462a659ed16ed3f123d84fa0625bffaaf573c))

- **inventory**: Self-review round 2 names and the full re-extract condition
  ([#1326](https://github.com/Gharib89/crm/pull/1326),
  [`66c462a`](https://github.com/Gharib89/crm/commit/66c462a659ed16ed3f123d84fa0625bffaaf573c))

### Testing

- **inventory**: Assert the findings v2 contract in the live extract test
  ([#1324](https://github.com/Gharib89/crm/pull/1324),
  [`58a5589`](https://github.com/Gharib89/crm/commit/58a5589931be8e930192c0748354255afd722b73))

- **inventory**: Extract and diff cover the write metadata fields
  ([#1326](https://github.com/Gharib89/crm/pull/1326),
  [`66c462a`](https://github.com/Gharib89/crm/commit/66c462a659ed16ed3f123d84fa0625bffaaf573c))

- **inventory**: Give the adapter's node harness the whole environment
  ([#1326](https://github.com/Gharib89/crm/pull/1326),
  [`66c462a`](https://github.com/Gharib89/crm/commit/66c462a659ed16ed3f123d84fa0625bffaaf573c))


## v1.122.0 (2026-11-16)

### Bug Fixes

- **inventory**: The OData v2 follow cuts a filter value at its innermost variable
  ([#1322](https://github.com/Gharib89/crm/pull/1322),
  [`98e9d85`](https://github.com/Gharib89/crm/commit/98e9d8568a00258ecfeb05b71feda8c749d9b614))

- **inventory**: The OData v2 follow refuses a let or const in a program-level block
  ([#1322](https://github.com/Gharib89/crm/pull/1322),
  [`98e9d85`](https://github.com/Gharib89/crm/commit/98e9d8568a00258ecfeb05b71feda8c749d9b614))

- **inventory**: The OData v2 follow refuses destructured, block-scoped and non-enclosing writes
  ([#1322](https://github.com/Gharib89/crm/pull/1322),
  [`98e9d85`](https://github.com/Gharib89/crm/commit/98e9d8568a00258ecfeb05b71feda8c749d9b614))

### Documentation

- **adr**: Translate OData v2 write bodies in the convert adapter
  ([#1321](https://github.com/Gharib89/crm/pull/1321),
  [`63bd14d`](https://github.com/Gharib89/crm/commit/63bd14d6c656a201172b95dfa7c22a9a49c83d5d))

- **inventory**: List the never-assigned, self-referencing and not-plain OData v2 follow stops
  ([#1322](https://github.com/Gharib89/crm/pull/1322),
  [`98e9d85`](https://github.com/Gharib89/crm/commit/98e9d8568a00258ecfeb05b71feda8c749d9b614))

- **inventory**: Name every OData v2 follow stop in both convert tables
  ([#1322](https://github.com/Gharib89/crm/pull/1322),
  [`98e9d85`](https://github.com/Gharib89/crm/commit/98e9d8568a00258ecfeb05b71feda8c749d9b614))

- **inventory**: The OData v2 variable follow and its refusals
  ([#1322](https://github.com/Gharib89/crm/pull/1322),
  [`98e9d85`](https://github.com/Gharib89/crm/commit/98e9d8568a00258ecfeb05b71feda8c749d9b614))

### Features

- **inventory**: Convert follows an OData v2 URL built in a variable
  ([#1322](https://github.com/Gharib89/crm/pull/1322),
  [`98e9d85`](https://github.com/Gharib89/crm/commit/98e9d8568a00258ecfeb05b71feda8c749d9b614))

### Refactoring

- **inventory**: One open-call test and one shared-read test in the OData v2 follow
  ([#1322](https://github.com/Gharib89/crm/pull/1322),
  [`98e9d85`](https://github.com/Gharib89/crm/commit/98e9d8568a00258ecfeb05b71feda8c749d9b614))

### Testing

- **inventory**: A followed URL reused as a for-in loop variable stays refused
  ([#1322](https://github.com/Gharib89/crm/pull/1322),
  [`98e9d85`](https://github.com/Gharib89/crm/commit/98e9d8568a00258ecfeb05b71feda8c749d9b614))

- **inventory**: Fixtures for the OData v2 variable follow
  ([#1322](https://github.com/Gharib89/crm/pull/1322),
  [`98e9d85`](https://github.com/Gharib89/crm/commit/98e9d8568a00258ecfeb05b71feda8c749d9b614))

- **inventory**: Pin the loop-reuse stop to the reason it emits
  ([#1322](https://github.com/Gharib89/crm/pull/1322),
  [`98e9d85`](https://github.com/Gharib89/crm/commit/98e9d8568a00258ecfeb05b71feda8c749d9b614))


## v1.121.6 (2026-11-16)

### Bug Fixes

- **migration-skill**: A browser-test recipe so a script or form package can reach complete
  ([#1318](https://github.com/Gharib89/crm/pull/1318),
  [`8164fd5`](https://github.com/Gharib89/crm/commit/8164fd5332e32d36e0b6061dc98a7dde6f0643c4))

- **migration-skill**: A runner setup or page-load error reads blocked, not fail
  ([#1318](https://github.com/Gharib89/crm/pull/1318),
  [`8164fd5`](https://github.com/Gharib89/crm/commit/8164fd5332e32d36e0b6061dc98a7dde6f0643c4))

- **migration-skill**: Drop the repeated crash line and rewrap the browser-test recipe
  ([#1318](https://github.com/Gharib89/crm/pull/1318),
  [`8164fd5`](https://github.com/Gharib89/crm/commit/8164fd5332e32d36e0b6061dc98a7dde6f0643c4))

- **migration-skill**: One home for the browser-only kinds, crash and precondition outcomes
  ([#1318](https://github.com/Gharib89/crm/pull/1318),
  [`8164fd5`](https://github.com/Gharib89/crm/commit/8164fd5332e32d36e0b6061dc98a7dde6f0643c4))

- **migration-skill**: Say where a ribbon or site map label comes from; give navigation the sign-in
  window ([#1318](https://github.com/Gharib89/crm/pull/1318),
  [`8164fd5`](https://github.com/Gharib89/crm/commit/8164fd5332e32d36e0b6061dc98a7dde6f0643c4))

- **migration-skill**: The evidence scrub grep matches session cookie names
  ([#1318](https://github.com/Gharib89/crm/pull/1318),
  [`8164fd5`](https://github.com/Gharib89/crm/commit/8164fd5332e32d36e0b6061dc98a7dde6f0643c4))

- **migration-skill**: Tighten the browser-test recipe after self-review
  ([#1318](https://github.com/Gharib89/crm/pull/1318),
  [`8164fd5`](https://github.com/Gharib89/crm/commit/8164fd5332e32d36e0b6061dc98a7dde6f0643c4))

### Documentation

- **adr**: Follow OData v2 URL variables statically in convert
  ([#1319](https://github.com/Gharib89/crm/pull/1319),
  [`020af13`](https://github.com/Gharib89/crm/commit/020af1375f52ed2fcc36894ecfa0c0ef9f97f78f))

### Testing

- **evals**: Regenerate the migration worked example's source map
  ([#1317](https://github.com/Gharib89/crm/pull/1317),
  [`27394b3`](https://github.com/Gharib89/crm/commit/27394b35210d6850c441317036b70623325efb7a))


## v1.121.5 (2026-11-16)

### Bug Fixes

- **cli**: Keep global flags when run as python -m crm.cli
  ([#1315](https://github.com/Gharib89/crm/pull/1315),
  [`7c1fcd1`](https://github.com/Gharib89/crm/commit/7c1fcd1893268c6585d0b3ebc48a808500c7e5f8))


## v1.121.4 (2026-11-15)

### Bug Fixes

- **solution**: List the new checks in the validate --help body
  ([#1312](https://github.com/Gharib89/crm/pull/1312),
  [`eeb5223`](https://github.com/Gharib89/crm/commit/eeb52235d240ae8b9969061aaf1b5c68cebf0c83))

- **solution**: Name package-origin in the validate docstrings and comment
  ([#1312](https://github.com/Gharib89/crm/pull/1312),
  [`eeb5223`](https://github.com/Gharib89/crm/commit/eeb52235d240ae8b9969061aaf1b5c68cebf0c83))

- **solution**: Validate flags an online-built package on on-premises, skips platform ribbon
  libraries ([#1312](https://github.com/Gharib89/crm/pull/1312),
  [`eeb5223`](https://github.com/Gharib89/crm/commit/eeb52235d240ae8b9969061aaf1b5c68cebf0c83))


## v1.121.3 (2026-11-13)

### Bug Fixes

- **cli**: Mark query count a snapshot, say what a readiness pass row passed, keep CRLF in repo
  diffs ([#1310](https://github.com/Gharib89/crm/pull/1310),
  [`792f20b`](https://github.com/Gharib89/crm/commit/792f20b1ff0d29495e60a1f44c352d7d99d02b99))

- **inventory**: A mapped readiness pass row claims no total it did not judge
  ([#1310](https://github.com/Gharib89/crm/pull/1310),
  [`792f20b`](https://github.com/Gharib89/crm/commit/792f20b1ff0d29495e60a1f44c352d7d99d02b99))

- **inventory**: Record a matched web resource's line endings in the source map; point exact_count
  at --all --count ([#1310](https://github.com/Gharib89/crm/pull/1310),
  [`792f20b`](https://github.com/Gharib89/crm/commit/792f20b1ff0d29495e60a1f44c352d7d99d02b99))

- **query**: Point exact_count at a command whose output is exact
  ([#1310](https://github.com/Gharib89/crm/pull/1310),
  [`792f20b`](https://github.com/Gharib89/crm/commit/792f20b1ff0d29495e60a1f44c352d7d99d02b99))

- **skill**: Keep records.md under its byte cap ([#1310](https://github.com/Gharib89/crm/pull/1310),
  [`792f20b`](https://github.com/Gharib89/crm/commit/792f20b1ff0d29495e60a1f44c352d7d99d02b99))

- **skill**: Records.md exact-count example reads data length; test the select branch
  ([#1310](https://github.com/Gharib89/crm/pull/1310),
  [`792f20b`](https://github.com/Gharib89/crm/commit/792f20b1ff0d29495e60a1f44c352d7d99d02b99))

### Testing

- **inventory**: Apply the repo diff with autocrlf off so Windows keeps the file's endings
  ([#1310](https://github.com/Gharib89/crm/pull/1310),
  [`792f20b`](https://github.com/Gharib89/crm/commit/792f20b1ff0d29495e60a1f44c352d7d99d02b99))

- **inventory**: Cover a repo diff's BOM and mixed-ending fallback; docs: query count snapshot
  fields ([#1310](https://github.com/Gharib89/crm/pull/1310),
  [`792f20b`](https://github.com/Gharib89/crm/commit/792f20b1ff0d29495e60a1f44c352d7d99d02b99))


## v1.121.2 (2026-11-13)

### Bug Fixes

- **rules**: Bump the rules to 15 after merging main and regenerate the worked example
  ([#1309](https://github.com/Gharib89/crm/pull/1309),
  [`a56f70d`](https://github.com/Gharib89/crm/commit/a56f70d4f0552d930330ecbc730aa2371da2cb85))

- **rules**: Flag Silverlight, ActiveX, attachEvent and showModalDialog in web resources
  ([#1309](https://github.com/Gharib89/crm/pull/1309),
  [`a56f70d`](https://github.com/Gharib89/crm/commit/a56f70d4f0552d930330ecbc730aa2371da2cb85))

### Refactoring

- **rules**: Share the FieldIn value match between selection and evaluation
  ([#1309](https://github.com/Gharib89/crm/pull/1309),
  [`a56f70d`](https://github.com/Gharib89/crm/commit/a56f70d4f0552d930330ecbc730aa2371da2cb85))


## v1.121.1 (2026-11-13)

### Bug Fixes

- **query**: Correct the e2e page-size comment ([#1308](https://github.com/Gharib89/crm/pull/1308),
  [`329586e`](https://github.com/Gharib89/crm/commit/329586e4203e2219486e3fe4a473220da1d5b9a6))

- **query**: Follow pages on a tracked read so the delta token arrives
  ([#1308](https://github.com/Gharib89/crm/pull/1308),
  [`329586e`](https://github.com/Gharib89/crm/commit/329586e4203e2219486e3fe4a473220da1d5b9a6))

- **query**: Self-review round 1, share the Prefer literal and assert delta_link
  ([#1308](https://github.com/Gharib89/crm/pull/1308),
  [`329586e`](https://github.com/Gharib89/crm/commit/329586e4203e2219486e3fe4a473220da1d5b9a6))


## v1.121.0 (2026-11-13)

### Bug Fixes

- **inventory**: An undecodable TargetFrameworkAttribute value is unreadable, not absent
  ([#1306](https://github.com/Gharib89/crm/pull/1306),
  [`2792811`](https://github.com/Gharib89/crm/commit/27928110281d2b7695fa33a96ba1d0a7dafdecb2))

- **inventory**: Give the binary readiness row its own basis and claim no passes it cannot see
  ([#1306](https://github.com/Gharib89/crm/pull/1306),
  [`2792811`](https://github.com/Gharib89/crm/commit/27928110281d2b7695fa33a96ba1d0a7dafdecb2))

- **inventory**: Name the no-.NET-Framework reason in help and docs, read the version leniently
  ([#1306](https://github.com/Gharib89/crm/pull/1306),
  [`2792811`](https://github.com/Gharib89/crm/commit/27928110281d2b7695fa33a96ba1d0a7dafdecb2))

- **inventory**: Read a plug-in binary's framework past its profile, unknown when it names none
  ([#1306](https://github.com/Gharib89/crm/pull/1306),
  [`2792811`](https://github.com/Gharib89/crm/commit/27928110281d2b7695fa33a96ba1d0a7dafdecb2))

### Chores

- **evals**: Name the results.json digest and fixture path in the regenerate note
  ([#1307](https://github.com/Gharib89/crm/pull/1307),
  [`df9f57d`](https://github.com/Gharib89/crm/commit/df9f57d822f3adace8ac425e14ef246596de0620))

- **evals**: Say when to regenerate the migration worked example
  ([#1307](https://github.com/Gharib89/crm/pull/1307),
  [`df9f57d`](https://github.com/Gharib89/crm/commit/df9f57d822f3adace8ac425e14ef246596de0620))

### Documentation

- **inventory**: Describe the plugin-binary-sdk-net462 rule in help, how-to and skills
  ([#1306](https://github.com/Gharib89/crm/pull/1306),
  [`2792811`](https://github.com/Gharib89/crm/commit/27928110281d2b7695fa33a96ba1d0a7dafdecb2))

### Features

- **inventory**: Read an unmapped plug-in assembly's target framework and SDK references from its
  binary ([#1306](https://github.com/Gharib89/crm/pull/1306),
  [`2792811`](https://github.com/Gharib89/crm/commit/27928110281d2b7695fa33a96ba1d0a7dafdecb2))

### Testing

- **inventory**: Fold the lenient framework case into the parse table
  ([#1306](https://github.com/Gharib89/crm/pull/1306),
  [`2792811`](https://github.com/Gharib89/crm/commit/27928110281d2b7695fa33a96ba1d0a7dafdecb2))


## v1.120.18 (2026-11-13)

### Bug Fixes

- **inventory**: Check-applied says when it checked no entry
  ([#1305](https://github.com/Gharib89/crm/pull/1305),
  [`b6b87d8`](https://github.com/Gharib89/crm/commit/b6b87d875dbd8f1f99b33274916c674a6a6f86cb))

- **inventory**: Reword the nothing-checked warning, keep step 5's gate plain
  ([#1305](https://github.com/Gharib89/crm/pull/1305),
  [`b6b87d8`](https://github.com/Gharib89/crm/commit/b6b87d875dbd8f1f99b33274916c674a6a6f86cb))

- **migration-skill**: Step 5 keeps the no-repository path the remediation page names
  ([#1305](https://github.com/Gharib89/crm/pull/1305),
  [`b6b87d8`](https://github.com/Gharib89/crm/commit/b6b87d875dbd8f1f99b33274916c674a6a6f86cb))


## v1.120.17 (2026-11-13)

### Bug Fixes

- **plugin**: A read-back row without a name claims no stored name
  ([#1304](https://github.com/Gharib89/crm/pull/1304),
  [`5dcdd91`](https://github.com/Gharib89/crm/commit/5dcdd91f8c7c67cef9d73b23bd95d5629f8e608a))

- **plugin**: Register-assembly reports the stored name, read back from the org
  ([#1304](https://github.com/Gharib89/crm/pull/1304),
  [`5dcdd91`](https://github.com/Gharib89/crm/commit/5dcdd91f8c7c67cef9d73b23bd95d5629f8e608a))

### Chores

- **skills**: Refresh derived skills ([#1303](https://github.com/Gharib89/crm/pull/1303),
  [`a7e06bc`](https://github.com/Gharib89/crm/commit/a7e06bcc9e87f2a24929e1279575098a59484a9d))


## v1.120.16 (2026-11-13)

### Bug Fixes

- **migration-skill**: State what the skill does not cover and close the gaps a trial agent had to
  guess ([#1302](https://github.com/Gharib89/crm/pull/1302),
  [`af30a7b`](https://github.com/Gharib89/crm/commit/af30a7b03c2538d25195637bbc97d2befdd520e0))

### Documentation

- **migration-skill**: Apply self-review round 1 findings
  ([#1302](https://github.com/Gharib89/crm/pull/1302),
  [`af30a7b`](https://github.com/Gharib89/crm/commit/af30a7b03c2538d25195637bbc97d2befdd520e0))

- **migration-skill**: Apply self-review round 2 findings
  ([#1302](https://github.com/Gharib89/crm/pull/1302),
  [`af30a7b`](https://github.com/Gharib89/crm/commit/af30a7b03c2538d25195637bbc97d2befdd520e0))

- **migration-skill**: Rewrap one line from round 3
  ([#1302](https://github.com/Gharib89/crm/pull/1302),
  [`af30a7b`](https://github.com/Gharib89/crm/commit/af30a7b03c2538d25195637bbc97d2befdd520e0))

- **migration-skill**: State what the skill does not cover and close the gaps a trial agent had to
  guess ([#1302](https://github.com/Gharib89/crm/pull/1302),
  [`af30a7b`](https://github.com/Gharib89/crm/commit/af30a7b03c2538d25195637bbc97d2befdd520e0))


## v1.120.15 (2026-11-13)

### Bug Fixes

- **data**: Export --format jsonl and --include-lookups so export output imports back
  ([#1300](https://github.com/Gharib89/crm/pull/1300),
  [`f9f1717`](https://github.com/Gharib89/crm/commit/f9f171760ca44ef19623ebb8874e70f6d1b98ba6))

- **data**: Import exits 1 on failed rows, its dry run checks columns, and jsonl export imports back
  ([#1300](https://github.com/Gharib89/crm/pull/1300),
  [`f9f1717`](https://github.com/Gharib89/crm/commit/f9f171760ca44ef19623ebb8874e70f6d1b98ba6))

- **data**: Import reports failure honestly: --fail-on-error, a validating dry run, the failing row,
  dropped lookups ([#1300](https://github.com/Gharib89/crm/pull/1300),
  [`f9f1717`](https://github.com/Gharib89/crm/commit/f9f171760ca44ef19623ebb8874e70f6d1b98ba6))

- **data**: Satisfy strict pyright; keep _ordered_keys' default
  ([#1300](https://github.com/Gharib89/crm/pull/1300),
  [`f9f1717`](https://github.com/Gharib89/crm/commit/f9f171760ca44ef19623ebb8874e70f6d1b98ba6))

- **data**: Self-review round 1 fixes for import reporting and jsonl export
  ([#1300](https://github.com/Gharib89/crm/pull/1300),
  [`f9f1717`](https://github.com/Gharib89/crm/commit/f9f171760ca44ef19623ebb8874e70f6d1b98ba6))

### Documentation

- **data**: --fail-on-error, the validating dry run and jsonl export for re-import
  ([#1300](https://github.com/Gharib89/crm/pull/1300),
  [`f9f1717`](https://github.com/Gharib89/crm/commit/f9f171760ca44ef19623ebb8874e70f6d1b98ba6))

### Refactoring

- **data**: Every include-annotations Prefer goes through annotations_prefer
  ([#1300](https://github.com/Gharib89/crm/pull/1300),
  [`f9f1717`](https://github.com/Gharib89/crm/commit/f9f171760ca44ef19623ebb8874e70f6d1b98ba6))


## v1.120.14 (2026-11-13)

### Bug Fixes

- **inventory**: Count dropped uncovered records in usage_filtered
  ([#1301](https://github.com/Gharib89/crm/pull/1301),
  [`dea26d8`](https://github.com/Gharib89/crm/commit/dea26d8d30de9f5cc27d81e734873d0108af54bb))

- **inventory**: Give an uncovered kind's records no per-record not-run unknown
  ([#1301](https://github.com/Gharib89/crm/pull/1301),
  [`dea26d8`](https://github.com/Gharib89/crm/commit/dea26d8d30de9f5cc27d81e734873d0108af54bb))

- **inventory**: Roll kinds with no rule up to one entry per kind in the assessment
  ([#1301](https://github.com/Gharib89/crm/pull/1301),
  [`dea26d8`](https://github.com/Gharib89/crm/commit/dea26d8d30de9f5cc27d81e734873d0108af54bb))

### Documentation

- **inventory**: Describe uncovered_kinds and findings schema v2
  ([#1301](https://github.com/Gharib89/crm/pull/1301),
  [`dea26d8`](https://github.com/Gharib89/crm/commit/dea26d8d30de9f5cc27d81e734873d0108af54bb))


## v1.120.13 (2026-11-13)

### Bug Fixes

- **inventory**: Keep a customised stock component owned by the Active solution
  ([#1299](https://github.com/Gharib89/crm/pull/1299),
  [`675b660`](https://github.com/Gharib89/crm/commit/675b660b1113cf2aa2df4ef96f63653b2f71e7a5))

- **inventory**: Name the drop direction in the short solution read error
  ([#1299](https://github.com/Gharib89/crm/pull/1299),
  [`675b660`](https://github.com/Gharib89/crm/commit/675b660b1113cf2aa2df4ef96f63653b2f71e7a5))

- **inventory**: Update the stock-rule docs and docstrings for the Active owner
  ([#1299](https://github.com/Gharib89/crm/pull/1299),
  [`675b660`](https://github.com/Gharib89/crm/commit/675b660b1113cf2aa2df4ef96f63653b2f71e7a5))


## v1.120.12 (2026-11-13)

### Bug Fixes

- **batch**: Apply the impersonation, plug-in bypass and duplicate-detection env settings to $batch
  ([#1297](https://github.com/Gharib89/crm/pull/1297),
  [`a945c40`](https://github.com/Gharib89/crm/commit/a945c40b0f7b657b657b98f4ebc8a4e4078a06db))

- **batch**: Resolve the env headers before the dry-run return
  ([#1297](https://github.com/Gharib89/crm/pull/1297),
  [`a945c40`](https://github.com/Gharib89/crm/commit/a945c40b0f7b657b657b98f4ebc8a4e4078a06db))

### Testing

- **batch**: Gate the as-user live e2e to the cloud target
  ([#1297](https://github.com/Gharib89/crm/pull/1297),
  [`a945c40`](https://github.com/Gharib89/crm/commit/a945c40b0f7b657b657b98f4ebc8a4e4078a06db))

- **batch**: Type the env-header test operations as BatchOperation
  ([#1297](https://github.com/Gharib89/crm/pull/1297),
  [`a945c40`](https://github.com/Gharib89/crm/commit/a945c40b0f7b657b657b98f4ebc8a4e4078a06db))


## v1.120.11 (2026-11-13)

### Bug Fixes

- **inventory**: Assess reads a plug-in assembly unknown when its project rules were not run
  ([#1298](https://github.com/Gharib89/crm/pull/1298),
  [`34751ae`](https://github.com/Gharib89/crm/commit/34751aef5c29ee9de38a6184aa3dbab613a61a03))

- **inventory**: Word the not-mapped reason exactly, drop the no-rule string match
  ([#1298](https://github.com/Gharib89/crm/pull/1298),
  [`34751ae`](https://github.com/Gharib89/crm/commit/34751aef5c29ee9de38a6184aa3dbab613a61a03))


## v1.120.10 (2026-11-13)

### Bug Fixes

- **rules**: Flag direct DOM access in script and HTML web resources
  ([#1296](https://github.com/Gharib89/crm/pull/1296),
  [`a819236`](https://github.com/Gharib89/crm/commit/a819236d3517bbf1eaee61d72249f73d5b0f6899))

- **rules**: Match chained frame hops to the parent document again
  ([#1296](https://github.com/Gharib89/crm/pull/1296),
  [`a819236`](https://github.com/Gharib89/crm/commit/a819236d3517bbf1eaee61d72249f73d5b0f6899))

- **rules**: Tighten the DOM access patterns and share the SARIF test helper
  ([#1296](https://github.com/Gharib89/crm/pull/1296),
  [`a819236`](https://github.com/Gharib89/crm/commit/a819236d3517bbf1eaee61d72249f73d5b0f6899))

### Documentation

- **inventory**: List the DOM access rules and regenerate the worked example
  ([#1296](https://github.com/Gharib89/crm/pull/1296),
  [`a819236`](https://github.com/Gharib89/crm/commit/a819236d3517bbf1eaee61d72249f73d5b0f6899))


## v1.120.9 (2026-11-13)

### Bug Fixes

- **inventory**: Assess classes a 2011 org's SQL-based reports as blockers
  ([#1295](https://github.com/Gharib89/crm/pull/1295),
  [`0b3f315`](https://github.com/Gharib89/crm/commit/0b3f3157e3aabaeee7ea5db7f963d6da9cdfdf8c))

- **inventory**: Key report-sql-datasource on record origin, not iscustomreport
  ([#1295](https://github.com/Gharib89/crm/pull/1295),
  [`0b3f315`](https://github.com/Gharib89/crm/commit/0b3f3157e3aabaeee7ea5db7f963d6da9cdfdf8c))

- **inventory**: Pin readiness on origin-keyed SQL report, drop stale custom prose
  ([#1295](https://github.com/Gharib89/crm/pull/1295),
  [`0b3f315`](https://github.com/Gharib89/crm/commit/0b3f3157e3aabaeee7ea5db7f963d6da9cdfdf8c))

### Documentation

- **skill**: Shorten the report-sql-datasource origin note
  ([#1295](https://github.com/Gharib89/crm/pull/1295),
  [`0b3f315`](https://github.com/Gharib89/crm/commit/0b3f3157e3aabaeee7ea5db7f963d6da9cdfdf8c))

### Testing

- **inventory**: Narrow the optional reason for pyright
  ([#1295](https://github.com/Gharib89/crm/pull/1295),
  [`0b3f315`](https://github.com/Gharib89/crm/commit/0b3f3157e3aabaeee7ea5db7f963d6da9cdfdf8c))


## v1.120.8 (2026-11-13)

### Bug Fixes

- **inventory**: Verify reports each package's requirements per status
  ([#1293](https://github.com/Gharib89/crm/pull/1293),
  [`22eada6`](https://github.com/Gharib89/crm/commit/22eada66d3d2f23d72a089c4dd9c2bdf71d7e422))


## v1.120.7 (2026-11-13)

### Bug Fixes

- **ci**: Find the e2e failure issue by title alone, and use checkout v6
  ([#1287](https://github.com/Gharib89/crm/pull/1287),
  [`a62b6b1`](https://github.com/Gharib89/crm/commit/a62b6b1e6b5a3b3dded7ddbaa11ba49e6fe1be39))

### Chores

- **ci**: Address self-review: ADR amendment, stale PAT comment, clearer re-run text
  ([#1267](https://github.com/Gharib89/crm/pull/1267),
  [`e53a03e`](https://github.com/Gharib89/crm/commit/e53a03e715b327eeb1d1b119c3ab3dec4f469233))

- **ci**: Job timeouts on every workflow and a needs-triage issue when the scheduled live e2e fails
  ([#1287](https://github.com/Gharib89/crm/pull/1287),
  [`a62b6b1`](https://github.com/Gharib89/crm/commit/a62b6b1e6b5a3b3dded7ddbaa11ba49e6fe1be39))

- **ci**: Limit the manual re-run advice to the cases a re-run can recover
  ([#1267](https://github.com/Gharib89/crm/pull/1267),
  [`e53a03e`](https://github.com/Gharib89/crm/commit/e53a03e715b327eeb1d1b119c3ab3dec4f469233))

- **ci**: Note that --admin merge needs a temporary bypass after #1252
  ([#1267](https://github.com/Gharib89/crm/pull/1267),
  [`e53a03e`](https://github.com/Gharib89/crm/commit/e53a03e715b327eeb1d1b119c3ab3dec4f469233))

- **ci**: Push releases over a deploy key, not the owner PAT
  ([#1267](https://github.com/Gharib89/crm/pull/1267),
  [`e53a03e`](https://github.com/Gharib89/crm/commit/e53a03e715b327eeb1d1b119c3ab3dec4f469233))

- **ci**: Reconcile the traps doc with the manual tag-bypass path
  ([#1267](https://github.com/Gharib89/crm/pull/1267),
  [`e53a03e`](https://github.com/Gharib89/crm/commit/e53a03e715b327eeb1d1b119c3ab3dec4f469233))


## v1.120.6 (2026-11-13)

### Bug Fixes

- **skill**: One home for each inventory verb, and an arrival form check that answers on a 2011
  extract ([#1270](https://github.com/Gharib89/crm/pull/1270),
  [`14e8812`](https://github.com/Gharib89/crm/commit/14e88127c6dfced606407b59d1dbef8c6d4aab78))

### Chores

- **skills**: Remove the dead vendored blindspot, quiz-before-merge and grill-me skills
  ([#1269](https://github.com/Gharib89/crm/pull/1269),
  [`afca7da`](https://github.com/Gharib89/crm/commit/afca7daf91ec34fb2a75dd587a2ac70eb6fbc3bf))

### Documentation

- **skill**: Name every library unknown reason assess emits
  ([#1270](https://github.com/Gharib89/crm/pull/1270),
  [`14e8812`](https://github.com/Gharib89/crm/commit/14e88127c6dfced606407b59d1dbef8c6d4aab78))

- **skill**: One home for each inventory verb, and an arrival form check that answers on a 2011
  extract ([#1270](https://github.com/Gharib89/crm/pull/1270),
  [`14e8812`](https://github.com/Gharib89/crm/commit/14e88127c6dfced606407b59d1dbef8c6d4aab78))

- **skill**: Restore repair guidance lost in the move, split assess unknown reasons, count unread
  form activation ([#1270](https://github.com/Gharib89/crm/pull/1270),
  [`14e8812`](https://github.com/Gharib89/crm/commit/14e88127c6dfced606407b59d1dbef8c6d4aab78))


## v1.120.5 (2026-11-13)

### Bug Fixes

- **skill**: Carry completed_steps for SLA and app writes into troubleshooting, restore the bare-crm
  note ([#1268](https://github.com/Gharib89/crm/pull/1268),
  [`73069ac`](https://github.com/Gharib89/crm/commit/73069ac2972d5c6d7d420a9ce3c53b90778fc68f))

- **skill**: Correct the crm router on auth scope, describe, on-prem solution import, partial-write
  exits and scaffold ([#1268](https://github.com/Gharib89/crm/pull/1268),
  [`73069ac`](https://github.com/Gharib89/crm/commit/73069ac2972d5c6d7d420a9ce3c53b90778fc68f))

- **skill**: Scope the MFA exclusion to the username/password schemes
  ([#1268](https://github.com/Gharib89/crm/pull/1268),
  [`73069ac`](https://github.com/Gharib89/crm/commit/73069ac2972d5c6d7d420a9ce3c53b90778fc68f))

- **skill**: Troubleshooting failure meta also carries case-specific keys
  ([#1268](https://github.com/Gharib89/crm/pull/1268),
  [`73069ac`](https://github.com/Gharib89/crm/commit/73069ac2972d5c6d7d420a9ce3c53b90778fc68f))


## v1.120.4 (2026-11-13)

### Bug Fixes

- **docs**: Credit self-containment and caps to the lint gate test, not test_skill_bundle
  ([#1266](https://github.com/Gharib89/crm/pull/1266),
  [`9efbf47`](https://github.com/Gharib89/crm/commit/9efbf47bed0a4f2497fd317e7daa86c3a6d4e9f1))

- **skill-lint**: Count reference bytes with LF line endings
  ([#1266](https://github.com/Gharib89/crm/pull/1266),
  [`9efbf47`](https://github.com/Gharib89/crm/commit/9efbf47bed0a4f2497fd317e7daa86c3a6d4e9f1))

### Chores

- **skill-lint**: Byte caps, a status-word check, and a contributing doc that names real tests
  ([#1266](https://github.com/Gharib89/crm/pull/1266),
  [`9efbf47`](https://github.com/Gharib89/crm/commit/9efbf47bed0a4f2497fd317e7daa86c3a6d4e9f1))

- **skill-lint**: Cap migration references by bytes too
  ([#1266](https://github.com/Gharib89/crm/pull/1266),
  [`9efbf47`](https://github.com/Gharib89/crm/commit/9efbf47bed0a4f2497fd317e7daa86c3a6d4e9f1))


## v1.120.3 (2026-11-13)

### Bug Fixes

- **migration-skill**: Checkable Done-when criteria, loop verbs, load line and a cloud-first eval
  task ([#1265](https://github.com/Gharib89/crm/pull/1265),
  [`7e527ec`](https://github.com/Gharib89/crm/commit/7e527ec901c72483e4aadbe50780495430ab712b))

- **migration-skill**: Point step 4 at remediation.md, name the question outcome in step 3, drop a
  test that could not go red ([#1265](https://github.com/Gharib89/crm/pull/1265),
  [`7e527ec`](https://github.com/Gharib89/crm/commit/7e527ec901c72483e4aadbe50780495430ab712b))

- **migration-skill**: Stop the eval schema example giving away diff_count
  ([#1265](https://github.com/Gharib89/crm/pull/1265),
  [`7e527ec`](https://github.com/Gharib89/crm/commit/7e527ec901c72483e4aadbe50780495430ab712b))


## v1.120.2 (2026-11-13)

### Bug Fixes

- **skill**: Correct the alternate-key row, phantom apply command, bare pointers and apps-sitemap
  help bullets ([#1263](https://github.com/Gharib89/crm/pull/1263),
  [`9799fbb`](https://github.com/Gharib89/crm/commit/9799fbb9e0cf084c1063087db2d5977032db419b))

- **skill**: Say meta.alternate_keys is a --json field
  ([#1263](https://github.com/Gharib89/crm/pull/1263),
  [`9799fbb`](https://github.com/Gharib89/crm/commit/9799fbb9e0cf084c1063087db2d5977032db419b))

### Chores

- **settings**: Commit permission deny rules for .env files
  ([#1254](https://github.com/Gharib89/crm/pull/1254),
  [`1ae5206`](https://github.com/Gharib89/crm/commit/1ae5206dc22ddfd6beb0ce0dfad8331bf994f2e5))

- **settings**: Fix deny-rule wording in CLAUDE.md, note the Bash gap
  ([#1254](https://github.com/Gharib89/crm/pull/1254),
  [`1ae5206`](https://github.com/Gharib89/crm/commit/1ae5206dc22ddfd6beb0ce0dfad8331bf994f2e5))

### Documentation

- **agents**: Drop the unrequested ruleset deletion date from the Copilot bullet
  ([#1262](https://github.com/Gharib89/crm/pull/1262),
  [`acd1116`](https://github.com/Gharib89/crm/commit/acd1116659a8413546dc4b138d6d5eb29948ef17))

- **agents**: Trim CLAUDE.md and the docs-sync agent to what code and CI do not already say
  ([#1262](https://github.com/Gharib89/crm/pull/1262),
  [`acd1116`](https://github.com/Gharib89/crm/commit/acd1116659a8413546dc4b138d6d5eb29948ef17))


## v1.120.1 (2026-11-12)

### Bug Fixes

- **inventory**: Detect comment nodes between tokens and using-static property reads
  ([#1248](https://github.com/Gharib89/crm/pull/1248),
  [`2bc9518`](https://github.com/Gharib89/crm/commit/2bc9518bde15f9ff6cc8f464094f1bc89351d54b))

- **inventory**: Possessive gap token, skip initializer members, share static attribution
  ([#1248](https://github.com/Gharib89/crm/pull/1248),
  [`2bc9518`](https://github.com/Gharib89/crm/commit/2bc9518bde15f9ff6cc8f464094f1bc89351d54b))

### Chores

- **skills**: Refresh derived skills ([#1239](https://github.com/Gharib89/crm/pull/1239),
  [`0dd79fe`](https://github.com/Gharib89/crm/commit/0dd79fedc80599c5940766514c75580d654a4eae))

### Documentation

- **ship-profile**: Drop the reviewer-config claim, scope the pointer to every PR
  ([#1244](https://github.com/Gharib89/crm/pull/1244),
  [`454388e`](https://github.com/Gharib89/crm/commit/454388e96631cbe61f5d32fa8b833452fa1c23f9))

- **ship-profile**: Give the criterion map a stable home
  ([#1244](https://github.com/Gharib89/crm/pull/1244),
  [`454388e`](https://github.com/Gharib89/crm/commit/454388e96631cbe61f5d32fa8b833452fa1c23f9))

- **ship-profile**: Point the profile at the checks instead of restating them
  ([#1244](https://github.com/Gharib89/crm/pull/1244),
  [`454388e`](https://github.com/Gharib89/crm/commit/454388e96631cbe61f5d32fa8b833452fa1c23f9))

- **ship-profile**: Probe doc claims, map criteria to assertions, check scope and README rows
  ([#1244](https://github.com/Gharib89/crm/pull/1244),
  [`454388e`](https://github.com/Gharib89/crm/commit/454388e96631cbe61f5d32fa8b833452fa1c23f9))

- **standards**: Add four retro review rules ([#1245](https://github.com/Gharib89/crm/pull/1245),
  [`0f290e0`](https://github.com/Gharib89/crm/commit/0f290e05d018f8b3fb17c47cbc06ed291d53bfdd))

- **standards**: Add four retro review rules to coding standards and copilot instructions
  ([#1245](https://github.com/Gharib89/crm/pull/1245),
  [`0f290e0`](https://github.com/Gharib89/crm/commit/0f290e05d018f8b3fb17c47cbc06ed291d53bfdd))

- **standards**: Mirror stale-comment rule and scope on-prem caps to usage reads
  ([#1245](https://github.com/Gharib89/crm/pull/1245),
  [`0f290e0`](https://github.com/Gharib89/crm/commit/0f290e05d018f8b3fb17c47cbc06ed291d53bfdd))

### Testing

- **inventory**: Narrow the rule detection type in the gap-token helper
  ([#1248](https://github.com/Gharib89/crm/pull/1248),
  [`2bc9518`](https://github.com/Gharib89/crm/commit/2bc9518bde15f9ff6cc8f464094f1bc89351d54b))

- **inventory**: Pin that a comment in the chain no longer hides a site from its rule
  ([#1248](https://github.com/Gharib89/crm/pull/1248),
  [`2bc9518`](https://github.com/Gharib89/crm/commit/2bc9518bde15f9ff6cc8f464094f1bc89351d54b))

- **inventory**: Prove the corpus gates red, tighten pyright ignores
  ([#1247](https://github.com/Gharib89/crm/pull/1247),
  [`685e345`](https://github.com/Gharib89/crm/commit/685e345865a5c6fe082a9c49574030551f2c5f51))

- **inventory**: Size the slash-run test so the old pattern fails in seconds
  ([#1248](https://github.com/Gharib89/crm/pull/1248),
  [`2bc9518`](https://github.com/Gharib89/crm/commit/2bc9518bde15f9ff6cc8f464094f1bc89351d54b))

- **inventory**: Syntax-variant corpus and scope-pass coverage nets
  ([#1247](https://github.com/Gharib89/crm/pull/1247),
  [`685e345`](https://github.com/Gharib89/crm/commit/685e345865a5c6fe082a9c49574030551f2c5f51))

- **inventory**: Syntax-variant corpus for transforms and detectors, scope-pass coverage test
  ([#1247](https://github.com/Gharib89/crm/pull/1247),
  [`685e345`](https://github.com/Gharib89/crm/commit/685e345865a5c6fe082a9c49574030551f2c5f51))

- **inventory**: Type the detection lookup instead of ignoring pyright
  ([#1247](https://github.com/Gharib89/crm/pull/1247),
  [`685e345`](https://github.com/Gharib89/crm/commit/685e345865a5c6fe082a9c49574030551f2c5f51))


## v1.120.0 (2026-11-11)

### Bug Fixes

- **inventory**: Dedupe checker results past the location cap and wrap zip read errors
  ([#1237](https://github.com/Gharib89/crm/pull/1237),
  [`3850fe0`](https://github.com/Gharib89/crm/commit/3850fe00f66d983939199e2ce17a5817cd8c2bb1))

- **inventory**: Pair web-avoid-2011-api with the getServerUrl rule
  ([#1237](https://github.com/Gharib89/crm/pull/1237),
  [`3850fe0`](https://github.com/Gharib89/crm/commit/3850fe00f66d983939199e2ce17a5817cd8c2bb1))

- **inventory**: Satisfy strict pyright in the checker merge
  ([#1237](https://github.com/Gharib89/crm/pull/1237),
  [`3850fe0`](https://github.com/Gharib89/crm/commit/3850fe00f66d983939199e2ce17a5817cd8c2bb1))

### Documentation

- **inventory**: Document assess --checker-report
  ([#1237](https://github.com/Gharib89/crm/pull/1237),
  [`3850fe0`](https://github.com/Gharib89/crm/commit/3850fe00f66d983939199e2ce17a5817cd8c2bb1))

### Features

- **inventory**: Merge a Solution Checker report into assess
  ([#1237](https://github.com/Gharib89/crm/pull/1237),
  [`3850fe0`](https://github.com/Gharib89/crm/commit/3850fe00f66d983939199e2ce17a5817cd8c2bb1))

- **inventory**: Merge Solution Checker results into assess
  ([#1237](https://github.com/Gharib89/crm/pull/1237),
  [`3850fe0`](https://github.com/Gharib89/crm/commit/3850fe00f66d983939199e2ce17a5817cd8c2bb1))


## v1.119.0 (2026-11-11)

### Bug Fixes

- **inventory**: Readiness names how many components pass a failed gate and rejects malformed
  findings fields ([#1236](https://github.com/Gharib89/crm/pull/1236),
  [`6e7a25d`](https://github.com/Gharib89/crm/commit/6e7a25dd64cd67762c03cc8286fb0422b4771594))

- **inventory**: Readiness refuses a usage-filtered file and reads a bare 9 as 9.0
  ([#1236](https://github.com/Gharib89/crm/pull/1236),
  [`6e7a25d`](https://github.com/Gharib89/crm/commit/6e7a25dd64cd67762c03cc8286fb0422b4771594))

- **inventory**: Type the readiness row builder and name the source version
  ([#1236](https://github.com/Gharib89/crm/pull/1236),
  [`6e7a25d`](https://github.com/Gharib89/crm/commit/6e7a25dd64cd67762c03cc8286fb0422b4771594))

### Documentation

- **inventory**: Readiness JSON names source_version
  ([#1236](https://github.com/Gharib89/crm/pull/1236),
  [`6e7a25d`](https://github.com/Gharib89/crm/commit/6e7a25dd64cd67762c03cc8286fb0422b4771594))

### Features

- **inventory**: Readiness checklist from API-visible gates
  ([#1236](https://github.com/Gharib89/crm/pull/1236),
  [`6e7a25d`](https://github.com/Gharib89/crm/commit/6e7a25dd64cd67762c03cc8286fb0422b4771594))


## v1.118.0 (2026-11-11)

### Bug Fixes

- **inventory**: Clearer host_pattern rule error, accurate test name
  ([#1235](https://github.com/Gharib89/crm/pull/1235),
  [`348903a`](https://github.com/Gharib89/crm/commit/348903a1afcd4b20fc44fe0759d9753ade307ec7))

- **inventory**: Type the host_pattern rule parse and the findings body
  ([#1235](https://github.com/Gharib89/crm/pull/1235),
  [`348903a`](https://github.com/Gharib89/crm/commit/348903a1afcd4b20fc44fe0759d9753ade307ec7))

### Features

- **inventory**: Assess flags text that names the source org's host
  ([#1235](https://github.com/Gharib89/crm/pull/1235),
  [`348903a`](https://github.com/Gharib89/crm/commit/348903a1afcd4b20fc44fe0759d9753ade307ec7))


## v1.117.0 (2026-11-11)

### Bug Fixes

- **inventory**: A using statement variable hides a type only inside the statement
  ([#1234](https://github.com/Gharib89/crm/pull/1234),
  [`1d20e27`](https://github.com/Gharib89/crm/commit/1d20e272b8d02b22f9cbf5e5523840f772e921bb))

- **inventory**: Plug-in source member names hide a type only in their scope; nameof arguments are
  no use ([#1234](https://github.com/Gharib89/crm/pull/1234),
  [`1d20e27`](https://github.com/Gharib89/crm/commit/1d20e272b8d02b22f9cbf5e5523840f772e921bb))

- **inventory**: Plug-in source rules skip shadowed names, nameof and child namespaces; one unknown
  per bad file ([#1234](https://github.com/Gharib89/crm/pull/1234),
  [`1d20e27`](https://github.com/Gharib89/crm/commit/1d20e272b8d02b22f9cbf5e5523840f772e921bb))

- **inventory**: Plug-in source scan covers static members under using static and target-typed new
  ([#1234](https://github.com/Gharib89/crm/pull/1234),
  [`1d20e27`](https://github.com/Gharib89/crm/commit/1d20e272b8d02b22f9cbf5e5523840f772e921bb))

- **inventory**: Plug-in source scan tracks pattern, out, catch, foreach and lambda bindings and
  nullable target-typed new ([#1234](https://github.com/Gharib89/crm/pull/1234),
  [`1d20e27`](https://github.com/Gharib89/crm/commit/1d20e272b8d02b22f9cbf5e5523840f772e921bb))

### Documentation

- **inventory**: An unreadable plug-in source file is one unknown with no rule
  ([#1234](https://github.com/Gharib89/crm/pull/1234),
  [`1d20e27`](https://github.com/Gharib89/crm/commit/1d20e272b8d02b22f9cbf5e5523840f772e921bb))

### Features

- **inventory**: Assess flags SQL, file system and registry use in plug-in source for the online
  target ([#1234](https://github.com/Gharib89/crm/pull/1234),
  [`1d20e27`](https://github.com/Gharib89/crm/commit/1d20e272b8d02b22f9cbf5e5523840f772e921bb))


## v1.116.0 (2026-11-11)

### Bug Fixes

- **inventory**: A report with no recorded custom flag is unknown for the SQL rule
  ([#1233](https://github.com/Gharib89/crm/pull/1233),
  [`2f58bc3`](https://github.com/Gharib89/crm/commit/2f58bc3e5b846d8066852302fc3a56e7efce4139))

- **inventory**: A report with no recorded type is unknown for the SQL rule
  ([#1233](https://github.com/Gharib89/crm/pull/1233),
  [`2f58bc3`](https://github.com/Gharib89/crm/commit/2f58bc3e5b846d8066852302fc3a56e7efce4139))

- **inventory**: Judge a report's type before its custom flag in the SQL rule
  ([#1233](https://github.com/Gharib89/crm/pull/1233),
  [`2f58bc3`](https://github.com/Gharib89/crm/commit/2f58bc3e5b846d8066852302fc3a56e7efce4139))

### Documentation

- **migration-skill**: State an unknown report provider positively
  ([#1233](https://github.com/Gharib89/crm/pull/1233),
  [`2f58bc3`](https://github.com/Gharib89/crm/commit/2f58bc3e5b846d8066852302fc3a56e7efce4139))

### Features

- **inventory**: Assess flags custom SQL-based reports as blockers for the online target
  ([#1233](https://github.com/Gharib89/crm/pull/1233),
  [`2f58bc3`](https://github.com/Gharib89/crm/commit/2f58bc3e5b846d8066852302fc3a56e7efce4139))


## v1.115.0 (2026-11-11)

### Chores

- **ship**: Claude Code primary reviewer, Codex 1-round fallback
  ([#1231](https://github.com/Gharib89/crm/pull/1231),
  [`e56e7c1`](https://github.com/Gharib89/crm/commit/e56e7c1d1d019562e1a52061d136d8c1f7939712))

- **ship**: Make Claude Code the primary reviewer and Codex its 1-round fallback
  ([#1231](https://github.com/Gharib89/crm/pull/1231),
  [`e56e7c1`](https://github.com/Gharib89/crm/commit/e56e7c1d1d019562e1a52061d136d8c1f7939712))

- **ship**: Merge-gate skill follows the new reviewer order
  ([#1231](https://github.com/Gharib89/crm/pull/1231),
  [`e56e7c1`](https://github.com/Gharib89/crm/commit/e56e7c1d1d019562e1a52061d136d8c1f7939712))

### Documentation

- **inventory**: Document the classic workflow XAML rules and migration-assess
  ([#1232](https://github.com/Gharib89/crm/pull/1232),
  [`2262ba1`](https://github.com/Gharib89/crm/commit/2262ba1e935c1a57fbb768103a739f180aeb70a4))

### Features

- **inventory**: Assess flags classic workflow wait conditions and custom activities from stored
  XAML ([#1232](https://github.com/Gharib89/crm/pull/1232),
  [`2262ba1`](https://github.com/Gharib89/crm/commit/2262ba1e935c1a57fbb768103a739f180aeb70a4))

### Testing

- **inventory**: Narrow evidence types in the remaining xaml tests
  ([#1232](https://github.com/Gharib89/crm/pull/1232),
  [`2262ba1`](https://github.com/Gharib89/crm/commit/2262ba1e935c1a57fbb768103a739f180aeb70a4))

- **inventory**: Narrow rule and evidence types in the xaml tests
  ([#1232](https://github.com/Gharib89/crm/pull/1232),
  [`2262ba1`](https://github.com/Gharib89/crm/commit/2262ba1e935c1a57fbb768103a739f180aeb70a4))

- **inventory**: Tidy the xaml rule tests after self-review
  ([#1232](https://github.com/Gharib89/crm/pull/1232),
  [`2262ba1`](https://github.com/Gharib89/crm/commit/2262ba1e935c1a57fbb768103a739f180aeb70a4))


## v1.114.0 (2026-11-11)

### Bug Fixes

- **inventory**: Check-applied refuses a ledger entry that is not an object or has a non-string
  repo_path ([#1230](https://github.com/Gharib89/crm/pull/1230),
  [`32243bc`](https://github.com/Gharib89/crm/commit/32243bcd0187771c5af4eb0863f9c2e9d469961a))

- **inventory**: Check-applied rejects malformed entries and escaping paths, skill steps corrected
  ([#1230](https://github.com/Gharib89/crm/pull/1230),
  [`32243bc`](https://github.com/Gharib89/crm/commit/32243bcd0187771c5af4eb0863f9c2e9d469961a))

### Documentation

- **inventory**: Run git apply inside the repo, reword the publish note
  ([#1230](https://github.com/Gharib89/crm/pull/1230),
  [`32243bc`](https://github.com/Gharib89/crm/commit/32243bcd0187771c5af4eb0863f9c2e9d469961a))

### Features

- **inventory**: Check-applied verb and a command spine for the conversion loop
  ([#1230](https://github.com/Gharib89/crm/pull/1230),
  [`32243bc`](https://github.com/Gharib89/crm/commit/32243bcd0187771c5af4eb0863f9c2e9d469961a))


## v1.113.0 (2026-11-11)

### Bug Fixes

- **inventory**: A stock report dropped unread raises no gap for a kept report of the same name
  ([#1228](https://github.com/Gharib89/crm/pull/1228),
  [`268b035`](https://github.com/Gharib89/crm/commit/268b035f38502e3f94109b9fd10fc41e211252ac))

- **inventory**: Align the report schema wording and drop a repeated condition
  ([#1228](https://github.com/Gharib89/crm/pull/1228),
  [`268b035`](https://github.com/Gharib89/crm/commit/268b035f38502e3f94109b9fd10fc41e211252ac))

### Features

- **inventory**: Extract records each report as a report kind with its data provider
  ([#1228](https://github.com/Gharib89/crm/pull/1228),
  [`268b035`](https://github.com/Gharib89/crm/commit/268b035f38502e3f94109b9fd10fc41e211252ac))

- **inventory**: Extract records each report as a report kind with its data provider (#1205)
  ([#1228](https://github.com/Gharib89/crm/pull/1228),
  [`268b035`](https://github.com/Gharib89/crm/commit/268b035f38502e3f94109b9fd10fc41e211252ac))

### Testing

- **inventory**: Use an https URL in the malformed-script fixture (CodeQL alert 17)
  ([#1229](https://github.com/Gharib89/crm/pull/1229),
  [`4579140`](https://github.com/Gharib89/crm/commit/45791407a38eb6f3e6b1c63aa785b14a20a0c44a))


## v1.112.11 (2026-11-11)

### Bug Fixes

- **inventory**: Convert records 2011 SOAP endpoint sites for review and amends ADR 0034
  ([#1227](https://github.com/Gharib89/crm/pull/1227),
  [`1960dc8`](https://github.com/Gharib89/crm/commit/1960dc804a973d63f46b3afd4fa0017b4b41e8d2))

- **inventory**: Count a string inside a template substitution once
  ([#1227](https://github.com/Gharib89/crm/pull/1227),
  [`1960dc8`](https://github.com/Gharib89/crm/commit/1960dc804a973d63f46b3afd4fa0017b4b41e8d2))

- **inventory**: Narrow the rule detection type in the SOAP pattern test
  ([#1227](https://github.com/Gharib89/crm/pull/1227),
  [`1960dc8`](https://github.com/Gharib89/crm/commit/1960dc804a973d63f46b3afd4fa0017b4b41e8d2))

- **inventory**: Pin the SOAP pattern, bytes and same-line cases; clarify the skill row
  ([#1227](https://github.com/Gharib89/crm/pull/1227),
  [`1960dc8`](https://github.com/Gharib89/crm/commit/1960dc804a973d63f46b3afd4fa0017b4b41e8d2))


## v1.112.10 (2026-11-11)

### Bug Fixes

- **migration-skill**: Arrival checklist for a cloud org after a database upgrade
  ([#1226](https://github.com/Gharib89/crm/pull/1226),
  [`8f64993`](https://github.com/Gharib89/crm/commit/8f6499382694bd1b8fee7d3ebb1a96d5d1e12268))

- **migration-skill**: Correct the appointment-method value in the mailbox read
  ([#1226](https://github.com/Gharib89/crm/pull/1226),
  [`8f64993`](https://github.com/Gharib89/crm/commit/8f6499382694bd1b8fee7d3ebb1a96d5d1e12268))

### Chores

- Ignoring inventory folder and adding uv lock
  ([`9627174`](https://github.com/Gharib89/crm/commit/9627174660c2c9259444aeadae601c6f31effd59))


## v1.112.9 (2026-11-11)

### Bug Fixes

- **inventory**: A blocker or deprecated process finding forms a work package
  ([#1225](https://github.com/Gharib89/crm/pull/1225),
  [`3399642`](https://github.com/Gharib89/crm/commit/339964268a8350b06253beaf0b3daa2cb795632f))

- **inventory**: Compare the packaged-process test against a same-findings baseline
  ([#1225](https://github.com/Gharib89/crm/pull/1225),
  [`3399642`](https://github.com/Gharib89/crm/commit/339964268a8350b06253beaf0b3daa2cb795632f))

- **inventory**: Cover a finding on an already packaged process and the module docstring
  ([#1225](https://github.com/Gharib89/crm/pull/1225),
  [`3399642`](https://github.com/Gharib89/crm/commit/339964268a8350b06253beaf0b3daa2cb795632f))

- **inventory**: Name the forcing classes and tighten the process-package tests
  ([#1225](https://github.com/Gharib89/crm/pull/1225),
  [`3399642`](https://github.com/Gharib89/crm/commit/339964268a8350b06253beaf0b3daa2cb795632f))

### Documentation

- **migration-skill**: Reword the process_trigger verification paragraph
  ([#1225](https://github.com/Gharib89/crm/pull/1225),
  [`3399642`](https://github.com/Gharib89/crm/commit/339964268a8350b06253beaf0b3daa2cb795632f))


## v1.112.8 (2026-11-11)

### Bug Fixes

- **inventory**: Count the ribbon table read as a progress stage
  ([#1224](https://github.com/Gharib89/crm/pull/1224),
  [`17d2184`](https://github.com/Gharib89/crm/commit/17d2184c749631f8ded455067c1c6a7f893a496d))

- **inventory**: Read the org-wide ribbon diffs from the ribbon tables on Dataverse online
  ([#1224](https://github.com/Gharib89/crm/pull/1224),
  [`17d2184`](https://github.com/Gharib89/crm/commit/17d2184c749631f8ded455067c1c6a7f893a496d))

- **inventory**: Sync the manifest reference and trim the ribbon table select
  ([#1224](https://github.com/Gharib89/crm/pull/1224),
  [`17d2184`](https://github.com/Gharib89/crm/commit/17d2184c749631f8ded455067c1c6a7f893a496d))

### Documentation

- **inventory**: Ribbon diffs read from the ribbon tables on Dataverse online
  ([#1224](https://github.com/Gharib89/crm/pull/1224),
  [`17d2184`](https://github.com/Gharib89/crm/commit/17d2184c749631f8ded455067c1c6a7f893a496d))


## v1.112.7 (2026-11-11)

### Bug Fixes

- **inventory**: Convert rewrites getServerUrl to getClientUrl
  ([#1223](https://github.com/Gharib89/crm/pull/1223),
  [`e82d980`](https://github.com/Gharib89/crm/commit/e82d980b63c491d8a4d436fd72e15f58c1e41661))

- **inventory**: Join the server-url owner to a global-context group
  ([#1223](https://github.com/Gharib89/crm/pull/1223),
  [`e82d980`](https://github.com/Gharib89/crm/commit/e82d980b63c491d8a4d436fd72e15f58c1e41661))

### Testing

- **inventory**: Cover parent.Xrm, bound GetGlobalContext and spaced Xrm for getServerUrl
  ([#1223](https://github.com/Gharib89/crm/pull/1223),
  [`e82d980`](https://github.com/Gharib89/crm/commit/e82d980b63c491d8a4d436fd72e15f58c1e41661))

- **inventory**: The owner join adds the server-url whole-file entry for an HTML page
  ([#1223](https://github.com/Gharib89/crm/pull/1223),
  [`e82d980`](https://github.com/Gharib89/crm/commit/e82d980b63c491d8a4d436fd72e15f58c1e41661))


## v1.112.6 (2026-11-11)

### Bug Fixes

- **migration-skill**: Cloud-first route and a handover page for hops run by another team
  ([#1222](https://github.com/Gharib89/crm/pull/1222),
  [`d925ee2`](https://github.com/Gharib89/crm/commit/d925ee2a580a3706601c17fd503f8da7db84158f))

### Documentation

- How-to step 7 matches the skill ([#1222](https://github.com/Gharib89/crm/pull/1222),
  [`d925ee2`](https://github.com/Gharib89/crm/commit/d925ee2a580a3706601c17fd503f8da7db84158f))

- **migration-skill**: Align handover wording, drop unquoted-phrase quote
  ([#1222](https://github.com/Gharib89/crm/pull/1222),
  [`d925ee2`](https://github.com/Gharib89/crm/commit/d925ee2a580a3706601c17fd503f8da7db84158f))

- **migration-skill**: Cloud-first route and a handover page for hops run by another team
  ([#1222](https://github.com/Gharib89/crm/pull/1222),
  [`d925ee2`](https://github.com/Gharib89/crm/commit/d925ee2a580a3706601c17fd503f8da7db84158f))

- **migration-skill**: Cloud-first route keeps map-source and patch steps
  ([#1222](https://github.com/Gharib89/crm/pull/1222),
  [`d925ee2`](https://github.com/Gharib89/crm/commit/d925ee2a580a3706601c17fd503f8da7db84158f))

- **migration-skill**: Give map-source its own step in the cloud-first route
  ([#1222](https://github.com/Gharib89/crm/pull/1222),
  [`d925ee2`](https://github.com/Gharib89/crm/commit/d925ee2a580a3706601c17fd503f8da7db84158f))

- **migration-skill**: How-to route maps source, forms row states both answers
  ([#1222](https://github.com/Gharib89/crm/pull/1222),
  [`d925ee2`](https://github.com/Gharib89/crm/commit/d925ee2a580a3706601c17fd503f8da7db84158f))


## v1.112.5 (2026-11-11)

### Bug Fixes

- **inventory**: Extract records a form's activation state
  ([#1220](https://github.com/Gharib89/crm/pull/1220),
  [`78300b7`](https://github.com/Gharib89/crm/commit/78300b7129bcd1363312888b2f4afb9b294d376f))

### Documentation

- **inventory**: Lead with the form-activation hazard and say where to read it
  ([#1220](https://github.com/Gharib89/crm/pull/1220),
  [`78300b7`](https://github.com/Gharib89/crm/commit/78300b7129bcd1363312888b2f4afb9b294d376f))

- **inventory**: Say what an inactive form means after the 2013 upgrade
  ([#1220](https://github.com/Gharib89/crm/pull/1220),
  [`78300b7`](https://github.com/Gharib89/crm/commit/78300b7129bcd1363312888b2f4afb9b294d376f))

- **migration-skill**: Diff table names a form activation change
  ([#1220](https://github.com/Gharib89/crm/pull/1220),
  [`78300b7`](https://github.com/Gharib89/crm/commit/78300b7129bcd1363312888b2f4afb9b294d376f))


## v1.112.4 (2026-11-11)

### Bug Fixes

- **inventory**: Drop ten leftover no-op expressions
  ([#1218](https://github.com/Gharib89/crm/pull/1218),
  [`9e8fe9e`](https://github.com/Gharib89/crm/commit/9e8fe9ee3e1767b2ea1e303d54afaef9db48b4d0))

- **inventory**: Every JavaScript transform pins its unproven sites to a column
  ([#1218](https://github.com/Gharib89/crm/pull/1218),
  [`9e8fe9e`](https://github.com/Gharib89/crm/commit/9e8fe9ee3e1767b2ea1e303d54afaef9db48b4d0))

- **inventory**: Manual-review entries carry snippet, replacement and return use
  ([#1218](https://github.com/Gharib89/crm/pull/1218),
  [`9e8fe9e`](https://github.com/Gharib89/crm/commit/9e8fe9ee3e1767b2ea1e303d54afaef9db48b4d0))

- **inventory**: Pin a snippet to the call site's column and tighten the field types
  ([#1218](https://github.com/Gharib89/crm/pull/1218),
  [`9e8fe9e`](https://github.com/Gharib89/crm/commit/9e8fe9ee3e1767b2ea1e303d54afaef9db48b4d0))

- **inventory**: Read each snippet from the text its step planned on, and fall back to the line
  ([#1218](https://github.com/Gharib89/crm/pull/1218),
  [`9e8fe9e`](https://github.com/Gharib89/crm/commit/9e8fe9ee3e1767b2ea1e303d54afaef9db48b4d0))

### Documentation

- **inventory**: Document the manual-review snippet, replacement and return_use fields
  ([#1218](https://github.com/Gharib89/crm/pull/1218),
  [`9e8fe9e`](https://github.com/Gharib89/crm/commit/9e8fe9ee3e1767b2ea1e303d54afaef9db48b4d0))


## v1.112.3 (2026-11-11)

### Bug Fixes

- **security**: Cover create-role CLI refusal, skill cross-group note, keep guard live in e2e
  ([#1219](https://github.com/Gharib89/crm/pull/1219),
  [`7725266`](https://github.com/Gharib89/crm/commit/7725266be72b683ed0870992b56da45c003e963d))

- **security**: Exempt DELETE from the managed-solution guard, test create-entity and apply
  ([#1219](https://github.com/Gharib89/crm/pull/1219),
  [`7725266`](https://github.com/Gharib89/crm/commit/7725266be72b683ed0870992b56da45c003e963d))

- **security**: Refuse a managed --solution target before any write is sent
  ([#1219](https://github.com/Gharib89/crm/pull/1219),
  [`7725266`](https://github.com/Gharib89/crm/commit/7725266be72b683ed0870992b56da45c003e963d))

- **security**: Type the managed-guard test fixture for strict pyright
  ([#1219](https://github.com/Gharib89/crm/pull/1219),
  [`7725266`](https://github.com/Gharib89/crm/commit/7725266be72b683ed0870992b56da45c003e963d))


## v1.112.2 (2026-11-11)

### Bug Fixes

- **inventory**: Assess flags classic dialogs as deprecated
  ([#1216](https://github.com/Gharib89/crm/pull/1216),
  [`96729f6`](https://github.com/Gharib89/crm/commit/96729f6096d41ffd09bb882c03da3d562e634506))

### Documentation

- **inventory**: Cover process-dialog in the shipped skill and the field-evidence contract
  ([#1216](https://github.com/Gharib89/crm/pull/1216),
  [`96729f6`](https://github.com/Gharib89/crm/commit/96729f6096d41ffd09bb882c03da3d562e634506))

- **inventory**: List classic dialogs in the rule table intro
  ([#1216](https://github.com/Gharib89/crm/pull/1216),
  [`96729f6`](https://github.com/Gharib89/crm/commit/96729f6096d41ffd09bb882c03da3d562e634506))

### Testing

- **inventory**: Pin the dialog fix prose against a negated sentence
  ([#1216](https://github.com/Gharib89/crm/pull/1216),
  [`96729f6`](https://github.com/Gharib89/crm/commit/96729f6096d41ffd09bb882c03da3d562e634506))


## v1.112.1 (2026-11-11)

### Bug Fixes

- **report**: Crm report get shows the data provider of a report's RDL
  ([#1217](https://github.com/Gharib89/crm/pull/1217),
  [`724b294`](https://github.com/Gharib89/crm/commit/724b2945443ebd2be6969b76e304a35cb3d4a31c))

### Documentation

- **out-of-scope**: Record the 2011 business-data path and legacy claims auth rejections
  ([`6ce36c0`](https://github.com/Gharib89/crm/commit/6ce36c0e8c73cc1434576d56b4a72afdf66f9438))

- **readme**: Report row names the get data_provider
  ([#1217](https://github.com/Gharib89/crm/pull/1217),
  [`724b294`](https://github.com/Gharib89/crm/commit/724b2945443ebd2be6969b76e304a35cb3d4a31c))

- **skill**: Shorten the report get provider note
  ([#1217](https://github.com/Gharib89/crm/pull/1217),
  [`724b294`](https://github.com/Gharib89/crm/commit/724b2945443ebd2be6969b76e304a35cb3d4a31c))

### Testing

- **report**: Cover a BOM-prefixed RDL ([#1217](https://github.com/Gharib89/crm/pull/1217),
  [`724b294`](https://github.com/Gharib89/crm/commit/724b2945443ebd2be6969b76e304a35cb3d4a31c))


## v1.112.0 (2026-11-10)

### Bug Fixes

- **inventory**: Flag help and migration skill name the ribbon adapter
  ([#1188](https://github.com/Gharib89/crm/pull/1188),
  [`9b06b8b`](https://github.com/Gharib89/crm/commit/9b06b8bb4a978abc91be2ea7ed55625948e166a9))

### Documentation

- **inventory**: README names the ribbon adapter action
  ([#1188](https://github.com/Gharib89/crm/pull/1188),
  [`9b06b8b`](https://github.com/Gharib89/crm/commit/9b06b8bb4a978abc91be2ea7ed55625948e166a9))

### Features

- **inventory**: Convert registers the OData v2 adapter on ribbon commands
  ([#1188](https://github.com/Gharib89/crm/pull/1188),
  [`9b06b8b`](https://github.com/Gharib89/crm/commit/9b06b8bb4a978abc91be2ea7ed55625948e166a9))


## v1.111.0 (2026-11-09)

### Bug Fixes

- **inventory**: Cover near-miss script tags and an unreadable page library
  ([#1187](https://github.com/Gharib89/crm/pull/1187),
  [`05dc706`](https://github.com/Gharib89/crm/commit/05dc7068fa16acd455732d254b25a4e970d11986))

- **inventory**: Guard an inline rewrite when the findings hold no page-rule hit
  ([#1187](https://github.com/Gharib89/crm/pull/1187),
  [`05dc706`](https://github.com/Gharib89/crm/commit/05dc7068fa16acd455732d254b25a4e970d11986))

- **inventory**: Name the real evidence key of the page rule in the migration skill
  ([#1187](https://github.com/Gharib89/crm/pull/1187),
  [`05dc706`](https://github.com/Gharib89/crm/commit/05dc7068fa16acd455732d254b25a4e970d11986))

### Features

- **inventory**: Convert registers the OData v2 adapter on HTML web resources
  ([#1187](https://github.com/Gharib89/crm/pull/1187),
  [`05dc706`](https://github.com/Gharib89/crm/commit/05dc7068fa16acd455732d254b25a4e970d11986))

### Refactoring

- **inventory**: Name the page registration trigger and the guard test plainly
  ([#1187](https://github.com/Gharib89/crm/pull/1187),
  [`05dc706`](https://github.com/Gharib89/crm/commit/05dc7068fa16acd455732d254b25a4e970d11986))


## v1.110.2 (2026-11-09)

### Bug Fixes

- **inventory**: Record entity_set_name in the v9 extract
  ([#1184](https://github.com/Gharib89/crm/pull/1184),
  [`32d8d47`](https://github.com/Gharib89/crm/commit/32d8d474e25ca3e3b46f9f5cff14e5622edc16d9))

- **inventory**: Record entity_set_name in the v9 extract so convert resolves OData v2 sites
  ([#1184](https://github.com/Gharib89/crm/pull/1184),
  [`32d8d47`](https://github.com/Gharib89/crm/commit/32d8d474e25ca3e3b46f9f5cff14e5622edc16d9))

- **inventory**: Type the entity listing test's stub backend
  ([#1184](https://github.com/Gharib89/crm/pull/1184),
  [`32d8d47`](https://github.com/Gharib89/crm/commit/32d8d474e25ca3e3b46f9f5cff14e5622edc16d9))

### Documentation

- **inventory**: The v9 extract records entity_set_name
  ([#1184](https://github.com/Gharib89/crm/pull/1184),
  [`32d8d47`](https://github.com/Gharib89/crm/commit/32d8d474e25ca3e3b46f9f5cff14e5622edc16d9))


## v1.110.1 (2026-11-09)

### Bug Fixes

- **inventory**: Assess flags plug-in projects below 4.6.2 or with SDK 5.0 references
  ([#1185](https://github.com/Gharib89/crm/pull/1185),
  [`7941547`](https://github.com/Gharib89/crm/commit/794154726ebb657fc1605c651dd92068e82b0e8c))

- **inventory**: Document that an absent framework version is one match with no location
  ([#1185](https://github.com/Gharib89/crm/pull/1185),
  [`7941547`](https://github.com/Gharib89/crm/commit/794154726ebb657fc1605c651dd92068e82b0e8c))

- **inventory**: Locate plug-in project sites outside comments, share the floor check
  ([#1185](https://github.com/Gharib89/crm/pull/1185),
  [`7941547`](https://github.com/Gharib89/crm/commit/794154726ebb657fc1605c651dd92068e82b0e8c))

- **inventory**: Treat an empty TargetFrameworkVersion as absent, as convert did
  ([#1185](https://github.com/Gharib89/crm/pull/1185),
  [`7941547`](https://github.com/Gharib89/crm/commit/794154726ebb657fc1605c651dd92068e82b0e8c))


## v1.110.0 (2026-11-09)

### Documentation

- **inventory**: Document convert --adapter-resource and the form library rule
  ([#1186](https://github.com/Gharib89/crm/pull/1186),
  [`d465561`](https://github.com/Gharib89/crm/commit/d465561448db29bee360dfef9b19cb026897e8bb))

### Features

- **inventory**: Convert lists the OData v2 adapter in forms
  ([#1186](https://github.com/Gharib89/crm/pull/1186),
  [`d465561`](https://github.com/Gharib89/crm/commit/d465561448db29bee360dfef9b19cb026897e8bb))

- **inventory**: Convert lists the OData v2 adapter in forms (#1180)
  ([#1186](https://github.com/Gharib89/crm/pull/1186),
  [`d465561`](https://github.com/Gharib89/crm/commit/d465561448db29bee360dfef9b19cb026897e8bb))

### Testing

- **inventory**: Cover awkward library markup and adapter name escaping
  ([#1186](https://github.com/Gharib89/crm/pull/1186),
  [`d465561`](https://github.com/Gharib89/crm/commit/d465561448db29bee360dfef9b19cb026897e8bb))


## v1.109.5 (2026-11-09)

### Bug Fixes

- **solution**: Apply-upgrade waits after a read timeout instead of failing while the promote runs
  ([#1183](https://github.com/Gharib89/crm/pull/1183),
  [`6e3011b`](https://github.com/Gharib89/crm/commit/6e3011bf07bb0c784faa0c333db04fa20e785255))

### Documentation

- **solution**: Document the apply-upgrade promote wait and PromoteStillRunning
  ([#1183](https://github.com/Gharib89/crm/pull/1183),
  [`6e3011b`](https://github.com/Gharib89/crm/commit/6e3011bf07bb0c784faa0c333db04fa20e785255))


## v1.109.4 (2026-11-09)

### Bug Fixes

- **inventory**: Record an attribute's format only for the types that define one
  ([#1165](https://github.com/Gharib89/crm/pull/1165),
  [`9a9fb0e`](https://github.com/Gharib89/crm/commit/9a9fb0eebd321d93529b0f99ba104b0f9dcf09d2))

- **inventory**: Record attribute type facets on both metadata readers
  ([#1165](https://github.com/Gharib89/crm/pull/1165),
  [`9a9fb0e`](https://github.com/Gharib89/crm/commit/9a9fb0eebd321d93529b0f99ba104b0f9dcf09d2))

- **inventory**: Record each facet only for the types the brief lists
  ([#1165](https://github.com/Gharib89/crm/pull/1165),
  [`9a9fb0e`](https://github.com/Gharib89/crm/commit/9a9fb0eebd321d93529b0f99ba104b0f9dcf09d2))

### Documentation

- **inventory**: Name each facet's types in the schema and legacy page
  ([#1165](https://github.com/Gharib89/crm/pull/1165),
  [`9a9fb0e`](https://github.com/Gharib89/crm/commit/9a9fb0eebd321d93529b0f99ba104b0f9dcf09d2))

- **inventory**: Name the types of format and default_value in the schema
  ([#1165](https://github.com/Gharib89/crm/pull/1165),
  [`9a9fb0e`](https://github.com/Gharib89/crm/commit/9a9fb0eebd321d93529b0f99ba104b0f9dcf09d2))


## v1.109.3 (2026-11-09)

### Bug Fixes

- **solution**: End the uninstall wait only on a completed failed row; validate --timeout in Click
  ([#1179](https://github.com/Gharib89/crm/pull/1179),
  [`75803c0`](https://github.com/Gharib89/crm/commit/75803c0863ea496df3f47abff6aaf696e31c719a))

- **solution**: Reject a negative uninstall timeout; tidy review nits
  ([#1179](https://github.com/Gharib89/crm/pull/1179),
  [`75803c0`](https://github.com/Gharib89/crm/commit/75803c0863ea496df3f47abff6aaf696e31c719a))

- **solution**: Skip a failed history read mid-wait; fail fast on an unreadable history before the
  DELETE ([#1179](https://github.com/Gharib89/crm/pull/1179),
  [`75803c0`](https://github.com/Gharib89/crm/commit/75803c0863ea496df3f47abff6aaf696e31c719a))

- **solution**: Uninstall waits after a read timeout instead of re-sending the DELETE
  ([#1179](https://github.com/Gharib89/crm/pull/1179),
  [`75803c0`](https://github.com/Gharib89/crm/commit/75803c0863ea496df3f47abff6aaf696e31c719a))

### Testing

- **solution**: Update uninstall tests for the timeout wait and history read
  ([#1179](https://github.com/Gharib89/crm/pull/1179),
  [`75803c0`](https://github.com/Gharib89/crm/commit/75803c0863ea496df3f47abff6aaf696e31c719a))


## v1.109.2 (2026-11-09)

### Bug Fixes

- **inventory**: Extract records a table deleted since the listing as a gap, not a read error
  ([#1177](https://github.com/Gharib89/crm/pull/1177),
  [`6e01d6a`](https://github.com/Gharib89/crm/commit/6e01d6abf51bf2efc840d9d3eb2ddf0aa48a8150))

- **inventory**: Leave the forms and views of a deleted table out too, and prove the matcher refuses
  near misses ([#1177](https://github.com/Gharib89/crm/pull/1177),
  [`6e01d6a`](https://github.com/Gharib89/crm/commit/6e01d6abf51bf2efc840d9d3eb2ddf0aa48a8150))

- **inventory**: Record a table deleted since the listing as a gap on extract (#1159)
  ([#1177](https://github.com/Gharib89/crm/pull/1177),
  [`6e01d6a`](https://github.com/Gharib89/crm/commit/6e01d6abf51bf2efc840d9d3eb2ddf0aa48a8150))

### Documentation

- **inventory**: Describe a table deleted mid-run as a gap in help, how-to and skill
  ([#1177](https://github.com/Gharib89/crm/pull/1177),
  [`6e01d6a`](https://github.com/Gharib89/crm/commit/6e01d6abf51bf2efc840d9d3eb2ddf0aa48a8150))

- **inventory**: Name the forms and views gap of a deleted table in the how-to and skill
  ([#1177](https://github.com/Gharib89/crm/pull/1177),
  [`6e01d6a`](https://github.com/Gharib89/crm/commit/6e01d6abf51bf2efc840d9d3eb2ddf0aa48a8150))

- **inventory**: The forms and views gap is one per kind
  ([#1177](https://github.com/Gharib89/crm/pull/1177),
  [`6e01d6a`](https://github.com/Gharib89/crm/commit/6e01d6abf51bf2efc840d9d3eb2ddf0aa48a8150))


## v1.109.1 (2026-11-09)

### Bug Fixes

- **migration-skill**: Correct environment and control_escaped wording after review
  ([#1176](https://github.com/Gharib89/crm/pull/1176),
  [`b7c12f3`](https://github.com/Gharib89/crm/commit/b7c12f369c5f0cd670755bec9ba743e4e80a6f77))

- **migration-skill**: Record the post-revert green run as an ordinary result
  ([#1176](https://github.com/Gharib89/crm/pull/1176),
  [`b7c12f3`](https://github.com/Gharib89/crm/commit/b7c12f369c5f0cd670755bec9ba743e4e80a6f77))

- **migration-skill**: State evidence location, offline environment and negative-control recording
  ([#1176](https://github.com/Gharib89/crm/pull/1176),
  [`b7c12f3`](https://github.com/Gharib89/crm/commit/b7c12f369c5f0cd670755bec9ba743e4e80a6f77))

- **migration-skill**: State evidence location, offline environment and negative-control recording
  in verification.md ([#1176](https://github.com/Gharib89/crm/pull/1176),
  [`b7c12f3`](https://github.com/Gharib89/crm/commit/b7c12f369c5f0cd670755bec9ba743e4e80a6f77))


## v1.109.0 (2026-11-09)

### Bug Fixes

- **inventory**: Adapter keeps v2's null-membered objects for empty option, money and lookup values
  ([#1168](https://github.com/Gharib89/crm/pull/1168),
  [`5fe56f9`](https://github.com/Gharib89/crm/commit/5fe56f9839b281805982eb02a7a25219c27b8c97))

- **inventory**: Convert keeps grouped filters, sends $skip to review and tightens the docs
  ([#1168](https://github.com/Gharib89/crm/pull/1168),
  [`5fe56f9`](https://github.com/Gharib89/crm/commit/5fe56f9839b281805982eb02a7a25219c27b8c97))

- **inventory**: Convert rewrites open() only on a variable proven to be an XMLHttpRequest
  ([#1168](https://github.com/Gharib89/crm/pull/1168),
  [`5fe56f9`](https://github.com/Gharib89/crm/commit/5fe56f9839b281805982eb02a7a25219c27b8c97))

- **inventory**: Convert sends a run-time $filter value outside a literal to manual review
  ([#1168](https://github.com/Gharib89/crm/pull/1168),
  [`5fe56f9`](https://github.com/Gharib89/crm/commit/5fe56f9839b281805982eb02a7a25219c27b8c97))

- **inventory**: Convert ties the XMLHttpRequest receiver to its own function's binding
  ([#1168](https://github.com/Gharib89/crm/pull/1168),
  [`5fe56f9`](https://github.com/Gharib89/crm/commit/5fe56f9839b281805982eb02a7a25219c27b8c97))

### Documentation

- Mark delegated sign-in as not yet verified live
  ([#1170](https://github.com/Gharib89/crm/pull/1170),
  [`7617234`](https://github.com/Gharib89/crm/commit/76172345b8aa77997fedfc052c01e8b8d0576ad9))

- **inventory**: Document the odata-v2 convert transform and its adapter
  ([#1168](https://github.com/Gharib89/crm/pull/1168),
  [`5fe56f9`](https://github.com/Gharib89/crm/commit/5fe56f9839b281805982eb02a7a25219c27b8c97))

- **migration-skill**: List the odata-v2 skip and paging limits
  ([#1168](https://github.com/Gharib89/crm/pull/1168),
  [`5fe56f9`](https://github.com/Gharib89/crm/commit/5fe56f9839b281805982eb02a7a25219c27b8c97))

- **skill**: Put the not-verified-live caveat in the setup reference
  ([#1170](https://github.com/Gharib89/crm/pull/1170),
  [`7617234`](https://github.com/Gharib89/crm/commit/76172345b8aa77997fedfc052c01e8b8d0576ad9))

### Features

- **inventory**: Convert rewrites sync OData v2 calls to the Web API through a v2-shape adapter
  ([#1168](https://github.com/Gharib89/crm/pull/1168),
  [`5fe56f9`](https://github.com/Gharib89/crm/commit/5fe56f9839b281805982eb02a7a25219c27b8c97))


## v1.108.0 (2026-11-09)

### Bug Fixes

- **inventory**: --repo without --source-map is a usage error, exit 2
  ([#1166](https://github.com/Gharib89/crm/pull/1166),
  [`1c890f0`](https://github.com/Gharib89/crm/commit/1c890f0d88b108a71015b7e20039b0dce25977c2))

- **inventory**: A non-UTF-8 project is a manual-review entry, ProjectTypeGuids is not a plain
  library ([#1166](https://github.com/Gharib89/crm/pull/1166),
  [`1c890f0`](https://github.com/Gharib89/crm/commit/1c890f0d88b108a71015b7e20039b0dce25977c2))

- **inventory**: Project files get an injective name, a conditional framework declaration is manual
  review ([#1166](https://github.com/Gharib89/crm/pull/1166),
  [`1c890f0`](https://github.com/Gharib89/crm/commit/1c890f0d88b108a71015b7e20039b0dce25977c2))

- **inventory**: The csproj retarget reads references and project types inside Choose blocks
  ([#1166](https://github.com/Gharib89/crm/pull/1166),
  [`1c890f0`](https://github.com/Gharib89/crm/commit/1c890f0d88b108a71015b7e20039b0dce25977c2))

- **inventory**: Write a plug-in project's files under every package that holds it
  ([#1166](https://github.com/Gharib89/crm/pull/1166),
  [`1c890f0`](https://github.com/Gharib89/crm/commit/1c890f0d88b108a71015b7e20039b0dce25977c2))

### Documentation

- **inventory**: List the non-UTF-8 project among the untouched cases
  ([#1166](https://github.com/Gharib89/crm/pull/1166),
  [`1c890f0`](https://github.com/Gharib89/crm/commit/1c890f0d88b108a71015b7e20039b0dce25977c2))

- **inventory**: README and skill reference for the plug-in project retarget
  ([#1166](https://github.com/Gharib89/crm/pull/1166),
  [`1c890f0`](https://github.com/Gharib89/crm/commit/1c890f0d88b108a71015b7e20039b0dce25977c2))

### Features

- **inventory**: Convert retargets plug-in projects to SDK-style net462 with CoreAssemblies
  ([#1166](https://github.com/Gharib89/crm/pull/1166),
  [`1c890f0`](https://github.com/Gharib89/crm/commit/1c890f0d88b108a71015b7e20039b0dce25977c2))


## v1.107.2 (2026-11-09)

### Bug Fixes

- **profile**: Bound the browser sign-in wait and announce it, fail with login_failed on timeout
  ([#1169](https://github.com/Gharib89/crm/pull/1169),
  [`f4e2008`](https://github.com/Gharib89/crm/commit/f4e20084b823f2c2956209372e0add8a166b1a26))

- **profile**: Bound the browser sign-in wait and fail with login_failed on timeout
  ([#1169](https://github.com/Gharib89/crm/pull/1169),
  [`f4e2008`](https://github.com/Gharib89/crm/commit/f4e20084b823f2c2956209372e0add8a166b1a26))

- **profile**: Carry msal's own text in the sign-in timeout error
  ([#1169](https://github.com/Gharib89/crm/pull/1169),
  [`f4e2008`](https://github.com/Gharib89/crm/commit/f4e20084b823f2c2956209372e0add8a166b1a26))

- **profile**: Catch RuntimeError for the sign-in timeout so msal before 1.30 works
  ([#1169](https://github.com/Gharib89/crm/pull/1169),
  [`f4e2008`](https://github.com/Gharib89/crm/commit/f4e20084b823f2c2956209372e0add8a166b1a26))

### Documentation

- **profile**: Fix a docstring typo ([#1169](https://github.com/Gharib89/crm/pull/1169),
  [`f4e2008`](https://github.com/Gharib89/crm/commit/f4e20084b823f2c2956209372e0add8a166b1a26))


## v1.107.1 (2026-11-09)

### Bug Fixes

- **inventory**: A scoped run keeps a type the solution lists directly
  ([#1163](https://github.com/Gharib89/crm/pull/1163),
  [`feeab2e`](https://github.com/Gharib89/crm/commit/feeab2e0263fff91a02090e3c02f5732bd2dc31b))

- **inventory**: Extract --solution skips a managed solution's ribbon diff and keeps plug-in types
  ([#1163](https://github.com/Gharib89/crm/pull/1163),
  [`feeab2e`](https://github.com/Gharib89/crm/commit/feeab2e0263fff91a02090e3c02f5732bd2dc31b))

- **inventory**: Self-review round 1 fixes ([#1163](https://github.com/Gharib89/crm/pull/1163),
  [`feeab2e`](https://github.com/Gharib89/crm/commit/feeab2e0263fff91a02090e3c02f5732bd2dc31b))


## v1.107.0 (2026-11-09)

### Bug Fixes

- **inventory**: Compare a custom entity member's subcomponents in a restricted diff
  ([#1162](https://github.com/Gharib89/crm/pull/1162),
  [`ae5f6b8`](https://github.com/Gharib89/crm/commit/ae5f6b8ced5b10b7482400a64e177a360d62284f))

- **inventory**: Compare a member entity's ribbon diff and kept dependencies in a restricted diff
  ([#1162](https://github.com/Gharib89/crm/pull/1162),
  [`ae5f6b8`](https://github.com/Gharib89/crm/commit/ae5f6b8ced5b10b7482400a64e177a360d62284f))

### Documentation

- **inventory**: Document diffing a --solution target against a default-scope source
  ([#1162](https://github.com/Gharib89/crm/pull/1162),
  [`ae5f6b8`](https://github.com/Gharib89/crm/commit/ae5f6b8ced5b10b7482400a64e177a360d62284f))

- **inventory**: Say a migrated component's origin-only change counts under by_origin.custom
  ([#1162](https://github.com/Gharib89/crm/pull/1162),
  [`ae5f6b8`](https://github.com/Gharib89/crm/commit/ae5f6b8ced5b10b7482400a64e177a360d62284f))

### Features

- **inventory**: Diff a --solution narrowed target against a default-scope source
  ([#1162](https://github.com/Gharib89/crm/pull/1162),
  [`ae5f6b8`](https://github.com/Gharib89/crm/commit/ae5f6b8ced5b10b7482400a64e177a360d62284f))

### Refactoring

- **inventory**: Annotate the shared inventory tuples
  ([#1162](https://github.com/Gharib89/crm/pull/1162),
  [`ae5f6b8`](https://github.com/Gharib89/crm/commit/ae5f6b8ced5b10b7482400a64e177a360d62284f))

- **inventory**: Share the entity-owned kinds and relationship sides
  ([#1162](https://github.com/Gharib89/crm/pull/1162),
  [`ae5f6b8`](https://github.com/Gharib89/crm/commit/ae5f6b8ced5b10b7482400a64e177a360d62284f))


## v1.106.0 (2026-11-09)

### Bug Fixes

- **auth**: Cache the MSAL app per backend, login hints, guard cache delete in rm
  ([#1157](https://github.com/Gharib89/crm/pull/1157),
  [`7fcd6c3`](https://github.com/Gharib89/crm/commit/7fcd6c3b0851bc9ef5e93402706ee939048a70e0))

- **auth**: Login hint for any oauth-user 401, tolerate an unwritable token cache
  ([#1157](https://github.com/Gharib89/crm/pull/1157),
  [`7fcd6c3`](https://github.com/Gharib89/crm/commit/7fcd6c3b0851bc9ef5e93402706ee939048a70e0))

- **auth**: Self-review fixes for delegated sign-in
  ([#1157](https://github.com/Gharib89/crm/pull/1157),
  [`7fcd6c3`](https://github.com/Gharib89/crm/commit/7fcd6c3b0851bc9ef5e93402706ee939048a70e0))

- **profile**: Rename helper so CodeQL does not read its text as a secret
  ([#1157](https://github.com/Gharib89/crm/pull/1157),
  [`7fcd6c3`](https://github.com/Gharib89/crm/commit/7fcd6c3b0851bc9ef5e93402706ee939048a70e0))

### Documentation

- Delegated sign-in how-to, profile login, skill references
  ([#1157](https://github.com/Gharib89/crm/pull/1157),
  [`7fcd6c3`](https://github.com/Gharib89/crm/commit/7fcd6c3b0851bc9ef5e93402706ee939048a70e0))

- Drop em dash in README limits ([#1157](https://github.com/Gharib89/crm/pull/1157),
  [`7fcd6c3`](https://github.com/Gharib89/crm/commit/7fcd6c3b0851bc9ef5e93402706ee939048a70e0))

### Features

- Oauth-user scheme and crm profile login ([#1157](https://github.com/Gharib89/crm/pull/1157),
  [`7fcd6c3`](https://github.com/Gharib89/crm/commit/7fcd6c3b0851bc9ef5e93402706ee939048a70e0))

- Oauth-user scheme and crm profile login (#1145)
  ([#1157](https://github.com/Gharib89/crm/pull/1157),
  [`7fcd6c3`](https://github.com/Gharib89/crm/commit/7fcd6c3b0851bc9ef5e93402706ee939048a70e0))


## v1.105.9 (2026-11-09)

### Bug Fixes

- **solution**: Surface the async failure cause and cite import_job_id only when it exists
  ([#1155](https://github.com/Gharib89/crm/pull/1155),
  [`6140ba6`](https://github.com/Gharib89/crm/commit/6140ba62753c09c5886e78b9633e99c1442a7e7d))

- **solution**: Surface the async import failure cause and cite import_job_id only when it exists
  ([#1155](https://github.com/Gharib89/crm/pull/1155),
  [`6140ba6`](https://github.com/Gharib89/crm/commit/6140ba62753c09c5886e78b9633e99c1442a7e7d))

- **solution**: Sweep lock-class docs and cover lock-text edge cases
  ([#1155](https://github.com/Gharib89/crm/pull/1155),
  [`6140ba6`](https://github.com/Gharib89/crm/commit/6140ba62753c09c5886e78b9633e99c1442a7e7d))


## v1.105.8 (2026-11-09)

### Bug Fixes

- **inventory**: Drop the plug-in parent climb the chain rule made dead
  ([#1149](https://github.com/Gharib89/crm/pull/1149),
  [`4aac3e0`](https://github.com/Gharib89/crm/commit/4aac3e0e6dfec7ccaac79a2bdcbd9cad95b839b6))

- **inventory**: Stock flows down the plug-in chain on Dataverse online
  ([#1149](https://github.com/Gharib89/crm/pull/1149),
  [`4aac3e0`](https://github.com/Gharib89/crm/commit/4aac3e0e6dfec7ccaac79a2bdcbd9cad95b839b6))

- **skill**: State that steps on a managed assembly leave the default scope
  ([#1149](https://github.com/Gharib89/crm/pull/1149),
  [`4aac3e0`](https://github.com/Gharib89/crm/commit/4aac3e0e6dfec7ccaac79a2bdcbd9cad95b839b6))

- **skill**: Use one term for the managed assembly rule
  ([#1149](https://github.com/Gharib89/crm/pull/1149),
  [`4aac3e0`](https://github.com/Gharib89/crm/commit/4aac3e0e6dfec7ccaac79a2bdcbd9cad95b839b6))


## v1.105.7 (2026-11-09)

### Bug Fixes

- **inventory**: Cap tree-sitter below 0.26, which segfaults the JavaScript binding
  ([#1154](https://github.com/Gharib89/crm/pull/1154),
  [`1e3c9e5`](https://github.com/Gharib89/crm/commit/1e3c9e5e31844d8f31e1b925911fe3ad48023d40))

### Chores

- **auth**: Add encrypted token store for delegated sign-in
  ([#1150](https://github.com/Gharib89/crm/pull/1150),
  [`e4f2bda`](https://github.com/Gharib89/crm/commit/e4f2bdae2302be797b205eaa5183b7b6b5fb3c26))

- **auth**: Address self-review of the token store
  ([#1150](https://github.com/Gharib89/crm/pull/1150),
  [`e4f2bda`](https://github.com/Gharib89/crm/commit/e4f2bdae2302be797b205eaa5183b7b6b5fb3c26))

- **auth**: Assert file mode on POSIX only in token store tests
  ([#1150](https://github.com/Gharib89/crm/pull/1150),
  [`e4f2bda`](https://github.com/Gharib89/crm/commit/e4f2bdae2302be797b205eaa5183b7b6b5fb3c26))

- **auth**: Re-encrypt under the keyring's key after a racing first save
  ([#1150](https://github.com/Gharib89/crm/pull/1150),
  [`e4f2bda`](https://github.com/Gharib89/crm/commit/e4f2bdae2302be797b205eaa5183b7b6b5fb3c26))

### Documentation

- **adr**: Record delegated Entra sign-in design (ADR 0035)
  ([#1147](https://github.com/Gharib89/crm/pull/1147),
  [`ca337ec`](https://github.com/Gharib89/crm/commit/ca337ec30c067debad6899c1e6fe015a9fac38ac))

### Refactoring

- Route cloud-profile checks through one is_cloud predicate
  ([#1148](https://github.com/Gharib89/crm/pull/1148),
  [`e1cadcb`](https://github.com/Gharib89/crm/commit/e1cadcbf30fa6d8db5455ae212be38600c915950))

### Testing

- **docs**: Allowlist the proposed profile login verb in ADR 0035
  ([#1147](https://github.com/Gharib89/crm/pull/1147),
  [`ca337ec`](https://github.com/Gharib89/crm/commit/ca337ec30c067debad6899c1e6fe015a9fac38ac))


## v1.105.6 (2026-11-09)

### Bug Fixes

- **inventory**: Place ribbon_diff components in the package of the libraries they call
  ([#1142](https://github.com/Gharib89/crm/pull/1142),
  [`8b1f87b`](https://github.com/Gharib89/crm/commit/8b1f87b8ca7fc35037e2644e9cf12e3543f66dfb))

- **inventory**: Place ribbon_diff components in the packages of the libraries they call
  ([#1142](https://github.com/Gharib89/crm/pull/1142),
  [`8b1f87b`](https://github.com/Gharib89/crm/commit/8b1f87b8ca7fc35037e2644e9cf12e3543f66dfb))

### Documentation

- **inventory**: Name ribbon diffs among the package reference kinds
  ([#1142](https://github.com/Gharib89/crm/pull/1142),
  [`8b1f87b`](https://github.com/Gharib89/crm/commit/8b1f87b8ca7fc35037e2644e9cf12e3543f66dfb))


## v1.105.5 (2026-11-09)

### Bug Fixes

- **inventory**: Map-source matches an extensionless web resource name by type extension
  ([#1141](https://github.com/Gharib89/crm/pull/1141),
  [`6c7a86a`](https://github.com/Gharib89/crm/commit/6c7a86a2c2b1198bdeb1133c097ea8289137b9de))


## v1.105.4 (2026-11-08)

### Bug Fixes

- **skill**: Add a crm and PAC target check recipe
  ([#1137](https://github.com/Gharib89/crm/pull/1137),
  [`b5d7f3b`](https://github.com/Gharib89/crm/commit/b5d7f3bb6a55c1aeabca7118c3c26c1a5b13ec87))

- **skill**: Settle the missing-EnvironmentId outcome and tie the test to the recipe
  ([#1137](https://github.com/Gharib89/crm/pull/1137),
  [`b5d7f3b`](https://github.com/Gharib89/crm/commit/b5d7f3bb6a55c1aeabca7118c3c26c1a5b13ec87))

- **skill**: Tighten the recipe test and the on-premises note
  ([#1137](https://github.com/Gharib89/crm/pull/1137),
  [`b5d7f3b`](https://github.com/Gharib89/crm/commit/b5d7f3bb6a55c1aeabca7118c3c26c1a5b13ec87))

### Documentation

- **skill**: Align the on-premises reason in the connection how-to
  ([#1137](https://github.com/Gharib89/crm/pull/1137),
  [`b5d7f3b`](https://github.com/Gharib89/crm/commit/b5d7f3bb6a55c1aeabca7118c3c26c1a5b13ec87))


## v1.105.3 (2026-11-08)

### Bug Fixes

- **skill**: Add a PAC plug-in package deploy and verify recipe
  ([#1136](https://github.com/Gharib89/crm/pull/1136),
  [`1bb68c0`](https://github.com/Gharib89/crm/commit/1bb68c07a8a0caa11129c0582765d175cffc8b52))

- **skill**: Reconcile plug-in recipe with existing list-types and typename notes
  ([#1136](https://github.com/Gharib89/crm/pull/1136),
  [`1bb68c0`](https://github.com/Gharib89/crm/commit/1bb68c07a8a0caa11129c0582765d175cffc8b52))


## v1.105.2 (2026-11-08)

### Bug Fixes

- **skill**: Route Microsoft Dataverse MCP vs crm in the bundled skill
  ([#1135](https://github.com/Gharib89/crm/pull/1135),
  [`5e86ee6`](https://github.com/Gharib89/crm/commit/5e86ee6b2fe4ebd48370e601d882e4db68b2dd08))

- **skill**: Tighten Dataverse MCP reference after self-review
  ([#1135](https://github.com/Gharib89/crm/pull/1135),
  [`5e86ee6`](https://github.com/Gharib89/crm/commit/5e86ee6b2fe4ebd48370e601d882e4db68b2dd08))

### Documentation

- **guides**: Dataverse Git integration supports GitHub as well as Azure DevOps
  ([#1135](https://github.com/Gharib89/crm/pull/1135),
  [`5e86ee6`](https://github.com/Gharib89/crm/commit/5e86ee6b2fe4ebd48370e601d882e4db68b2dd08))


## v1.105.1 (2026-11-08)

### Bug Fixes

- **inventory**: Convert keeps ribbon command functions an effective-ribbon caller still calls
  ([#1134](https://github.com/Gharib89/crm/pull/1134),
  [`ce65390`](https://github.com/Gharib89/crm/commit/ce65390fe3b607c99f9414801fe26a63f791d4b1))

- **inventory**: Count application diff commands and CustomRules of the effective ribbon
  ([#1134](https://github.com/Gharib89/crm/pull/1134),
  [`ce65390`](https://github.com/Gharib89/crm/commit/ce65390fe3b607c99f9414801fe26a63f791d4b1))

- **inventory**: Keep ribbon command functions an effective-ribbon caller still calls
  ([#1134](https://github.com/Gharib89/crm/pull/1134),
  [`ce65390`](https://github.com/Gharib89/crm/commit/ce65390fe3b607c99f9414801fe26a63f791d4b1))

### Testing

- **inventory**: Type the ribbon pipeline helper for an application diff
  ([#1134](https://github.com/Gharib89/crm/pull/1134),
  [`ce65390`](https://github.com/Gharib89/crm/commit/ce65390fe3b607c99f9414801fe26a63f791d4b1))


## v1.105.0 (2026-11-06)

### Bug Fixes

- **inventory**: Hold form handlers a readable CustomRule calls and name an unplaced control in its
  reason ([#1132](https://github.com/Gharib89/crm/pull/1132),
  [`6a225cf`](https://github.com/Gharib89/crm/commit/6a225cf53ea9426fba897f4f3a7912e166a45175))

- **inventory**: Keep a vanished ribbon diff's assessed callers
  ([#1132](https://github.com/Gharib89/crm/pull/1132),
  [`6a225cf`](https://github.com/Gharib89/crm/commit/6a225cf53ea9426fba897f4f3a7912e166a45175))

- **inventory**: Keep ribbon command functions whole when another script or CustomRule calls them
  ([#1132](https://github.com/Gharib89/crm/pull/1132),
  [`6a225cf`](https://github.com/Gharib89/crm/commit/6a225cf53ea9426fba897f4f3a7912e166a45175))

- **inventory**: Read ribbon library names once and test adversarial ribbon XML
  ([#1132](https://github.com/Gharib89/crm/pull/1132),
  [`6a225cf`](https://github.com/Gharib89/crm/commit/6a225cf53ea9426fba897f4f3a7912e166a45175))

### Features

- **inventory**: Convert patches ribbon diffs with PrimaryControl for threaded command functions
  ([#1132](https://github.com/Gharib89/crm/pull/1132),
  [`6a225cf`](https://github.com/Gharib89/crm/commit/6a225cf53ea9426fba897f4f3a7912e166a45175))

### Testing

- **evals**: Refresh worked-example findings for the ribbon rule transform
  ([#1132](https://github.com/Gharib89/crm/pull/1132),
  [`6a225cf`](https://github.com/Gharib89/crm/commit/6a225cf53ea9426fba897f4f3a7912e166a45175))

- **inventory**: Assert why a vanished ribbon diff holds the function back
  ([#1132](https://github.com/Gharib89/crm/pull/1132),
  [`6a225cf`](https://github.com/Gharib89/crm/commit/6a225cf53ea9426fba897f4f3a7912e166a45175))


## v1.104.0 (2026-11-06)

### Bug Fixes

- **inventory**: Keep async, named-expression and parameter-default helpers whole
  ([#1127](https://github.com/Gharib89/crm/pull/1127),
  [`3bc1ecf`](https://github.com/Gharib89/crm/commit/3bc1ecfae67e73f519aec742cd2dc240e217b646))

- **inventory**: Keep computed-reference, shadowed-receiver and escaped-name helpers whole
  ([#1127](https://github.com/Gharib89/crm/pull/1127),
  [`3bc1ecf`](https://github.com/Gharib89/crm/commit/3bc1ecfae67e73f519aec742cd2dc240e217b646))

- **inventory**: Keep helpers a form registers or another resource names whole
  ([#1127](https://github.com/Gharib89/crm/pull/1127),
  [`3bc1ecf`](https://github.com/Gharib89/crm/commit/3bc1ecfae67e73f519aec742cd2dc240e217b646))

### Documentation

- **inventory**: Document call-graph threading of formContext and the ledger call_graph counts
  ([#1127](https://github.com/Gharib89/crm/pull/1127),
  [`3bc1ecf`](https://github.com/Gharib89/crm/commit/3bc1ecfae67e73f519aec742cd2dc240e217b646))

### Features

- **inventory**: Convert threads formContext through the call graph to helper functions
  ([#1127](https://github.com/Gharib89/crm/pull/1127),
  [`3bc1ecf`](https://github.com/Gharib89/crm/commit/3bc1ecfae67e73f519aec742cd2dc240e217b646))

### Testing

- **inventory**: Type the ribbon-diff record stub for pyright
  ([#1127](https://github.com/Gharib89/crm/pull/1127),
  [`3bc1ecf`](https://github.com/Gharib89/crm/commit/3bc1ecfae67e73f519aec742cd2dc240e217b646))


## v1.103.0 (2026-11-06)

### Bug Fixes

- **inventory**: Convert needs the same work packages for form and library, and skips comments
  before a directive ([#1126](https://github.com/Gharib89/crm/pull/1126),
  [`c7c559f`](https://github.com/Gharib89/crm/commit/c7c559f2d1e521b74329bec1b6c57c2d43b16a61))

- **inventory**: Convert requires every library package to ship each form, skips parameter defaults
  and keeps directives first ([#1126](https://github.com/Gharib89/crm/pull/1126),
  [`c7c559f`](https://github.com/Gharib89/crm/commit/c7c559f2d1e521b74329bec1b6c57c2d43b16a61))

- **inventory**: Document the form patch gate, name the assignment shape
  ([#1126](https://github.com/Gharib89/crm/pull/1126),
  [`c7c559f`](https://github.com/Gharib89/crm/commit/c7c559f2d1e521b74329bec1b6c57c2d43b16a61))

### Features

- **inventory**: Convert threads formContext inside registered handlers and sets
  passExecutionContext ([#1126](https://github.com/Gharib89/crm/pull/1126),
  [`c7c559f`](https://github.com/Gharib89/crm/commit/c7c559f2d1e521b74329bec1b6c57c2d43b16a61))

- **inventory**: Convert threads formContext through registered form handlers
  ([#1126](https://github.com/Gharib89/crm/pull/1126),
  [`c7c559f`](https://github.com/Gharib89/crm/commit/c7c559f2d1e521b74329bec1b6c57c2d43b16a61))


## v1.102.0 (2026-11-06)

### Bug Fixes

- **inventory**: A library name shared by two web resources is unknown, not order-dependent
  ([#1125](https://github.com/Gharib89/crm/pull/1125),
  [`b00ec19`](https://github.com/Gharib89/crm/commit/b00ec198d8203305efc5ebb09f14b69152bdb7a9))

- **inventory**: A registration judged without its library rule is unknown, not a crash
  ([#1125](https://github.com/Gharib89/crm/pull/1125),
  [`b00ec19`](https://github.com/Gharib89/crm/commit/b00ec198d8203305efc5ebb09f14b69152bdb7a9))

- **inventory**: Judge ribbon actions that name a web resource by path, unknown for any other
  library ([#1125](https://github.com/Gharib89/crm/pull/1125),
  [`b00ec19`](https://github.com/Gharib89/crm/commit/b00ec198d8203305efc5ebb09f14b69152bdb7a9))

### Features

- **inventory**: Compatibility rules for form handler and ribbon action registrations
  ([#1125](https://github.com/Gharib89/crm/pull/1125),
  [`b00ec19`](https://github.com/Gharib89/crm/commit/b00ec198d8203305efc5ebb09f14b69152bdb7a9))

- **inventory**: Compatibility rules for form handler and ribbon registrations (#1101)
  ([#1125](https://github.com/Gharib89/crm/pull/1125),
  [`b00ec19`](https://github.com/Gharib89/crm/commit/b00ec198d8203305efc5ebb09f14b69152bdb7a9))

### Testing

- **evals**: Regenerate the migration worked example for the form handler rule
  ([#1125](https://github.com/Gharib89/crm/pull/1125),
  [`b00ec19`](https://github.com/Gharib89/crm/commit/b00ec198d8203305efc5ebb09f14b69152bdb7a9))

- **inventory**: Narrow registration evidence type for pyright
  ([#1125](https://github.com/Gharib89/crm/pull/1125),
  [`b00ec19`](https://github.com/Gharib89/crm/commit/b00ec198d8203305efc5ebb09f14b69152bdb7a9))


## v1.101.0 (2026-11-06)

### Bug Fixes

- **inventory**: A damaged export stream is a failed kind, fix a stale comment
  ([#1124](https://github.com/Gharib89/crm/pull/1124),
  [`44a7f5a`](https://github.com/Gharib89/crm/commit/44a7f5a2e627e5142feb178e08a79c38889e32a1))

- **inventory**: Keep the export inside the checkpoint, time out the sync export long, run it under
  dry-run ([#1124](https://github.com/Gharib89/crm/pull/1124),
  [`44a7f5a`](https://github.com/Gharib89/crm/commit/44a7f5a2e627e5142feb178e08a79c38889e32a1))

- **legacy**: ExportSolution waits up to 30 minutes for the zip
  ([#1124](https://github.com/Gharib89/crm/pull/1124),
  [`44a7f5a`](https://github.com/Gharib89/crm/commit/44a7f5a2e627e5142feb178e08a79c38889e32a1))

### Documentation

- **inventory**: Manifest v3, the ribbon_diff kind and its cloud limit
  ([#1124](https://github.com/Gharib89/crm/pull/1124),
  [`44a7f5a`](https://github.com/Gharib89/crm/commit/44a7f5a2e627e5142feb178e08a79c38889e32a1))

- **skill**: State the unread ribbon_diff positively
  ([#1124](https://github.com/Gharib89/crm/pull/1124),
  [`44a7f5a`](https://github.com/Gharib89/crm/commit/44a7f5a2e627e5142feb178e08a79c38889e32a1))

### Features

- **inventory**: Extract records the ribbon diff for each entity and the application
  ([#1124](https://github.com/Gharib89/crm/pull/1124),
  [`44a7f5a`](https://github.com/Gharib89/crm/commit/44a7f5a2e627e5142feb178e08a79c38889e32a1))

- **inventory**: Extract records the ribbon diff for each entity and the application (#1100)
  ([#1124](https://github.com/Gharib89/crm/pull/1124),
  [`44a7f5a`](https://github.com/Gharib89/crm/commit/44a7f5a2e627e5142feb178e08a79c38889e32a1))

- **inventory**: Manifest schema v3 adds the ribbon_diff kind
  ([#1124](https://github.com/Gharib89/crm/pull/1124),
  [`44a7f5a`](https://github.com/Gharib89/crm/commit/44a7f5a2e627e5142feb178e08a79c38889e32a1))

### Refactoring

- **inventory**: Name the unsupported reason, share the test zip builders
  ([#1124](https://github.com/Gharib89/crm/pull/1124),
  [`44a7f5a`](https://github.com/Gharib89/crm/commit/44a7f5a2e627e5142feb178e08a79c38889e32a1))

### Testing

- **inventory**: E2e asserts ribbon_diff coverage; refresh the eval worked example for schema v3
  ([#1124](https://github.com/Gharib89/crm/pull/1124),
  [`44a7f5a`](https://github.com/Gharib89/crm/commit/44a7f5a2e627e5142feb178e08a79c38889e32a1))

- **inventory**: Satisfy the typecheck gate in the ribbon diff tests
  ([#1124](https://github.com/Gharib89/crm/pull/1124),
  [`44a7f5a`](https://github.com/Gharib89/crm/commit/44a7f5a2e627e5142feb178e08a79c38889e32a1))


## v1.100.0 (2026-11-06)

### Bug Fixes

- **inventory**: Entity.save on a shadowed or qualified Xrm goes to review
  ([#1123](https://github.com/Gharib89/crm/pull/1123),
  [`9940fc6`](https://github.com/Gharib89/crm/commit/9940fc6582ef073832102da5c5bccb598962de06))

- **inventory**: Entity.save references go to review
  ([#1123](https://github.com/Gharib89/crm/pull/1123),
  [`9940fc6`](https://github.com/Gharib89/crm/commit/9940fc6582ef073832102da5c5bccb598962de06))

- **inventory**: GetUserRoles always goes to review; stale findings keep context-settings
  ([#1123](https://github.com/Gharib89/crm/pull/1123),
  [`9940fc6`](https://github.com/Gharib89/crm/commit/9940fc6582ef073832102da5c5bccb598962de06))

- **inventory**: Review fixes for the rename transforms
  ([#1123](https://github.com/Gharib89/crm/pull/1123),
  [`9940fc6`](https://github.com/Gharib89/crm/commit/9940fc6582ef073832102da5c5bccb598962de06))

### Features

- **inventory**: Convert transforms for the deprecation-table renames
  ([#1123](https://github.com/Gharib89/crm/pull/1123),
  [`9940fc6`](https://github.com/Gharib89/crm/commit/9940fc6582ef073832102da5c5bccb598962de06))


## v1.99.0 (2026-11-05)

### Bug Fixes

- **inventory**: Convert review fixes: one entry path, narrowed detection, real OSError text
  ([#1122](https://github.com/Gharib89/crm/pull/1122),
  [`a989e46`](https://github.com/Gharib89/crm/commit/a989e463dd57655284ac4f48fe54d1ebb1278d41))

- **inventory**: Convert review fixes: package id and metadata checks, scoped Xrm and optional
  chains, LF-only diffs, distinct output names ([#1122](https://github.com/Gharib89/crm/pull/1122),
  [`a989e46`](https://github.com/Gharib89/crm/commit/a989e463dd57655284ac4f48fe54d1ebb1278d41))

- **inventory**: Convert round 2: qualified Xrm to manual review, more binding forms, package file
  version check ([#1122](https://github.com/Gharib89/crm/pull/1122),
  [`a989e46`](https://github.com/Gharib89/crm/commit/a989e463dd57655284ac4f48fe54d1ebb1278d41))

### Features

- **inventory**: Crm inventory convert engine with the global context transform
  ([#1122](https://github.com/Gharib89/crm/pull/1122),
  [`a989e46`](https://github.com/Gharib89/crm/commit/a989e463dd57655284ac4f48fe54d1ebb1278d41))

### Testing

- **evals**: Refresh the worked example's findings for the rules sha
  ([#1122](https://github.com/Gharib89/crm/pull/1122),
  [`a989e46`](https://github.com/Gharib89/crm/commit/a989e463dd57655284ac4f48fe54d1ebb1278d41))


## v1.98.0 (2026-11-05)

### Bug Fixes

- **inventory**: Count platform dependency edges and merge same-key usage
  ([#1121](https://github.com/Gharib89/crm/pull/1121),
  [`1c7ef3f`](https://github.com/Gharib89/crm/commit/1c7ef3f76896d7d471f64a209182a3d27cc1c9de))

- **inventory**: Record dropped findings in assess, keep assess when artifacts are unreadable
  ([#1121](https://github.com/Gharib89/crm/pull/1121),
  [`1c7ef3f`](https://github.com/Gharib89/crm/commit/1c7ef3f76896d7d471f64a209182a3d27cc1c9de))

- **inventory**: Share the in-use option pair, one usage rank, document dropped blockers
  ([#1121](https://github.com/Gharib89/crm/pull/1121),
  [`1c7ef3f`](https://github.com/Gharib89/crm/commit/1c7ef3f76896d7d471f64a209182a3d27cc1c9de))

- **inventory**: Type the usage filter tests for pyright
  ([#1121](https://github.com/Gharib89/crm/pull/1121),
  [`1c7ef3f`](https://github.com/Gharib89/crm/commit/1c7ef3f76896d7d471f64a209182a3d27cc1c9de))

### Features

- **inventory**: Packages and assess filter and sort on usage, derive reference usage
  ([#1121](https://github.com/Gharib89/crm/pull/1121),
  [`1c7ef3f`](https://github.com/Gharib89/crm/commit/1c7ef3f76896d7d471f64a209182a3d27cc1c9de))

### Testing

- **evals**: Regenerate the worked example for the package usage field
  ([#1121](https://github.com/Gharib89/crm/pull/1121),
  [`1c7ef3f`](https://github.com/Gharib89/crm/commit/1c7ef3f76896d7d471f64a209182a3d27cc1c9de))


## v1.97.0 (2026-11-05)

### Bug Fixes

- **inventory**: Carry the mixed-usage diff warning in JSON, note row-level read failures
  ([#1120](https://github.com/Gharib89/crm/pull/1120),
  [`29f4529`](https://github.com/Gharib89/crm/commit/29f452930b17171754b4d67ba8fa3092ac2ee94c))

- **inventory**: Re-probe entities a resumed scope gained, keep scope comparison order-independent
  ([#1120](https://github.com/Gharib89/crm/pull/1120),
  [`29f4529`](https://github.com/Gharib89/crm/commit/29f452930b17171754b4d67ba8fa3092ac2ee94c))

- **inventory**: Warn on a mixed usage diff, document --with-usage in the crm skill
  ([#1120](https://github.com/Gharib89/crm/pull/1120),
  [`29f4529`](https://github.com/Gharib89/crm/commit/29f452930b17171754b4d67ba8fa3092ac2ee94c))

### Features

- **inventory**: Extract --with-usage records a usage field per row
  ([#1120](https://github.com/Gharib89/crm/pull/1120),
  [`29f4529`](https://github.com/Gharib89/crm/commit/29f452930b17171754b4d67ba8fa3092ac2ee94c))


## v1.96.0 (2026-11-05)

### Bug Fixes

- **usage**: Isolate the plug-in and process probe failures, name a truncated group read
  ([#1119](https://github.com/Gharib89/crm/pull/1119),
  [`94d360e`](https://github.com/Gharib89/crm/commit/94d360ed94d60c161a44c95dfd20b9052f690e9b))

- **usage**: Tolerate a process row born mid-read, reuse workflow constants, sync docs wording
  ([#1119](https://github.com/Gharib89/crm/pull/1119),
  [`94d360e`](https://github.com/Gharib89/crm/commit/94d360ed94d60c161a44c95dfd20b9052f690e9b))

### Features

- **usage**: Workflow and process usage with --in-use (legacy and v9)
  ([#1119](https://github.com/Gharib89/crm/pull/1119),
  [`94d360e`](https://github.com/Gharib89/crm/commit/94d360ed94d60c161a44c95dfd20b9052f690e9b))

### Testing

- **usage**: Give the failed-process-probe test a process row
  ([#1119](https://github.com/Gharib89/crm/pull/1119),
  [`94d360e`](https://github.com/Gharib89/crm/commit/94d360ed94d60c161a44c95dfd20b9052f690e9b))

- **usage**: Satisfy pyright in the workflow usage tests
  ([#1119](https://github.com/Gharib89/crm/pull/1119),
  [`94d360e`](https://github.com/Gharib89/crm/commit/94d360ed94d60c161a44c95dfd20b9052f690e9b))


## v1.95.0 (2026-11-05)

### Bug Fixes

- **usage**: Default legacy components --in-use to the plug-in kinds an --entity admits
  ([#1118](https://github.com/Gharib89/crm/pull/1118),
  [`ff0270d`](https://github.com/Gharib89/crm/commit/ff0270d43f7f647187f695c894ee434af310bdf4))

- **usage**: Drop the not-null filter from the 2011 job read, add a row cap, read an unset 2011 step
  state as not disabled ([#1118](https://github.com/Gharib89/crm/pull/1118),
  [`ff0270d`](https://github.com/Gharib89/crm/commit/ff0270d43f7f647187f695c894ee434af310bdf4))

- **usage**: Keep a custom API type unknown when every step it owns is disabled
  ([#1118](https://github.com/Gharib89/crm/pull/1118),
  [`ff0270d`](https://github.com/Gharib89/crm/commit/ff0270d43f7f647187f695c894ee434af310bdf4))

- **usage**: Keep every listed v9 type, labelled unknown, when the usage probe fails
  ([#1118](https://github.com/Gharib89/crm/pull/1118),
  [`ff0270d`](https://github.com/Gharib89/crm/commit/ff0270d43f7f647187f695c894ee434af310bdf4))

- **usage**: Key trace evidence by step, keep custom API types unknown, keep partial legacy results,
  read an unset 2011 step state as not disabled ([#1118](https://github.com/Gharib89/crm/pull/1118),
  [`ff0270d`](https://github.com/Gharib89/crm/commit/ff0270d43f7f647187f695c894ee434af310bdf4))

- **usage**: Show the usage state in the human-readable plugin type table
  ([#1118](https://github.com/Gharib89/crm/pull/1118),
  [`ff0270d`](https://github.com/Gharib89/crm/commit/ff0270d43f7f647187f695c894ee434af310bdf4))

### Documentation

- **usage**: Document --in-use on the plug-in listings and the unknown-vs-unused rules
  ([#1118](https://github.com/Gharib89/crm/pull/1118),
  [`ff0270d`](https://github.com/Gharib89/crm/commit/ff0270d43f7f647187f695c894ee434af310bdf4))

### Features

- **usage**: Plug-in step, type and assembly usage with --in-use (legacy and v9)
  ([#1118](https://github.com/Gharib89/crm/pull/1118),
  [`ff0270d`](https://github.com/Gharib89/crm/commit/ff0270d43f7f647187f695c894ee434af310bdf4))

### Refactoring

- **usage**: Move the plug-in row annotation out of the command wrappers, read an unset step state
  as not disabled ([#1118](https://github.com/Gharib89/crm/pull/1118),
  [`ff0270d`](https://github.com/Gharib89/crm/commit/ff0270d43f7f647187f695c894ee434af310bdf4))

### Testing

- **usage**: Satisfy pyright strict in the plug-in usage code and tests
  ([#1118](https://github.com/Gharib89/crm/pull/1118),
  [`ff0270d`](https://github.com/Gharib89/crm/commit/ff0270d43f7f647187f695c894ee434af310bdf4))

- **usage**: Type the legacy usage kind map for pyright strict
  ([#1118](https://github.com/Gharib89/crm/pull/1118),
  [`ff0270d`](https://github.com/Gharib89/crm/commit/ff0270d43f7f647187f695c894ee434af310bdf4))


## v1.94.0 (2026-11-05)

### Bug Fixes

- **inventory**: Label an entity the probe cannot target unknown, guard an empty 2011 primary id
  ([#1117](https://github.com/Gharib89/crm/pull/1117),
  [`dc2e832`](https://github.com/Gharib89/crm/commit/dc2e8326eeff62543a9bc24db3bdfbfe603caeb8))

- **inventory**: Read legacy entity metadata once, leave a zero unconfirmed without an entity set
  ([#1117](https://github.com/Gharib89/crm/pull/1117),
  [`dc2e832`](https://github.com/Gharib89/crm/commit/dc2e8326eeff62543a9bc24db3bdfbfe603caeb8))

### Documentation

- **inventory**: Document --in-use, the usage object and the unknown-vs-unused rule
  ([#1117](https://github.com/Gharib89/crm/pull/1117),
  [`dc2e832`](https://github.com/Gharib89/crm/commit/dc2e8326eeff62543a9bc24db3bdfbfe603caeb8))

### Features

- **inventory**: Add --in-use usage filter to the entity listings
  ([#1117](https://github.com/Gharib89/crm/pull/1117),
  [`dc2e832`](https://github.com/Gharib89/crm/commit/dc2e8326eeff62543a9bc24db3bdfbfe603caeb8))

### Testing

- **inventory**: Satisfy pyright in the usage tests
  ([#1117](https://github.com/Gharib89/crm/pull/1117),
  [`dc2e832`](https://github.com/Gharib89/crm/commit/dc2e8326eeff62543a9bc24db3bdfbfe603caeb8))

- **skill**: Expect the usage reference file ([#1117](https://github.com/Gharib89/crm/pull/1117),
  [`dc2e832`](https://github.com/Gharib89/crm/commit/dc2e8326eeff62543a9bc24db3bdfbfe603caeb8))


## v1.93.3 (2026-11-05)

### Bug Fixes

- **inventory**: A membership or dependency may reference the empty-keyed ribbon or sitemap
  ([#1116](https://github.com/Gharib89/crm/pull/1116),
  [`adb1360`](https://github.com/Gharib89/crm/commit/adb1360a84a83ce60ba0c2da563ff1c1b0e8a61a))

- **inventory**: A v1 gap on the application ribbon keeps its record, and a gap may name the empty
  key ([#1116](https://github.com/Gharib89/crm/pull/1116),
  [`adb1360`](https://github.com/Gharib89/crm/commit/adb1360a84a83ce60ba0c2da563ff1c1b0e8a61a))

- **inventory**: Key the application ribbon and default sitemap off names an entity can hold
  ([#1116](https://github.com/Gharib89/crm/pull/1116),
  [`adb1360`](https://github.com/Gharib89/crm/commit/adb1360a84a83ce60ba0c2da563ff1c1b0e8a61a))

- **inventory**: Key the application ribbon and default sitemap off names an entity cannot hold
  (#1070) ([#1116](https://github.com/Gharib89/crm/pull/1116),
  [`adb1360`](https://github.com/Gharib89/crm/commit/adb1360a84a83ce60ba0c2da563ff1c1b0e8a61a))

- **inventory**: Pair a record's artifacts by name in diff, and gate the empty reference key on its
  field ([#1116](https://github.com/Gharib89/crm/pull/1116),
  [`adb1360`](https://github.com/Gharib89/crm/commit/adb1360a84a83ce60ba0c2da563ff1c1b0e8a61a))

- **inventory**: Re-key an unambiguous v1 gap instead of duplicating it
  ([#1116](https://github.com/Gharib89/crm/pull/1116),
  [`adb1360`](https://github.com/Gharib89/crm/commit/adb1360a84a83ce60ba0c2da563ff1c1b0e8a61a))

- **inventory**: Upgrade a v1 membership or dependency row that references the null ribbon or
  sitemap ([#1116](https://github.com/Gharib89/crm/pull/1116),
  [`adb1360`](https://github.com/Gharib89/crm/commit/adb1360a84a83ce60ba0c2da563ff1c1b0e8a61a))

### Documentation

- **adr**: File the 0032 amendment under ## Amendments as the repo convention says
  ([#1116](https://github.com/Gharib89/crm/pull/1116),
  [`adb1360`](https://github.com/Gharib89/crm/commit/adb1360a84a83ce60ba0c2da563ff1c1b0e8a61a))

- **inventory**: State the empty-reference rule where the key rule is stated
  ([#1116](https://github.com/Gharib89/crm/pull/1116),
  [`adb1360`](https://github.com/Gharib89/crm/commit/adb1360a84a83ce60ba0c2da563ff1c1b0e8a61a))


## v1.93.2 (2026-11-05)

### Bug Fixes

- **inventory**: Document out_of_scope in packages help and regenerate eval fixtures
  ([#1115](https://github.com/Gharib89/crm/pull/1115),
  [`68a9b93`](https://github.com/Gharib89/crm/commit/68a9b93bebe4827962c9fe9a9d43306cfcfd4b40))

- **inventory**: Keep the out_of_scope table line to the packages command
  ([#1115](https://github.com/Gharib89/crm/pull/1115),
  [`68a9b93`](https://github.com/Gharib89/crm/commit/68a9b93bebe4827962c9fe9a9d43306cfcfd4b40))

- **inventory**: Packages report a miss in a partial read as out_of_scope, not an unknown
  ([#1115](https://github.com/Gharib89/crm/pull/1115),
  [`68a9b93`](https://github.com/Gharib89/crm/commit/68a9b93bebe4827962c9fe9a9d43306cfcfd4b40))

- **inventory**: Show the out_of_scope count in the packages table
  ([#1115](https://github.com/Gharib89/crm/pull/1115),
  [`68a9b93`](https://github.com/Gharib89/crm/commit/68a9b93bebe4827962c9fe9a9d43306cfcfd4b40))

### Testing

- **inventory**: Type the package reasons check ([#1115](https://github.com/Gharib89/crm/pull/1115),
  [`68a9b93`](https://github.com/Gharib89/crm/commit/68a9b93bebe4827962c9fe9a9d43306cfcfd4b40))


## v1.93.1 (2026-11-05)

### Bug Fixes

- **inventory**: Order nested ribbon rule lists before keying their parents
  ([#1114](https://github.com/Gharib89/crm/pull/1114),
  [`3021a7e`](https://github.com/Gharib89/crm/commit/3021a7e4ee4aa2a001e86e18a9329698d144e4c6))

- **inventory**: Ribbon normalized hash ignores rule and command sibling order
  ([#1114](https://github.com/Gharib89/crm/pull/1114),
  [`3021a7e`](https://github.com/Gharib89/crm/commit/3021a7e4ee4aa2a001e86e18a9329698d144e4c6))

- **inventory**: Scope the older-extract ribbon note in the migration skill
  ([#1114](https://github.com/Gharib89/crm/pull/1114),
  [`3021a7e`](https://github.com/Gharib89/crm/commit/3021a7e4ee4aa2a001e86e18a9329698d144e4c6))

### Testing

- **inventory**: Make the nested ribbon rule order test discriminate
  ([#1114](https://github.com/Gharib89/crm/pull/1114),
  [`3021a7e`](https://github.com/Gharib89/crm/commit/3021a7e4ee4aa2a001e86e18a9329698d144e4c6))


## v1.93.0 (2026-11-05)

### Bug Fixes

- **inventory**: A custom entity's ribbon is kept, the ribbon doc matches the rule
  ([#1111](https://github.com/Gharib89/crm/pull/1111),
  [`aac2832`](https://github.com/Gharib89/crm/commit/aac2832d558d6ed566a85ce3d526b12ff15d7b5e))

- **inventory**: A full run records no managed flag on global option sets, as before
  ([#1111](https://github.com/Gharib89/crm/pull/1111),
  [`aac2832`](https://github.com/Gharib89/crm/commit/aac2832d558d6ed566a85ce3d526b12ff15d7b5e))

- **inventory**: A ribbon holding a HideCustomAction is customized, not stock
  ([#1111](https://github.com/Gharib89/crm/pull/1111),
  [`aac2832`](https://github.com/Gharib89/crm/commit/aac2832d558d6ed566a85ce3d526b12ff15d7b5e))

- **inventory**: By-id payload reads filter on the entity's own key column
  ([#1111](https://github.com/Gharib89/crm/pull/1111),
  [`aac2832`](https://github.com/Gharib89/crm/commit/aac2832d558d6ed566a85ce3d526b12ff15d7b5e))

- **inventory**: Managed global option sets are stock, key-sharing edges stay, skill text drops the
  flag ([#1111](https://github.com/Gharib89/crm/pull/1111),
  [`aac2832`](https://github.com/Gharib89/crm/commit/aac2832d558d6ed566a85ce3d526b12ff15d7b5e))

### Features

- **inventory**: Extract keeps the migration scope by default, --include-system keeps stock
  ([#1111](https://github.com/Gharib89/crm/pull/1111),
  [`aac2832`](https://github.com/Gharib89/crm/commit/aac2832d558d6ed566a85ce3d526b12ff15d7b5e))

- **inventory**: Extract only unmanaged components by default, --include-system keeps stock
  ([#1111](https://github.com/Gharib89/crm/pull/1111),
  [`aac2832`](https://github.com/Gharib89/crm/commit/aac2832d558d6ed566a85ce3d526b12ff15d7b5e))

### Refactoring

- **inventory**: Name the kept-id helper, share managed ids, split drop_stock
  ([#1111](https://github.com/Gharib89/crm/pull/1111),
  [`aac2832`](https://github.com/Gharib89/crm/commit/aac2832d558d6ed566a85ce3d526b12ff15d7b5e))

### Testing

- **inventory**: Silence pyright on the legacy fake client in the stock scope test
  ([#1111](https://github.com/Gharib89/crm/pull/1111),
  [`aac2832`](https://github.com/Gharib89/crm/commit/aac2832d558d6ed566a85ce3d526b12ff15d7b5e))


## v1.92.7 (2026-11-05)

### Bug Fixes

- **dev**: Windows-vm.sh guardrails come before the risky steps
  ([#1109](https://github.com/Gharib89/crm/pull/1109),
  [`e98b427`](https://github.com/Gharib89/crm/commit/e98b42741d96293fd2fef5b814c85d4789150277))

### Chores

- **dev**: On-demand Windows 11 test VM in Azure
  ([#1109](https://github.com/Gharib89/crm/pull/1109),
  [`e98b427`](https://github.com/Gharib89/crm/commit/e98b42741d96293fd2fef5b814c85d4789150277))

- **dev**: SSH access and a Windows test recipe for the test VM
  ([#1109](https://github.com/Gharib89/crm/pull/1109),
  [`e98b427`](https://github.com/Gharib89/crm/commit/e98b42741d96293fd2fef5b814c85d4789150277))

### Documentation

- **legacy**: CRM 2011 reads verified on Windows too
  ([#1113](https://github.com/Gharib89/crm/pull/1113),
  [`1c9ce35`](https://github.com/Gharib89/crm/commit/1c9ce35d2155d559aab480b7aeab8647aa2798cf))

- **legacy**: Say Windows in the crm legacy group help too
  ([#1113](https://github.com/Gharib89/crm/pull/1113),
  [`1c9ce35`](https://github.com/Gharib89/crm/commit/1c9ce35d2155d559aab480b7aeab8647aa2798cf))


## v1.92.6 (2026-11-05)

### Bug Fixes

- **evals**: Eval paired, record and review paths follow the task's skill
  ([#1110](https://github.com/Gharib89/crm/pull/1110),
  [`025834d`](https://github.com/Gharib89/crm/commit/025834d9e74453b3a5a8c965c055979c9f0af185))

- **evals**: Pin subprocess encoding in test, name skill arg
  ([#1110](https://github.com/Gharib89/crm/pull/1110),
  [`025834d`](https://github.com/Gharib89/crm/commit/025834d9e74453b3a5a8c965c055979c9f0af185))


## v1.92.5 (2026-11-05)

### Bug Fixes

- **inventory**: One on-disk copy per payload, and member-only payload reads for --solution
  ([#1108](https://github.com/Gharib89/crm/pull/1108),
  [`8f547da`](https://github.com/Gharib89/crm/commit/8f547da1e623a3ba12b167d6fd4ad92398e7c831))

- **inventory**: One on-disk copy per payload, member-only payload reads for --solution
  ([#1108](https://github.com/Gharib89/crm/pull/1108),
  [`8f547da`](https://github.com/Gharib89/crm/commit/8f547da1e623a3ba12b167d6fd4ad92398e7c831))

- **inventory**: Reuse a saved content batch only for the ids it was fetched for
  ([#1108](https://github.com/Gharib89/crm/pull/1108),
  [`8f547da`](https://github.com/Gharib89/crm/commit/8f547da1e623a3ba12b167d6fd4ad92398e7c831))

- **inventory**: Self-review fixes: named component types, assembly and failed-batch tests
  ([#1108](https://github.com/Gharib89/crm/pull/1108),
  [`8f547da`](https://github.com/Gharib89/crm/commit/8f547da1e623a3ba12b167d6fd4ad92398e7c831))

- **inventory**: Type the content carrier; allowlist ADR 0034's unshipped verb so main's
  docs-example gate passes ([#1108](https://github.com/Gharib89/crm/pull/1108),
  [`8f547da`](https://github.com/Gharib89/crm/commit/8f547da1e623a3ba12b167d6fd4ad92398e7c831))

### Documentation

- **adr**: ADR 0034, deterministic code conversion writes patches only
  ([#1107](https://github.com/Gharib89/crm/pull/1107),
  [`5bf0b22`](https://github.com/Gharib89/crm/commit/5bf0b22a0d5d68b0fda3e2c77b68f74dd1f5cd65))

- **glossary**: Use Transform, not conversion rule, in code conversion terms
  ([#1107](https://github.com/Gharib89/crm/pull/1107),
  [`5bf0b22`](https://github.com/Gharib89/crm/commit/5bf0b22a0d5d68b0fda3e2c77b68f74dd1f5cd65))

### Testing

- **inventory**: Compare artifact paths with forward slashes so the copy-fallback test holds on
  Windows ([#1108](https://github.com/Gharib89/crm/pull/1108),
  [`8f547da`](https://github.com/Gharib89/crm/commit/8f547da1e623a3ba12b167d6fd4ad92398e7c831))

- **inventory**: Type PayloadBackend for pyright
  ([#1108](https://github.com/Gharib89/crm/pull/1108),
  [`8f547da`](https://github.com/Gharib89/crm/commit/8f547da1e623a3ba12b167d6fd4ad92398e7c831))


## v1.92.4 (2026-11-05)

### Bug Fixes

- **inventory**: Fix first-read page lines and zero-page reuse in extract progress
  ([#1089](https://github.com/Gharib89/crm/pull/1089),
  [`542bc78`](https://github.com/Gharib89/crm/commit/542bc7861e5ee18f31ebcc80ac38169ad17dfafc))

- **inventory**: Round an ETA to whole minutes before splitting hours
  ([#1089](https://github.com/Gharib89/crm/pull/1089),
  [`542bc78`](https://github.com/Gharib89/crm/commit/542bc7861e5ee18f31ebcc80ac38169ad17dfafc))

- **inventory**: Show stage, progress and ETA on stderr during inventory extract
  ([#1089](https://github.com/Gharib89/crm/pull/1089),
  [`542bc78`](https://github.com/Gharib89/crm/commit/542bc7861e5ee18f31ebcc80ac38169ad17dfafc))

### Documentation

- **inventory**: Note extract progress in the README command table
  ([#1089](https://github.com/Gharib89/crm/pull/1089),
  [`542bc78`](https://github.com/Gharib89/crm/commit/542bc7861e5ee18f31ebcc80ac38169ad17dfafc))

### Testing

- **inventory**: Scrub JSON-escaped Windows paths in the quiet stdout test
  ([#1089](https://github.com/Gharib89/crm/pull/1089),
  [`542bc78`](https://github.com/Gharib89/crm/commit/542bc7861e5ee18f31ebcc80ac38169ad17dfafc))

- **inventory**: Type the extract progress tests for pyright
  ([#1089](https://github.com/Gharib89/crm/pull/1089),
  [`542bc78`](https://github.com/Gharib89/crm/commit/542bc7861e5ee18f31ebcc80ac38169ad17dfafc))

- **skills**: Crm-migration eval tasks and a fixture-based worked example
  ([#1087](https://github.com/Gharib89/crm/pull/1087),
  [`b5896e3`](https://github.com/Gharib89/crm/commit/b5896e3b077aba18a7884a52a30b3e362a3d5a52))

- **skills**: Grade migration answer keys by exact counts
  ([#1087](https://github.com/Gharib89/crm/pull/1087),
  [`b5896e3`](https://github.com/Gharib89/crm/commit/b5896e3b077aba18a7884a52a30b3e362a3d5a52))

- **skills**: Remove the sandbox when the fixture copy fails
  ([#1087](https://github.com/Gharib89/crm/pull/1087),
  [`b5896e3`](https://github.com/Gharib89/crm/commit/b5896e3b077aba18a7884a52a30b3e362a3d5a52))

- **skills**: Self-review fixes for the migration evals
  ([#1087](https://github.com/Gharib89/crm/pull/1087),
  [`b5896e3`](https://github.com/Gharib89/crm/commit/b5896e3b077aba18a7884a52a30b3e362a3d5a52))


## v1.92.3 (2026-11-05)

### Bug Fixes

- **skills**: Classify migration-assess findings as flow-conversion candidates
  ([#1086](https://github.com/Gharib89/crm/pull/1086),
  [`16219f7`](https://github.com/Gharib89/crm/commit/16219f7ce7b0c95967c9b5c19379286393feaea1))

- **skills**: Correct crm-migration references after self-review
  ([#1086](https://github.com/Gharib89/crm/pull/1086),
  [`16219f7`](https://github.com/Gharib89/crm/commit/16219f7ce7b0c95967c9b5c19379286393feaea1))

- **skills**: Crm-migration references for inventory, mapping, assessment and remediation
  ([#1086](https://github.com/Gharib89/crm/pull/1086),
  [`16219f7`](https://github.com/Gharib89/crm/commit/16219f7ce7b0c95967c9b5c19379286393feaea1))

- **skills**: Point crm-migration assessment evidence at the finding, fix at rules_hit
  ([#1086](https://github.com/Gharib89/crm/pull/1086),
  [`16219f7`](https://github.com/Gharib89/crm/commit/16219f7ce7b0c95967c9b5c19379286393feaea1))


## v1.92.2 (2026-11-05)

### Bug Fixes

- **skills**: Crm-migration reference for cloud verification and checkpoints
  ([#1085](https://github.com/Gharib89/crm/pull/1085),
  [`20c6b06`](https://github.com/Gharib89/crm/commit/20c6b06943e92dcb37e6bc6cc2460c6d5e5ae3f3))

- **skills**: Crm-migration verification page: real requirement kinds, done criteria
  ([#1085](https://github.com/Gharib89/crm/pull/1085),
  [`20c6b06`](https://github.com/Gharib89/crm/commit/20c6b06943e92dcb37e6bc6cc2460c6d5e5ae3f3))


## v1.92.1 (2026-11-05)

### Bug Fixes

- **inventory**: Count an extraction gap once, pin the no-findings bytes
  ([#1084](https://github.com/Gharib89/crm/pull/1084),
  [`daeb77e`](https://github.com/Gharib89/crm/commit/daeb77e88cf89619a77b446888d6cd92791df69c))

- **inventory**: Merge compatibility findings into work packages (packages --findings)
  ([#1084](https://github.com/Gharib89/crm/pull/1084),
  [`daeb77e`](https://github.com/Gharib89/crm/commit/daeb77e88cf89619a77b446888d6cd92791df69c))

- **inventory**: Read findings with utf-8-sig, document --findings in the migration skill
  ([#1084](https://github.com/Gharib89/crm/pull/1084),
  [`daeb77e`](https://github.com/Gharib89/crm/commit/daeb77e88cf89619a77b446888d6cd92791df69c))

- **inventory**: Refuse a findings rule with no rules_hit entry or a wrong type
  ([#1084](https://github.com/Gharib89/crm/pull/1084),
  [`daeb77e`](https://github.com/Gharib89/crm/commit/daeb77e88cf89619a77b446888d6cd92791df69c))

- **inventory**: Satisfy strict pyright in the findings reader
  ([#1084](https://github.com/Gharib89/crm/pull/1084),
  [`daeb77e`](https://github.com/Gharib89/crm/commit/daeb77e88cf89619a77b446888d6cd92791df69c))

### Documentation

- **inventory**: Document packages --findings ([#1084](https://github.com/Gharib89/crm/pull/1084),
  [`daeb77e`](https://github.com/Gharib89/crm/commit/daeb77e88cf89619a77b446888d6cd92791df69c))

### Testing

- **inventory**: Compare golden bytes off Windows only
  ([#1084](https://github.com/Gharib89/crm/pull/1084),
  [`daeb77e`](https://github.com/Gharib89/crm/commit/daeb77e88cf89619a77b446888d6cd92791df69c))


## v1.92.0 (2026-11-05)

### Bug Fixes

- **inventory**: Assess an inventory whose source version is unknown
  ([#1082](https://github.com/Gharib89/crm/pull/1082),
  [`17262f2`](https://github.com/Gharib89/crm/commit/17262f2a931cc71a2aa803833eae186a562f0e7a))

- **inventory**: Match getServerUrl only as a method call
  ([#1082](https://github.com/Gharib89/crm/pull/1082),
  [`17262f2`](https://github.com/Gharib89/crm/commit/17262f2a931cc71a2aa803833eae186a562f0e7a))

### Documentation

- **inventory**: Document crm inventory assess and the clear finding
  ([#1082](https://github.com/Gharib89/crm/pull/1082),
  [`17262f2`](https://github.com/Gharib89/crm/commit/17262f2a931cc71a2aa803833eae186a562f0e7a))

- **inventory**: List assess in the README group row and drop its restated usage
  ([#1082](https://github.com/Gharib89/crm/pull/1082),
  [`17262f2`](https://github.com/Gharib89/crm/commit/17262f2a931cc71a2aa803833eae186a562f0e7a))

- **inventory**: Sharpen the assess wording and label tool-judgment rules
  ([#1082](https://github.com/Gharib89/crm/pull/1082),
  [`17262f2`](https://github.com/Gharib89/crm/commit/17262f2a931cc71a2aa803833eae186a562f0e7a))

### Features

- **inventory**: Crm inventory assess runs compatibility rules shipped as data
  ([#1082](https://github.com/Gharib89/crm/pull/1082),
  [`17262f2`](https://github.com/Gharib89/crm/commit/17262f2a931cc71a2aa803833eae186a562f0e7a))

- **inventory**: Crm inventory assess runs packaged compatibility rules
  ([#1082](https://github.com/Gharib89/crm/pull/1082),
  [`17262f2`](https://github.com/Gharib89/crm/commit/17262f2a931cc71a2aa803833eae186a562f0e7a))

### Testing

- **inventory**: Live extract records assembly isolation and assess covers it
  ([#1082](https://github.com/Gharib89/crm/pull/1082),
  [`17262f2`](https://github.com/Gharib89/crm/commit/17262f2a931cc71a2aa803833eae186a562f0e7a))

- **inventory**: Prove the list-valued field fix end to end
  ([#1082](https://github.com/Gharib89/crm/pull/1082),
  [`17262f2`](https://github.com/Gharib89/crm/commit/17262f2a931cc71a2aa803833eae186a562f0e7a))


## v1.91.0 (2026-11-05)

### Bug Fixes

- **skills**: A partial multi-skill failure names the skills already done
  ([#1081](https://github.com/Gharib89/crm/pull/1081),
  [`7b03e53`](https://github.com/Gharib89/crm/commit/7b03e53fec3053f31738286ec8f14a95c4f58938))

- **skills**: Codex round 1, the five bundle sites and the canonical docs rule
  ([#1081](https://github.com/Gharib89/crm/pull/1081),
  [`7b03e53`](https://github.com/Gharib89/crm/commit/7b03e53fec3053f31738286ec8f14a95c4f58938))

- **skills**: Name the failed skill, and list only skills really removed
  ([#1081](https://github.com/Gharib89/crm/pull/1081),
  [`7b03e53`](https://github.com/Gharib89/crm/commit/7b03e53fec3053f31738286ec8f14a95c4f58938))

- **skills**: Refresh leaves a skill alone when the bundle lacks it
  ([#1081](https://github.com/Gharib89/crm/pull/1081),
  [`7b03e53`](https://github.com/Gharib89/crm/commit/7b03e53fec3053f31738286ec8f14a95c4f58938))

- **skills**: Self-review round 1 for the crm-migration skill
  ([#1081](https://github.com/Gharib89/crm/pull/1081),
  [`7b03e53`](https://github.com/Gharib89/crm/commit/7b03e53fec3053f31738286ec8f14a95c4f58938))

### Documentation

- **skills**: Document --skill and the crm-migration skill
  ([#1081](https://github.com/Gharib89/crm/pull/1081),
  [`7b03e53`](https://github.com/Gharib89/crm/commit/7b03e53fec3053f31738286ec8f14a95c4f58938))

- **skills**: README installs both skills for crm-migration
  ([#1081](https://github.com/Gharib89/crm/pull/1081),
  [`7b03e53`](https://github.com/Gharib89/crm/commit/7b03e53fec3053f31738286ec8f14a95c4f58938))

### Features

- **skills**: Ship the crm-migration skill beside crm
  ([#1081](https://github.com/Gharib89/crm/pull/1081),
  [`7b03e53`](https://github.com/Gharib89/crm/commit/7b03e53fec3053f31738286ec8f14a95c4f58938))


## v1.90.0 (2026-11-05)

### Bug Fixes

- **inventory**: Schema refuses a dot-only evidence path with repeated slashes
  ([#1080](https://github.com/Gharib89/crm/pull/1080),
  [`9e07543`](https://github.com/Gharib89/crm/commit/9e075435c5af22fff9b6f5ea01a29a82bd50cee6))

- **inventory**: Verify refuses an --out hard-linked to an input
  ([#1080](https://github.com/Gharib89/crm/pull/1080),
  [`9e07543`](https://github.com/Gharib89/crm/commit/9e075435c5af22fff9b6f5ea01a29a82bd50cee6))

- **inventory**: Verify refuses an --out that would overwrite an input
  ([#1080](https://github.com/Gharib89/crm/pull/1080),
  [`9e07543`](https://github.com/Gharib89/crm/commit/9e075435c5af22fff9b6f5ea01a29a82bd50cee6))

- **inventory**: Verify refuses NUL and confines evidence to the results folder
  ([#1080](https://github.com/Gharib89/crm/pull/1080),
  [`9e07543`](https://github.com/Gharib89/crm/commit/9e075435c5af22fff9b6f5ea01a29a82bd50cee6))

### Documentation

- **inventory**: Document crm inventory verify and its results file
  ([#1080](https://github.com/Gharib89/crm/pull/1080),
  [`9e07543`](https://github.com/Gharib89/crm/commit/9e075435c5af22fff9b6f5ea01a29a82bd50cee6))

- **skill**: Move the inventory sections to reference/inventory.md
  ([#1080](https://github.com/Gharib89/crm/pull/1080),
  [`9e07543`](https://github.com/Gharib89/crm/commit/9e075435c5af22fff9b6f5ea01a29a82bd50cee6))

- **skill**: Writing-for-agents pass on the inventory verify section
  ([#1080](https://github.com/Gharib89/crm/pull/1080),
  [`9e07543`](https://github.com/Gharib89/crm/commit/9e075435c5af22fff9b6f5ea01a29a82bd50cee6))

- **tests**: Test-map row for inventory verify ([#1080](https://github.com/Gharib89/crm/pull/1080),
  [`9e07543`](https://github.com/Gharib89/crm/commit/9e075435c5af22fff9b6f5ea01a29a82bd50cee6))

### Features

- **inventory**: Crm inventory verify, a completion gate over recorded verification results
  ([#1080](https://github.com/Gharib89/crm/pull/1080),
  [`9e07543`](https://github.com/Gharib89/crm/commit/9e075435c5af22fff9b6f5ea01a29a82bd50cee6))

- **inventory**: Packages returns the packages_sha256 a results file names
  ([#1080](https://github.com/Gharib89/crm/pull/1080),
  [`9e07543`](https://github.com/Gharib89/crm/commit/9e075435c5af22fff9b6f5ea01a29a82bd50cee6))

### Testing

- **inventory**: Write verify evidence fixtures as bytes
  ([#1080](https://github.com/Gharib89/crm/pull/1080),
  [`9e07543`](https://github.com/Gharib89/crm/commit/9e075435c5af22fff9b6f5ea01a29a82bd50cee6))


## v1.89.2 (2026-11-05)

### Bug Fixes

- **legacy**: Filter crm legacy components by solution and entity
  ([#1079](https://github.com/Gharib89/crm/pull/1079),
  [`1f32ac7`](https://github.com/Gharib89/crm/commit/1f32ac7b93ea8d51dbc82267eb2240136f1ab0bc))

- **legacy**: Harden scoped component reads after self-review
  ([#1079](https://github.com/Gharib89/crm/pull/1079),
  [`1f32ac7`](https://github.com/Gharib89/crm/commit/1f32ac7b93ea8d51dbc82267eb2240136f1ab0bc))

- **legacy**: Scope crm legacy components by solution and entity
  ([#1079](https://github.com/Gharib89/crm/pull/1079),
  [`1f32ac7`](https://github.com/Gharib89/crm/commit/1f32ac7b93ea8d51dbc82267eb2240136f1ab0bc))

### Documentation

- **legacy**: Document scoped crm legacy components reads
  ([#1079](https://github.com/Gharib89/crm/pull/1079),
  [`1f32ac7`](https://github.com/Gharib89/crm/commit/1f32ac7b93ea8d51dbc82267eb2240136f1ab0bc))

- **skill**: Fit the scoped legacy components note in the setup.md line cap
  ([#1079](https://github.com/Gharib89/crm/pull/1079),
  [`1f32ac7`](https://github.com/Gharib89/crm/commit/1f32ac7b93ea8d51dbc82267eb2240136f1ab0bc))


## v1.89.1 (2026-11-04)

### Bug Fixes

- **apply**: Forms: adopt the platform's unnamed default tab and section by label
  ([#1078](https://github.com/Gharib89/crm/pull/1078),
  [`62b41df`](https://github.com/Gharib89/crm/commit/62b41df24af8dabbae4fd4f5793027ef45bf8b87))

- **apply**: Forms: adopts the platform's unnamed default tab and section by label
  ([#1078](https://github.com/Gharib89/crm/pull/1078),
  [`62b41df`](https://github.com/Gharib89/crm/commit/62b41df24af8dabbae4fd4f5793027ef45bf8b87))

### Documentation

- **glossary**: Adopt term follows the file's heading shape
  ([#1078](https://github.com/Gharib89/crm/pull/1078),
  [`62b41df`](https://github.com/Gharib89/crm/commit/62b41df24af8dabbae4fd4f5793027ef45bf8b87))

### Refactoring

- **apply**: Name the converge diffs; GLOSSARY term for Adopt
  ([#1078](https://github.com/Gharib89/crm/pull/1078),
  [`62b41df`](https://github.com/Gharib89/crm/commit/62b41df24af8dabbae4fd4f5793027ef45bf8b87))

### Testing

- **apply**: Live e2e for forms: default tab adoption, and docs
  ([#1078](https://github.com/Gharib89/crm/pull/1078),
  [`62b41df`](https://github.com/Gharib89/crm/commit/62b41df24af8dabbae4fd4f5793027ef45bf8b87))


## v1.89.0 (2026-11-04)

### Bug Fixes

- **inventory**: Keep a ribbon or sitemap URL nothing resolves as an unresolved_url unknown
  ([#1077](https://github.com/Gharib89/crm/pull/1077),
  [`d30bc83`](https://github.com/Gharib89/crm/commit/d30bc83dae2f2c2d6410a5b729435c19d8c70421))

- **inventory**: Keep the source map reader's non-empty rule and show gaps in no package
  ([#1077](https://github.com/Gharib89/crm/pull/1077),
  [`d30bc83`](https://github.com/Gharib89/crm/commit/d30bc83dae2f2c2d6410a5b729435c19d8c70421))

- **inventory**: List unknown edges and scenario seeds that fall outside every package
  ([#1077](https://github.com/Gharib89/crm/pull/1077),
  [`d30bc83`](https://github.com/Gharib89/crm/commit/d30bc83dae2f2c2d6410a5b729435c19d8c70421))

- **inventory**: Match form handlers to libraries caselessly; flag a scenario with no expected
  behavior ([#1077](https://github.com/Gharib89/crm/pull/1077),
  [`d30bc83`](https://github.com/Gharib89/crm/commit/d30bc83dae2f2c2d6410a5b729435c19d8c70421))

- **inventory**: Read back a source map holding an empty NuGet version
  ([#1077](https://github.com/Gharib89/crm/pull/1077),
  [`d30bc83`](https://github.com/Gharib89/crm/commit/d30bc83dae2f2c2d6410a5b729435c19d8c70421))

- **inventory**: Skip platform pages behind an on-prem org path prefix
  ([#1077](https://github.com/Gharib89/crm/pull/1077),
  [`d30bc83`](https://github.com/Gharib89/crm/commit/d30bc83dae2f2c2d6410a5b729435c19d8c70421))

- **inventory**: Skip the platform's /userdefined/ pages in ribbon and sitemap URLs
  ([#1077](https://github.com/Gharib89/crm/pull/1077),
  [`d30bc83`](https://github.com/Gharib89/crm/commit/d30bc83dae2f2c2d6410a5b729435c19d8c70421))

### Documentation

- **inventory**: Document crm inventory packages in the how-to, README and crm skill
  ([#1077](https://github.com/Gharib89/crm/pull/1077),
  [`d30bc83`](https://github.com/Gharib89/crm/commit/d30bc83dae2f2c2d6410a5b729435c19d8c70421))

- **skill**: Fit the inventory packages section under the setup.md line cap
  ([#1077](https://github.com/Gharib89/crm/pull/1077),
  [`d30bc83`](https://github.com/Gharib89/crm/commit/d30bc83dae2f2c2d6410a5b729435c19d8c70421))

### Features

- **inventory**: Crm inventory packages groups an inventory into work packages
  ([#1077](https://github.com/Gharib89/crm/pull/1077),
  [`d30bc83`](https://github.com/Gharib89/crm/commit/d30bc83dae2f2c2d6410a5b729435c19d8c70421))

### Testing

- **inventory**: Read the requirement id through its dict so pyright types it
  ([#1077](https://github.com/Gharib89/crm/pull/1077),
  [`d30bc83`](https://github.com/Gharib89/crm/commit/d30bc83dae2f2c2d6410a5b729435c19d8c70421))


## v1.88.0 (2026-11-04)

### Bug Fixes

- **inventory**: Harden map-source scan from self-review round 1
  ([#1074](https://github.com/Gharib89/crm/pull/1074),
  [`5fa3ec6`](https://github.com/Gharib89/crm/commit/5fa3ec636b4453e8850f78eb902e7de4c4f33730))

- **inventory**: Keep C# project build inputs out of unmatched source
  ([#1074](https://github.com/Gharib89/crm/pull/1074),
  [`5fa3ec6`](https://github.com/Gharib89/crm/commit/5fa3ec636b4453e8850f78eb902e7de4c4f33730))

- **inventory**: Keep full copies of a plug-in class in one project ambiguous
  ([#1074](https://github.com/Gharib89/crm/pull/1074),
  [`5fa3ec6`](https://github.com/Gharib89/crm/commit/5fa3ec636b4453e8850f78eb902e7de4c4f33730))

- **inventory**: Match a partial plug-in class split across files
  ([#1074](https://github.com/Gharib89/crm/pull/1074),
  [`5fa3ec6`](https://github.com/Gharib89/crm/commit/5fa3ec636b4453e8850f78eb902e7de4c4f33730))

- **inventory**: Skip plug-in interfaces and fold re-cased outside references
  ([#1074](https://github.com/Gharib89/crm/pull/1074),
  [`5fa3ec6`](https://github.com/Gharib89/crm/commit/5fa3ec636b4453e8850f78eb902e7de4c4f33730))

- **inventory**: Word the several-files ambiguous reason
  ([#1074](https://github.com/Gharib89/crm/pull/1074),
  [`5fa3ec6`](https://github.com/Gharib89/crm/commit/5fa3ec636b4453e8850f78eb902e7de4c4f33730))

### Documentation

- **inventory**: Document crm inventory map-source and the source map
  ([#1074](https://github.com/Gharib89/crm/pull/1074),
  [`5fa3ec6`](https://github.com/Gharib89/crm/commit/5fa3ec636b4453e8850f78eb902e7de4c4f33730))

### Features

- **inventory**: Crm inventory map-source against an application repository
  ([#1074](https://github.com/Gharib89/crm/pull/1074),
  [`5fa3ec6`](https://github.com/Gharib89/crm/commit/5fa3ec636b4453e8850f78eb902e7de4c4f33730))


## v1.87.0 (2026-11-04)

### Bug Fixes

- **inventory**: A key a gap names stays not_comparable when nothing else differs
  ([#1073](https://github.com/Gharib89/crm/pull/1073),
  [`5fcb0ed`](https://github.com/Gharib89/crm/commit/5fcb0edcac294b60fe567f8738ee2cce03fe5113))

- **inventory**: Name both sides' gaps in a diff reason and pin the one-sided gap rule
  ([#1073](https://github.com/Gharib89/crm/pull/1073),
  [`5fcb0ed`](https://github.com/Gharib89/crm/commit/5fcb0edcac294b60fe567f8738ee2cce03fe5113))

- **inventory**: Narrow the diff's gap rule, list incomplete kinds, keep origin symmetric
  ([#1073](https://github.com/Gharib89/crm/pull/1073),
  [`5fcb0ed`](https://github.com/Gharib89/crm/commit/5fcb0edcac294b60fe567f8738ee2cce03fe5113))

### Documentation

- **inventory**: Document crm inventory diff and the LOCAL_VERBS gate entry
  ([#1073](https://github.com/Gharib89/crm/pull/1073),
  [`5fcb0ed`](https://github.com/Gharib89/crm/commit/5fcb0edcac294b60fe567f8738ee2cce03fe5113))

- **inventory**: The offline inventory diff also runs on a crm2011 profile
  ([#1073](https://github.com/Gharib89/crm/pull/1073),
  [`5fcb0ed`](https://github.com/Gharib89/crm/commit/5fcb0edcac294b60fe567f8738ee2cce03fe5113))

### Features

- **inventory**: Crm inventory diff across migration stages
  ([#1073](https://github.com/Gharib89/crm/pull/1073),
  [`5fcb0ed`](https://github.com/Gharib89/crm/commit/5fcb0edcac294b60fe567f8738ee2cce03fe5113))


## v1.86.0 (2026-11-04)

### Bug Fixes

- **inventory**: Give ambiguous id-less records distinct artifact files
  ([#1071](https://github.com/Gharib89/crm/pull/1071),
  [`06ae9c8`](https://github.com/Gharib89/crm/commit/06ae9c8ab3b16dbf14ed6a43152748d6aed97538))

- **inventory**: Include the global option sets among the kinds a short scope marks
  ([#1071](https://github.com/Gharib89/crm/pull/1071),
  [`06ae9c8`](https://github.com/Gharib89/crm/commit/06ae9c8ab3b16dbf14ed6a43152748d6aed97538))

- **inventory**: Keep a member entity's relationships in a solution scope, test the disk assembly
  gap ([#1071](https://github.com/Gharib89/crm/pull/1071),
  [`06ae9c8`](https://github.com/Gharib89/crm/commit/06ae9c8ab3b16dbf14ed6a43152748d6aed97538))

- **inventory**: Keep a scoped run's unrecorded-row gaps in scope, and drop repeated --solution
  names ([#1071](https://github.com/Gharib89/crm/pull/1071),
  [`06ae9c8`](https://github.com/Gharib89/crm/commit/06ae9c8ab3b16dbf14ed6a43152748d6aed97538))

- **inventory**: Keep builder key errors loud, and name unkeyed rows in the unresolved gap reason
  ([#1071](https://github.com/Gharib89/crm/pull/1071),
  [`06ae9c8`](https://github.com/Gharib89/crm/commit/06ae9c8ab3b16dbf14ed6a43152748d6aed97538))

- **inventory**: Keep the scope docstring and ribbon gap wording to what was measured
  ([#1071](https://github.com/Gharib89/crm/pull/1071),
  [`06ae9c8`](https://github.com/Gharib89/crm/commit/06ae9c8ab3b16dbf14ed6a43152748d6aed97538))

- **inventory**: Key each v9 app sitemap by its unique name
  ([#1071](https://github.com/Gharib89/crm/pull/1071),
  [`06ae9c8`](https://github.com/Gharib89/crm/commit/06ae9c8ab3b16dbf14ed6a43152748d6aed97538))

- **inventory**: Leave the solution records complete when only the membership read falls short
  ([#1071](https://github.com/Gharib89/crm/pull/1071),
  [`06ae9c8`](https://github.com/Gharib89/crm/commit/06ae9c8ab3b16dbf14ed6a43152748d6aed97538))

- **inventory**: Mark every scoped kind incomplete when the scope reads fall short
  ([#1071](https://github.com/Gharib89/crm/pull/1071),
  [`06ae9c8`](https://github.com/Gharib89/crm/commit/06ae9c8ab3b16dbf14ed6a43152748d6aed97538))

- **inventory**: Mark the other scope kind too when one scope read falls short
  ([#1071](https://github.com/Gharib89/crm/pull/1071),
  [`06ae9c8`](https://github.com/Gharib89/crm/commit/06ae9c8ab3b16dbf14ed6a43152748d6aed97538))

- **inventory**: Name the ribbon guard for what it checks and correct its docs
  ([#1071](https://github.com/Gharib89/crm/pull/1071),
  [`06ae9c8`](https://github.com/Gharib89/crm/commit/06ae9c8ab3b16dbf14ed6a43152748d6aed97538))

- **inventory**: Pass no owner for orphaned plug-in type, step and image rows
  ([#1071](https://github.com/Gharib89/crm/pull/1071),
  [`06ae9c8`](https://github.com/Gharib89/crm/commit/06ae9c8ab3b16dbf14ed6a43152748d6aed97538))

- **inventory**: Record a row the key contract cannot hold as a gap instead of failing the run
  ([#1071](https://github.com/Gharib89/crm/pull/1071),
  [`06ae9c8`](https://github.com/Gharib89/crm/commit/06ae9c8ab3b16dbf14ed6a43152748d6aed97538))

- **inventory**: Record the ribbon of an entity with no collection label as a gap
  ([#1071](https://github.com/Gharib89/crm/pull/1071),
  [`06ae9c8`](https://github.com/Gharib89/crm/commit/06ae9c8ab3b16dbf14ed6a43152748d6aed97538))

- **inventory**: Scope shell entity members, match solution names case-insensitively, and flag
  entity-detail kinds when the entity list fails
  ([#1071](https://github.com/Gharib89/crm/pull/1071),
  [`06ae9c8`](https://github.com/Gharib89/crm/commit/06ae9c8ab3b16dbf14ed6a43152748d6aed97538))

### Documentation

- **claude**: Require writing-for-agents from every session that edits a skill
  ([#1069](https://github.com/Gharib89/crm/pull/1069),
  [`e2ccc64`](https://github.com/Gharib89/crm/commit/e2ccc64b8d984a65677bd38c6aebbdfeb19f2a92))

- **inventory**: Document the v9 extract and --solution, add its live e2e test
  ([#1071](https://github.com/Gharib89/crm/pull/1071),
  [`06ae9c8`](https://github.com/Gharib89/crm/commit/06ae9c8ab3b16dbf14ed6a43152748d6aed97538))

- **inventory**: Name the key-field discriminator in artifact_path's docstring
  ([#1071](https://github.com/Gharib89/crm/pull/1071),
  [`06ae9c8`](https://github.com/Gharib89/crm/commit/06ae9c8ab3b16dbf14ed6a43152748d6aed97538))

- **inventory**: Say a scoped run leaves out every untied plug-in row
  ([#1071](https://github.com/Gharib89/crm/pull/1071),
  [`06ae9c8`](https://github.com/Gharib89/crm/commit/06ae9c8ab3b16dbf14ed6a43152748d6aed97538))

- **inventory**: Separate the message-less step from the scoped orphan rows
  ([#1071](https://github.com/Gharib89/crm/pull/1071),
  [`06ae9c8`](https://github.com/Gharib89/crm/commit/06ae9c8ab3b16dbf14ed6a43152748d6aed97538))

- **skill**: Drop the inventory bullet that restated --help
  ([#1071](https://github.com/Gharib89/crm/pull/1071),
  [`06ae9c8`](https://github.com/Gharib89/crm/commit/06ae9c8ab3b16dbf14ed6a43152748d6aed97538))

### Features

- **inventory**: Crm inventory extract for v9 on-prem and cloud profiles
  ([#1071](https://github.com/Gharib89/crm/pull/1071),
  [`06ae9c8`](https://github.com/Gharib89/crm/commit/06ae9c8ab3b16dbf14ed6a43152748d6aed97538))

### Refactoring

- **inventory**: Catch only key-field value errors with a KeyFieldValueError subclass
  ([#1071](https://github.com/Gharib89/crm/pull/1071),
  [`06ae9c8`](https://github.com/Gharib89/crm/commit/06ae9c8ab3b16dbf14ed6a43152748d6aed97538))

- **inventory**: Keep the relationship-sides constant with the module's other constants
  ([#1071](https://github.com/Gharib89/crm/pull/1071),
  [`06ae9c8`](https://github.com/Gharib89/crm/commit/06ae9c8ab3b16dbf14ed6a43152748d6aed97538))


## v1.85.0 (2026-11-04)

### Bug Fixes

- **inventory**: Inventory extract success envelope names its profile and url
  ([#1068](https://github.com/Gharib89/crm/pull/1068),
  [`d1dfa01`](https://github.com/Gharib89/crm/commit/d1dfa01c6a62aa68d43a91b644b018e7db0e405b))

- **inventory**: Review round 1: no-profile errors, a live extraction that must complete
  ([#1068](https://github.com/Gharib89/crm/pull/1068),
  [`d1dfa01`](https://github.com/Gharib89/crm/commit/d1dfa01c6a62aa68d43a91b644b018e7db0e405b))

- **inventory**: Review round 2: a failed source read is a manifest gap
  ([#1068](https://github.com/Gharib89/crm/pull/1068),
  [`d1dfa01`](https://github.com/Gharib89/crm/commit/d1dfa01c6a62aa68d43a91b644b018e7db0e405b))

- **inventory**: Self-review round 1: source errors, write failures, bad ribbons, stale artifacts
  ([#1068](https://github.com/Gharib89/crm/pull/1068),
  [`d1dfa01`](https://github.com/Gharib89/crm/commit/d1dfa01c6a62aa68d43a91b644b018e7db0e405b))

- **inventory**: Self-review round 2: damaged ribbon entries, unreadable --out, braced GUIDs
  ([#1068](https://github.com/Gharib89/crm/pull/1068),
  [`d1dfa01`](https://github.com/Gharib89/crm/commit/d1dfa01c6a62aa68d43a91b644b018e7db0e405b))

- **inventory**: Skip ribbon reads for entities with no display label
  ([#1068](https://github.com/Gharib89/crm/pull/1068),
  [`d1dfa01`](https://github.com/Gharib89/crm/commit/d1dfa01c6a62aa68d43a91b644b018e7db0e405b))

### Documentation

- **adr**: List the migration skill in the plugin manifest (ADR 0033)
  ([#1061](https://github.com/Gharib89/crm/pull/1061),
  [`44d3de2`](https://github.com/Gharib89/crm/commit/44d3de2582f45ad480ba781ab158aae9b2f6d8f7))

- **adr**: Name the planned assess verb without a runnable crm example
  ([#1061](https://github.com/Gharib89/crm/pull/1061),
  [`44d3de2`](https://github.com/Gharib89/crm/commit/44d3de2582f45ad480ba781ab158aae9b2f6d8f7))

- **adr**: Record the second shipped skill and compatibility rules as data (ADR 0033)
  ([#1061](https://github.com/Gharib89/crm/pull/1061),
  [`44d3de2`](https://github.com/Gharib89/crm/commit/44d3de2582f45ad480ba781ab158aae9b2f6d8f7))

- **inventory**: Crm inventory extract, legacy dependencies and export-solution
  ([#1068](https://github.com/Gharib89/crm/pull/1068),
  [`d1dfa01`](https://github.com/Gharib89/crm/commit/d1dfa01c6a62aa68d43a91b644b018e7db0e405b))

### Features

- **inventory**: Crm inventory extract for CRM 2011 orgs, with dependency reads and solution export
  ([#1068](https://github.com/Gharib89/crm/pull/1068),
  [`d1dfa01`](https://github.com/Gharib89/crm/commit/d1dfa01c6a62aa68d43a91b644b018e7db0e405b))

- **inventory**: Crm inventory extract for crm2011 profiles, checkpointed and resumable
  ([#1068](https://github.com/Gharib89/crm/pull/1068),
  [`d1dfa01`](https://github.com/Gharib89/crm/commit/d1dfa01c6a62aa68d43a91b644b018e7db0e405b))

- **legacy**: CRM 2011 dependency reads, solution export and ribbon reads
  ([#1068](https://github.com/Gharib89/crm/pull/1068),
  [`d1dfa01`](https://github.com/Gharib89/crm/commit/d1dfa01c6a62aa68d43a91b644b018e7db0e405b))

### Testing

- **inventory**: Fold credential forms as bytes, escape quotes too
  ([#1068](https://github.com/Gharib89/crm/pull/1068),
  [`d1dfa01`](https://github.com/Gharib89/crm/commit/d1dfa01c6a62aa68d43a91b644b018e7db0e405b))

- **inventory**: Scan e2e output for escaped credentials too
  ([#1068](https://github.com/Gharib89/crm/pull/1068),
  [`d1dfa01`](https://github.com/Gharib89/crm/commit/d1dfa01c6a62aa68d43a91b644b018e7db0e405b))

- **legacy**: Live e2e for legacy dependencies, export-solution and inventory extract
  ([#1068](https://github.com/Gharib89/crm/pull/1068),
  [`d1dfa01`](https://github.com/Gharib89/crm/commit/d1dfa01c6a62aa68d43a91b644b018e7db0e405b))


## v1.84.0 (2026-11-04)

### Bug Fixes

- **inventory**: Codex round 1: RFC 3339 extracted_at, equal binary hashes, malformed UTF-8 as
  InventoryError ([#1056](https://github.com/Gharib89/crm/pull/1056),
  [`2b40b41`](https://github.com/Gharib89/crm/commit/2b40b419fa22b1f37d5aac04f032376e4022fec1))

- **inventory**: Self-review round 1: typed key parts, dotted names, URL scheme, sorted errors,
  glossary names ([#1056](https://github.com/Gharib89/crm/pull/1056),
  [`2b40b41`](https://github.com/Gharib89/crm/commit/2b40b419fa22b1f37d5aac04f032376e4022fec1))

- **inventory**: Self-review round 2: reader and schema agree on empty nullable parts, defined
  fields and URL scheme case ([#1056](https://github.com/Gharib89/crm/pull/1056),
  [`2b40b41`](https://github.com/Gharib89/crm/commit/2b40b419fa22b1f37d5aac04f032376e4022fec1))

- **inventory**: Self-review round 3: reader matches the schema's org_url pattern, no urlsplit
  ValueError escape ([#1056](https://github.com/Gharib89/crm/pull/1056),
  [`2b40b41`](https://github.com/Gharib89/crm/commit/2b40b419fa22b1f37d5aac04f032376e4022fec1))

### Documentation

- **inventory**: Reference page for manifest v1 and the read-path reuse record
  ([#1056](https://github.com/Gharib89/crm/pull/1056),
  [`2b40b41`](https://github.com/Gharib89/crm/commit/2b40b419fa22b1f37d5aac04f032376e4022fec1))

### Features

- **inventory**: Inventory manifest schema v1, sample manifests and the read-path reuse record
  ([#1056](https://github.com/Gharib89/crm/pull/1056),
  [`2b40b41`](https://github.com/Gharib89/crm/commit/2b40b419fa22b1f37d5aac04f032376e4022fec1))

- **inventory**: Manifest v1 records, component keys, reader and deterministic writer
  ([#1056](https://github.com/Gharib89/crm/pull/1056),
  [`2b40b41`](https://github.com/Gharib89/crm/commit/2b40b419fa22b1f37d5aac04f032376e4022fec1))

- **inventory**: Restore the core bodies after the red proof
  ([#1056](https://github.com/Gharib89/crm/pull/1056),
  [`2b40b41`](https://github.com/Gharib89/crm/commit/2b40b419fa22b1f37d5aac04f032376e4022fec1))

- **inventory**: Ship the v1 JSON Schema with legacy, v9 and cloud sample inventories
  ([#1056](https://github.com/Gharib89/crm/pull/1056),
  [`2b40b41`](https://github.com/Gharib89/crm/commit/2b40b419fa22b1f37d5aac04f032376e4022fec1))

### Testing

- **inventory**: Stub the core bodies to prove the tests red
  ([#1056](https://github.com/Gharib89/crm/pull/1056),
  [`2b40b41`](https://github.com/Gharib89/crm/commit/2b40b419fa22b1f37d5aac04f032376e4022fec1))


## v1.83.0 (2026-11-04)

### Bug Fixes

- **legacy**: An auth or transport failure stops the read, not each item
  ([#1055](https://github.com/Gharib89/crm/pull/1055),
  [`929ec56`](https://github.com/Gharib89/crm/commit/929ec56cc6db84c7048de9cd8b4760f6649dbd1e))

- **legacy**: No connection identity on a partial-failure envelope
  ([#1055](https://github.com/Gharib89/crm/pull/1055),
  [`929ec56`](https://github.com/Gharib89/crm/commit/929ec56cc6db84c7048de9cd8b4760f6649dbd1e))

- **legacy**: Self-review round 1 fixes ([#1055](https://github.com/Gharib89/crm/pull/1055),
  [`929ec56`](https://github.com/Gharib89/crm/commit/929ec56cc6db84c7048de9cd8b4760f6649dbd1e))

- **legacy**: Self-review round 2 fixes ([#1055](https://github.com/Gharib89/crm/pull/1055),
  [`929ec56`](https://github.com/Gharib89/crm/commit/929ec56cc6db84c7048de9cd8b4760f6649dbd1e))

### Documentation

- **legacy**: Metadata and components reads ([#1055](https://github.com/Gharib89/crm/pull/1055),
  [`929ec56`](https://github.com/Gharib89/crm/commit/929ec56cc6db84c7048de9cd8b4760f6649dbd1e))

### Features

- **legacy**: Allowlist metadata reads, paged RetrieveMultiple and typed records
  ([#1055](https://github.com/Gharib89/crm/pull/1055),
  [`929ec56`](https://github.com/Gharib89/crm/commit/929ec56cc6db84c7048de9cd8b4760f6649dbd1e))

- **legacy**: Crm legacy metadata and components, paged and continue-and-report
  ([#1055](https://github.com/Gharib89/crm/pull/1055),
  [`929ec56`](https://github.com/Gharib89/crm/commit/929ec56cc6db84c7048de9cd8b4760f6649dbd1e))

- **legacy**: Paged CRM 2011 metadata and component reads
  ([#1055](https://github.com/Gharib89/crm/pull/1055),
  [`929ec56`](https://github.com/Gharib89/crm/commit/929ec56cc6db84c7048de9cd8b4760f6649dbd1e))

### Testing

- **legacy**: An unwritable payload or --out dir fails cleanly
  ([#1055](https://github.com/Gharib89/crm/pull/1055),
  [`929ec56`](https://github.com/Gharib89/crm/commit/929ec56cc6db84c7048de9cd8b4760f6649dbd1e))

- **legacy**: Live e2e for metadata and components reads
  ([#1055](https://github.com/Gharib89/crm/pull/1055),
  [`929ec56`](https://github.com/Gharib89/crm/commit/929ec56cc6db84c7048de9cd8b4760f6649dbd1e))

- **legacy**: Narrow Optional XML lookups for pyright
  ([#1055](https://github.com/Gharib89/crm/pull/1055),
  [`929ec56`](https://github.com/Gharib89/crm/commit/929ec56cc6db84c7048de9cd8b4760f6649dbd1e))

- **legacy**: Undecodable web resource content fails its kind only
  ([#1055](https://github.com/Gharib89/crm/pull/1055),
  [`929ec56`](https://github.com/Gharib89/crm/commit/929ec56cc6db84c7048de9cd8b4760f6649dbd1e))


## v1.82.0 (2026-11-04)

### Bug Fixes

- **legacy**: A bad --auth-scheme is a usage error, a TLS certificate failure is not retried
  ([#1054](https://github.com/Gharib89/crm/pull/1054),
  [`fcb270f`](https://github.com/Gharib89/crm/commit/fcb270fc4ba6d741ab7514ed6ded3b3c6a4ff565))

- **legacy**: Classify SOAP client faults as non-retryable, name the active profile in a 401 hint
  ([#1054](https://github.com/Gharib89/crm/pull/1054),
  [`fcb270f`](https://github.com/Gharib89/crm/commit/fcb270fc4ba6d741ab7514ed6ded3b3c6a4ff565))

- **legacy**: Dotted SOAP Client fault codes, per-invocation legacy profile name
  ([#1054](https://github.com/Gharib89/crm/pull/1054),
  [`fcb270f`](https://github.com/Gharib89/crm/commit/fcb270fc4ba6d741ab7514ed6ded3b3c6a4ff565))

- **legacy**: Emit connection meta only in JSON mode
  ([#1054](https://github.com/Gharib89/crm/pull/1054),
  [`fcb270f`](https://github.com/Gharib89/crm/commit/fcb270fc4ba6d741ab7514ed6ded3b3c6a4ff565))

- **legacy**: Refuse a non-NTLM --auth-scheme before any secret lookup
  ([#1054](https://github.com/Gharib89/crm/pull/1054),
  [`fcb270f`](https://github.com/Gharib89/crm/commit/fcb270fc4ba6d741ab7514ed6ded3b3c6a4ff565))

- **legacy**: Self-review round 1 fixes ([#1054](https://github.com/Gharib89/crm/pull/1054),
  [`fcb270f`](https://github.com/Gharib89/crm/commit/fcb270fc4ba6d741ab7514ed6ded3b3c6a4ff565))

- **legacy**: Self-review round 2 fixes ([#1054](https://github.com/Gharib89/crm/pull/1054),
  [`fcb270f`](https://github.com/Gharib89/crm/commit/fcb270fc4ba6d741ab7514ed6ded3b3c6a4ff565))

- **legacy**: Wrap every requests failure, read the SOAP media type case-insensitively
  ([#1054](https://github.com/Gharib89/crm/pull/1054),
  [`fcb270f`](https://github.com/Gharib89/crm/commit/fcb270fc4ba6d741ab7514ed6ded3b3c6a4ff565))

### Documentation

- **adr**: Key plug-in types by assembly; name the term migration inventory
  ([#1047](https://github.com/Gharib89/crm/pull/1047),
  [`42be84c`](https://github.com/Gharib89/crm/commit/42be84c3f34bbe6972aeb5dd2cb186790e1576a7))

- **adr**: Note ADR 0032's SOAP producer is the ADR 0003 exception
  ([#1047](https://github.com/Gharib89/crm/pull/1047),
  [`42be84c`](https://github.com/Gharib89/crm/commit/42be84c3f34bbe6972aeb5dd2cb186790e1576a7))

- **adr**: Record the inventory contract (ADR 0032) and its glossary terms
  ([#1047](https://github.com/Gharib89/crm/pull/1047),
  [`42be84c`](https://github.com/Gharib89/crm/commit/42be84c3f34bbe6972aeb5dd2cb186790e1576a7))

- **adr**: Say migration inventory throughout ADR 0032
  ([#1047](https://github.com/Gharib89/crm/pull/1047),
  [`42be84c`](https://github.com/Gharib89/crm/commit/42be84c3f34bbe6972aeb5dd2cb186790e1576a7))

- **legacy**: ADR 0031, how-to, glossary, skill and TEST.md for crm legacy
  ([#1054](https://github.com/Gharib89/crm/pull/1054),
  [`fcb270f`](https://github.com/Gharib89/crm/commit/fcb270fc4ba6d741ab7514ed6ded3b3c6a4ff565))

### Features

- **legacy**: Crm legacy whoami and version commands
  ([#1054](https://github.com/Gharib89/crm/pull/1054),
  [`fcb270f`](https://github.com/Gharib89/crm/commit/fcb270fc4ba6d741ab7514ed6ded3b3c6a4ff565))

- **legacy**: Crm2011 profile marker, detected by profile add, always read-only
  ([#1054](https://github.com/Gharib89/crm/pull/1054),
  [`fcb270f`](https://github.com/Gharib89/crm/commit/fcb270fc4ba6d741ab7514ed6ded3b3c6a4ff565))

- **legacy**: Read-only CRM 2011 SOAP transport with a request allowlist
  ([#1054](https://github.com/Gharib89/crm/pull/1054),
  [`fcb270f`](https://github.com/Gharib89/crm/commit/fcb270fc4ba6d741ab7514ed6ded3b3c6a4ff565))

- **legacy**: Read-only CRM 2011 SOAP transport, allowlist and crm legacy whoami/version
  ([#1054](https://github.com/Gharib89/crm/pull/1054),
  [`fcb270f`](https://github.com/Gharib89/crm/commit/fcb270fc4ba6d741ab7514ed6ded3b3c6a4ff565))


## v1.81.11 (2026-11-02)

### Bug Fixes

- **install**: Pin --python 3.14 in install.ps1's uv fallback hint
  ([#1042](https://github.com/Gharib89/crm/pull/1042),
  [`576fa32`](https://github.com/Gharib89/crm/commit/576fa32ee0e8cc332cc323061367554848d56196))

### Testing

- **install**: Check install.ps1's uv hint against every page showing it
  ([#1042](https://github.com/Gharib89/crm/pull/1042),
  [`576fa32`](https://github.com/Gharib89/crm/commit/576fa32ee0e8cc332cc323061367554848d56196))


## v1.81.10 (2026-11-02)

### Bug Fixes

- **self-update**: Address self-review round 1 ([#1040](https://github.com/Gharib89/crm/pull/1040),
  [`1a0b295`](https://github.com/Gharib89/crm/commit/1a0b29569c8968b89c3f5dc61da73113f41d7a6f))

- **self-update**: Pin the running Python on the uv-tool upgrade
  ([#1040](https://github.com/Gharib89/crm/pull/1040),
  [`1a0b295`](https://github.com/Gharib89/crm/commit/1a0b29569c8968b89c3f5dc61da73113f41d7a6f))

- **self-update**: Pin the running Python on uv-tool upgrades
  ([#1040](https://github.com/Gharib89/crm/pull/1040),
  [`1a0b295`](https://github.com/Gharib89/crm/commit/1a0b29569c8968b89c3f5dc61da73113f41d7a6f))

### Chores

- Set up this repo for Ship ([#1032](https://github.com/Gharib89/crm/pull/1032),
  [`70b8bd0`](https://github.com/Gharib89/crm/commit/70b8bd08b343957c8ad5a5aa610e78e2ac72835b))

- **ci**: Pin claude-code-action v1.0.244 in the Claude review
  ([#1029](https://github.com/Gharib89/crm/pull/1029),
  [`210692b`](https://github.com/Gharib89/crm/commit/210692b5cd2f6b64b152207bf7da7cc164f9f4fe))

- **harness**: Cloud proof at 29f821bd1217877ed071eec5e5d1c31c5a768c1b
  ([#1032](https://github.com/Gharib89/crm/pull/1032),
  [`70b8bd0`](https://github.com/Gharib89/crm/commit/70b8bd08b343957c8ad5a5aa610e78e2ac72835b))

- **harness**: Cloud proof at 5ad0f5e4d5fba86dea99e9c5ee1aaad00d7dad42
  ([#1029](https://github.com/Gharib89/crm/pull/1029),
  [`210692b`](https://github.com/Gharib89/crm/commit/210692b5cd2f6b64b152207bf7da7cc164f9f4fe))

- **harness**: Honor CLOUD_SHIP_PYTHON in the cloud setup, document local ShellCheck
  ([#1029](https://github.com/Gharib89/crm/pull/1029),
  [`210692b`](https://github.com/Gharib89/crm/commit/210692b5cd2f6b64b152207bf7da7cc164f9f4fe))

- **harness**: Re-run setup-harness 0.10.0 ([#1029](https://github.com/Gharib89/crm/pull/1029),
  [`210692b`](https://github.com/Gharib89/crm/commit/210692b5cd2f6b64b152207bf7da7cc164f9f4fe))

- **harness**: Rebuild an unusable venv in the cloud setup
  ([#1029](https://github.com/Gharib89/crm/pull/1029),
  [`210692b`](https://github.com/Gharib89/crm/commit/210692b5cd2f6b64b152207bf7da7cc164f9f4fe))

- **harness**: Refresh check.sh, pyright launcher, LSP guidance and uv pin
  ([#1032](https://github.com/Gharib89/crm/pull/1032),
  [`70b8bd0`](https://github.com/Gharib89/crm/commit/70b8bd08b343957c8ad5a5aa610e78e2ac72835b))

- **merge-gate**: Drop Copilot, sweep Codex threads
  ([#1029](https://github.com/Gharib89/crm/pull/1029),
  [`210692b`](https://github.com/Gharib89/crm/commit/210692b5cd2f6b64b152207bf7da7cc164f9f4fe))

- **ship**: Build gitleaks 8.30.1 from the Go proxy in the cloud bootstrap
  ([#1029](https://github.com/Gharib89/crm/pull/1029),
  [`210692b`](https://github.com/Gharib89/crm/commit/210692b5cd2f6b64b152207bf7da7cc164f9f4fe))

- **ship**: Merge on a clean gate ([#1031](https://github.com/Gharib89/crm/pull/1031),
  [`69913de`](https://github.com/Gharib89/crm/commit/69913defa12fc810c861c7d356e253d3be9eca53))

- **ship**: Review with Codex, Claude Code as its fallback, each capped at 2
  ([#1029](https://github.com/Gharib89/crm/pull/1029),
  [`210692b`](https://github.com/Gharib89/crm/commit/210692b5cd2f6b64b152207bf7da7cc164f9f4fe))

- **skills**: Install setup-matt-pocock-skills, refresh derived skills
  ([#1032](https://github.com/Gharib89/crm/pull/1032),
  [`70b8bd0`](https://github.com/Gharib89/crm/commit/70b8bd08b343957c8ad5a5aa610e78e2ac72835b))

- **skills**: Refresh derived skills ([#1039](https://github.com/Gharib89/crm/pull/1039),
  [`44097f1`](https://github.com/Gharib89/crm/commit/44097f17b0afe400a57f27e1c76507fcc50a9e78))

- **skills**: Refresh derived skills ([#1030](https://github.com/Gharib89/crm/pull/1030),
  [`29931cd`](https://github.com/Gharib89/crm/commit/29931cd84992f5eafb5ff1523103713884ae8306))

- **skills**: Refresh derived skills ([#1029](https://github.com/Gharib89/crm/pull/1029),
  [`210692b`](https://github.com/Gharib89/crm/commit/210692b5cd2f6b64b152207bf7da7cc164f9f4fe))

- **skills**: Refresh derived skills, review with Codex
  ([#1029](https://github.com/Gharib89/crm/pull/1029),
  [`210692b`](https://github.com/Gharib89/crm/commit/210692b5cd2f6b64b152207bf7da7cc164f9f4fe))

- **skills**: Stop vendoring codebase-design, it is lock-recorded now
  ([#1039](https://github.com/Gharib89/crm/pull/1039),
  [`44097f1`](https://github.com/Gharib89/crm/commit/44097f17b0afe400a57f27e1c76507fcc50a9e78))

### Documentation

- Install crm on Windows through uv with a pinned Python
  ([#1040](https://github.com/Gharib89/crm/pull/1040),
  [`1a0b295`](https://github.com/Gharib89/crm/commit/1a0b29569c8968b89c3f5dc61da73113f41d7a6f))

- Rewrap the README self-update bullet ([#1040](https://github.com/Gharib89/crm/pull/1040),
  [`1a0b295`](https://github.com/Gharib89/crm/commit/1a0b29569c8968b89c3f5dc61da73113f41d7a6f))

- **agents**: Frontier query reads subIssues and blockedBy through gh issue view
  ([#1032](https://github.com/Gharib89/crm/pull/1032),
  [`70b8bd0`](https://github.com/Gharib89/crm/commit/70b8bd08b343957c8ad5a5aa610e78e2ac72835b))

- **agents**: Refresh issue-tracker and domain docs to the pinned templates
  ([#1032](https://github.com/Gharib89/crm/pull/1032),
  [`70b8bd0`](https://github.com/Gharib89/crm/commit/70b8bd08b343957c8ad5a5aa610e78e2ac72835b))

- **e2e**: Record the 2026-11-01 cloud e2e org rebuild
  ([#1037](https://github.com/Gharib89/crm/pull/1037),
  [`d6270fd`](https://github.com/Gharib89/crm/commit/d6270fda1dcdea83595d3fcba753407d5bf649e1))

### Testing

- **self-update**: Patch version_info with a tuple, not a namespace
  ([#1040](https://github.com/Gharib89/crm/pull/1040),
  [`1a0b295`](https://github.com/Gharib89/crm/commit/1a0b29569c8968b89c3f5dc61da73113f41d7a6f))


## v1.81.9 (2026-10-03)

### Bug Fixes

- **gate**: Report check unavailable without a venv; name the real gate keys
  ([#1028](https://github.com/Gharib89/crm/pull/1028),
  [`7ee1c13`](https://github.com/Gharib89/crm/commit/7ee1c1384960b25609fd45e86e6d8f91e05dc4ad))

### Chores

- **gate**: Run the local gate over check.sh full
  ([#1028](https://github.com/Gharib89/crm/pull/1028),
  [`7ee1c13`](https://github.com/Gharib89/crm/commit/7ee1c1384960b25609fd45e86e6d8f91e05dc4ad))

- **skills**: Refresh derived skills ([#1026](https://github.com/Gharib89/crm/pull/1026),
  [`623c09f`](https://github.com/Gharib89/crm/commit/623c09f543e0aa19ed532de42c95c99d69a86fbd))

### Documentation

- Clarify the github.com allowlist rationale ([#1028](https://github.com/Gharib89/crm/pull/1028),
  [`7ee1c13`](https://github.com/Gharib89/crm/commit/7ee1c1384960b25609fd45e86e6d8f91e05dc4ad))

- Describe the gate over check.sh full; drop the bootstrap's actionlint
  ([#1028](https://github.com/Gharib89/crm/pull/1028),
  [`7ee1c13`](https://github.com/Gharib89/crm/commit/7ee1c1384960b25609fd45e86e6d8f91e05dc4ad))


## v1.81.8 (2026-10-02)

### Bug Fixes

- **hooks**: Check command strings handed to bash -c, sh -c, env and eval
  ([#1025](https://github.com/Gharib89/crm/pull/1025),
  [`ed7587a`](https://github.com/Gharib89/crm/commit/ed7587aa439c4dce4e6657ab5bc6608b1fcea436))

### Chores

- **evals**: Default the skill-eval runner to agent-cloud only
  ([#1022](https://github.com/Gharib89/crm/pull/1022),
  [`714495a`](https://github.com/Gharib89/crm/commit/714495a9e79db684d99c9581122bd6637076a6fa))

### Refactoring

- Reword "forced-real" comments to the reads-execute rule
  ([#1024](https://github.com/Gharib89/crm/pull/1024),
  [`2157282`](https://github.com/Gharib89/crm/commit/2157282eba4f3f6a818c6b4081751e8a2aa51917))

### Testing

- Join the background-check thread so it cannot write into the next test
  ([#1023](https://github.com/Gharib89/crm/pull/1023),
  [`8be96a0`](https://github.com/Gharib89/crm/commit/8be96a03483ac7f29ff05d8152a7b1dc64786a77))


## v1.81.7 (2026-10-02)

### Bug Fixes

- **hooks**: Catch function-form shadowing and substitution-spanning heredocs
  ([#1021](https://github.com/Gharib89/crm/pull/1021),
  [`460ed4f`](https://github.com/Gharib89/crm/commit/460ed4f14bbe890f39d3deefc758404f10089414))

- **hooks**: Close the gate view's remaining fail-open paths
  ([#1021](https://github.com/Gharib89/crm/pull/1021),
  [`460ed4f`](https://github.com/Gharib89/crm/commit/460ed4f14bbe890f39d3deefc758404f10089414))

- **hooks**: Fail the gate's shell view closed ([#1021](https://github.com/Gharib89/crm/pull/1021),
  [`460ed4f`](https://github.com/Gharib89/crm/commit/460ed4f14bbe890f39d3deefc758404f10089414))

- **hooks**: Stop the destructive-op gate matching heredoc and quoted prose
  ([#1021](https://github.com/Gharib89/crm/pull/1021),
  [`460ed4f`](https://github.com/Gharib89/crm/commit/460ed4f14bbe890f39d3deefc758404f10089414))

### Documentation

- Align TEST.md, ADR glossary links, glossary and standards with the repo; add two consistency tests
  ([#1016](https://github.com/Gharib89/crm/pull/1016),
  [`4366b74`](https://github.com/Gharib89/crm/commit/4366b7451efbf8103a7f8b4c739aee087f2e369c))

- Copilot review fixes for #1009 (setup-harness in refresh line, hint wording, references row)
  ([#1016](https://github.com/Gharib89/crm/pull/1016),
  [`4366b74`](https://github.com/Gharib89/crm/commit/4366b7451efbf8103a7f8b4c739aee087f2e369c))

- Glossary and standards name classify_d365_error, human render entry, depth-checks heading, ADR
  amendment convention, setup-harness in CLAUDE.md taxonomy
  ([#1016](https://github.com/Gharib89/crm/pull/1016),
  [`4366b74`](https://github.com/Gharib89/crm/commit/4366b7451efbf8103a7f8b4c739aee087f2e369c))

- Self-review fixes for #1009 (compiled-exclude test, stale lock-recorded lists, test map rows, ADR
  supersession) ([#1016](https://github.com/Gharib89/crm/pull/1016),
  [`4366b74`](https://github.com/Gharib89/crm/commit/4366b7451efbf8103a7f8b4c739aee087f2e369c))

- **claude-md**: Keep archived history out of greps, shell-neutral CLI driving, release-binary and
  auth pointers ([#1015](https://github.com/Gharib89/crm/pull/1015),
  [`50950bf`](https://github.com/Gharib89/crm/commit/50950bfa25919d48a7a36e14c3bbbfc473daf5e1))

- **claude-md**: Keep frozen history out of greps, shell-neutral CLI driving, release-binary and
  auth pointers ([#1015](https://github.com/Gharib89/crm/pull/1015),
  [`50950bf`](https://github.com/Gharib89/crm/commit/50950bfa25919d48a7a36e14c3bbbfc473daf5e1))

- **claude-md**: Lead the release-binary pointer with the action
  ([#1015](https://github.com/Gharib89/crm/pull/1015),
  [`50950bf`](https://github.com/Gharib89/crm/commit/50950bfa25919d48a7a36e14c3bbbfc473daf5e1))

- **claude-md**: Say archived history, reach CHANGELOG exclusion for rg, point at credential
  resolution ([#1015](https://github.com/Gharib89/crm/pull/1015),
  [`50950bf`](https://github.com/Gharib89/crm/commit/50950bfa25919d48a7a36e14c3bbbfc473daf5e1))

- **tests**: Replace TEST.md count table and frozen run with a module-to-test map and test seams
  ([#1016](https://github.com/Gharib89/crm/pull/1016),
  [`4366b74`](https://github.com/Gharib89/crm/commit/4366b7451efbf8103a7f8b4c739aee087f2e369c))

### Refactoring

- Backend section map and reads-execute/state-home comment sweep
  ([#1018](https://github.com/Gharib89/crm/pull/1018),
  [`959ba3d`](https://github.com/Gharib89/crm/commit/959ba3d3834d31ae8a7fa45252816c16f5cd3cdf))

- Finish the self-review sweep (state home, reads-execute rule, section map)
  ([#1018](https://github.com/Gharib89/crm/pull/1018),
  [`959ba3d`](https://github.com/Gharib89/crm/commit/959ba3d3834d31ae8a7fa45252816c16f5cd3cdf))

- Fix subject-verb agreement in a rewritten test comment
  ([#1018](https://github.com/Gharib89/crm/pull/1018),
  [`959ba3d`](https://github.com/Gharib89/crm/commit/959ba3d3834d31ae8a7fa45252816c16f5cd3cdf))

- One AUTH_SCHEMES tuple for profile validation and every scheme choice
  ([#1018](https://github.com/Gharib89/crm/pull/1018),
  [`959ba3d`](https://github.com/Gharib89/crm/commit/959ba3d3834d31ae8a7fa45252816c16f5cd3cdf))

- One AUTH_SCHEMES tuple, backend section map, stale-comment sweep
  ([#1018](https://github.com/Gharib89/crm/pull/1018),
  [`959ba3d`](https://github.com/Gharib89/crm/commit/959ba3d3834d31ae8a7fa45252816c16f5cd3cdf))

### Testing

- **docs**: Guard ADR glossary links and project-native skill set; repoint ADRs to GLOSSARY.md
  ([#1016](https://github.com/Gharib89/crm/pull/1016),
  [`4366b74`](https://github.com/Gharib89/crm/commit/4366b7451efbf8103a7f8b4c739aee087f2e369c))


## v1.81.6 (2026-10-02)

### Bug Fixes

- **hooks**: Pin git capture encoding; align check.sh venv comment
  ([#1014](https://github.com/Gharib89/crm/pull/1014),
  [`745cd7c`](https://github.com/Gharib89/crm/commit/745cd7c77b2ac2b254cf68adf98f55257b8bf711))

- **hooks**: Run the strict pyright hook on worktree edits
  ([#1014](https://github.com/Gharib89/crm/pull/1014),
  [`745cd7c`](https://github.com/Gharib89/crm/commit/745cd7c77b2ac2b254cf68adf98f55257b8bf711))

### Documentation

- **live-e2e**: Address self-review: profile allowlist, background wait, merge-gate pointer
  ([#1013](https://github.com/Gharib89/crm/pull/1013),
  [`f50c79b`](https://github.com/Gharib89/crm/commit/f50c79bec4b550709dee14914b36772ba35bc527))

- **live-e2e**: One recipe in the live-e2e skill, cloud-only target, per-org and duration tripwires
  ([#1013](https://github.com/Gharib89/crm/pull/1013),
  [`f50c79b`](https://github.com/Gharib89/crm/commit/f50c79bec4b550709dee14914b36772ba35bc527))

- **live-e2e**: Parameterize the recipe's profile so agent-cs-trial runs reuse it
  ([#1013](https://github.com/Gharib89/crm/pull/1013),
  [`f50c79b`](https://github.com/Gharib89/crm/commit/f50c79bec4b550709dee14914b36772ba35bc527))


## v1.81.5 (2026-10-02)

### Bug Fixes

- **cli**: Check --solution at parse time, before any confirmation prompt
  ([#1004](https://github.com/Gharib89/crm/pull/1004),
  [`5d114f3`](https://github.com/Gharib89/crm/commit/5d114f30a68bdd6bc0e345914af889838753717c))

- **cli**: Check --solution in the option callback, before any prompt
  ([#1004](https://github.com/Gharib89/crm/pull/1004),
  [`5d114f3`](https://github.com/Gharib89/crm/commit/5d114f30a68bdd6bc0e345914af889838753717c))

### Documentation

- Amend ADR 0020 rather than rewrite it; drop a skill overclaim
  ([#1004](https://github.com/Gharib89/crm/pull/1004),
  [`5d114f3`](https://github.com/Gharib89/crm/commit/5d114f30a68bdd6bc0e345914af889838753717c))

- Note --solution fails first, and is required on ribbon list
  ([#1004](https://github.com/Gharib89/crm/pull/1004),
  [`5d114f3`](https://github.com/Gharib89/crm/commit/5d114f30a68bdd6bc0e345914af889838753717c))

### Refactoring

- **backend**: Add find_one and build resolve_id_by_name on it
  ([#1003](https://github.com/Gharib89/crm/pull/1003),
  [`7df61f5`](https://github.com/Gharib89/crm/commit/7df61f5fe9fe6e6cbb31d87b72daaf6edafe5de7))

- **core**: Address self-review on find_one sites
  ([#1003](https://github.com/Gharib89/crm/pull/1003),
  [`7df61f5`](https://github.com/Gharib89/crm/commit/7df61f5fe9fe6e6cbb31d87b72daaf6edafe5de7))

- **core**: One find_one query for single-column exact-match finders
  ([#1003](https://github.com/Gharib89/crm/pull/1003),
  [`7df61f5`](https://github.com/Gharib89/crm/commit/7df61f5fe9fe6e6cbb31d87b72daaf6edafe5de7))

- **core**: Route single-column exact-match finders through find_one
  ([#1003](https://github.com/Gharib89/crm/pull/1003),
  [`7df61f5`](https://github.com/Gharib89/crm/commit/7df61f5fe9fe6e6cbb31d87b72daaf6edafe5de7))


## v1.81.4 (2026-10-01)

### Bug Fixes

- **translation**: Emit the error envelope when --publish fails
  ([#1002](https://github.com/Gharib89/crm/pull/1002),
  [`93e50b3`](https://github.com/Gharib89/crm/commit/93e50b35931b9f07d2482994e0279b56b001deb5))

- **translation**: Emit the error envelope when --publish fails; merge twins and inline
  pass-throughs ([#1002](https://github.com/Gharib89/crm/pull/1002),
  [`93e50b3`](https://github.com/Gharib89/crm/commit/93e50b35931b9f07d2482994e0279b56b001deb5))

- **translation**: Journal the import when the follow-up publish fails
  ([#1002](https://github.com/Gharib89/crm/pull/1002),
  [`93e50b3`](https://github.com/Gharib89/crm/commit/93e50b35931b9f07d2482994e0279b56b001deb5))

### Refactoring

- Address self-review (chart record in read_entity_charts, async page-limit test)
  ([#1002](https://github.com/Gharib89/crm/pull/1002),
  [`93e50b3`](https://github.com/Gharib89/crm/commit/93e50b35931b9f07d2482994e0279b56b001deb5))

- Inline single-caller pass-throughs ([#1002](https://github.com/Gharib89/crm/pull/1002),
  [`93e50b3`](https://github.com/Gharib89/crm/commit/93e50b35931b9f07d2482994e0279b56b001deb5))

- **charts**: One frozen record per chart kind instead of user switches
  ([#1002](https://github.com/Gharib89/crm/pull/1002),
  [`93e50b3`](https://github.com/Gharib89/crm/commit/93e50b35931b9f07d2482994e0279b56b001deb5))

- **commands**: Move single-consumer _helpers members into their command
  ([#1002](https://github.com/Gharib89/crm/pull/1002),
  [`93e50b3`](https://github.com/Gharib89/crm/commit/93e50b35931b9f07d2482994e0279b56b001deb5))

- **core**: Inline the force-read wrappers; the backend already reads under dry-run
  ([#1002](https://github.com/Gharib89/crm/pull/1002),
  [`93e50b3`](https://github.com/Gharib89/crm/commit/93e50b35931b9f07d2482994e0279b56b001deb5))

- **core**: One as_list in a leaf spec-coercion module
  ([#1002](https://github.com/Gharib89/crm/pull/1002),
  [`93e50b3`](https://github.com/Gharib89/crm/commit/93e50b35931b9f07d2482994e0279b56b001deb5))

- **query,async**: Merge the saved/user query and async listing twins
  ([#1002](https://github.com/Gharib89/crm/pull/1002),
  [`93e50b3`](https://github.com/Gharib89/crm/commit/93e50b35931b9f07d2482994e0279b56b001deb5))

- **security**: One assign_role and one role list keyed by principal kind
  ([#1002](https://github.com/Gharib89/crm/pull/1002),
  [`93e50b3`](https://github.com/Gharib89/crm/commit/93e50b35931b9f07d2482994e0279b56b001deb5))


## v1.81.3 (2026-10-01)

### Bug Fixes

- **e2e**: Keep scripts/e2e_all.py runnable without crm installed
  ([#1000](https://github.com/Gharib89/crm/pull/1000),
  [`4b45e8c`](https://github.com/Gharib89/crm/commit/4b45e8c71c4ebf0f56093874ee89c08e2e1a7c45))

- **state**: Finish the state-home sweep after self-review
  ([#1000](https://github.com/Gharib89/crm/pull/1000),
  [`4b45e8c`](https://github.com/Gharib89/crm/commit/4b45e8c71c4ebf0f56093874ee89c08e2e1a7c45))

- **state**: Resolve every state file through one state home; empty CRM_HOME means ~/.crm
  ([#1000](https://github.com/Gharib89/crm/pull/1000),
  [`4b45e8c`](https://github.com/Gharib89/crm/commit/4b45e8c71c4ebf0f56093874ee89c08e2e1a7c45))

- **state**: Treat an empty CRM_HOME as ~/.crm through one state-home module
  ([#1000](https://github.com/Gharib89/crm/pull/1000),
  [`4b45e8c`](https://github.com/Gharib89/crm/commit/4b45e8c71c4ebf0f56093874ee89c08e2e1a7c45))

### Documentation

- Say an unset or empty CRM_HOME means ~/.crm ([#1000](https://github.com/Gharib89/crm/pull/1000),
  [`4b45e8c`](https://github.com/Gharib89/crm/commit/4b45e8c71c4ebf0f56093874ee89c08e2e1a7c45))


## v1.81.2 (2026-10-01)

### Bug Fixes

- **repl**: Keep REPL history under CRM_HOME ([#999](https://github.com/Gharib89/crm/pull/999),
  [`49f8d01`](https://github.com/Gharib89/crm/commit/49f8d0176ff4c5309ff1f922021fb16e88b4f1c0))

- **repl**: Keep REPL history under CRM_HOME and delete dead code
  ([#999](https://github.com/Gharib89/crm/pull/999),
  [`49f8d01`](https://github.com/Gharib89/crm/commit/49f8d0176ff4c5309ff1f922021fb16e88b4f1c0))

### Documentation

- **glossary**: Define state home
  ([`4fb5bc5`](https://github.com/Gharib89/crm/commit/4fb5bc5a9d5b16d5662938affff1126ba375744f))

### Refactoring

- **apply**: Delete unused reconcile_app and apply_form_spec
  ([#999](https://github.com/Gharib89/crm/pull/999),
  [`49f8d01`](https://github.com/Gharib89/crm/commit/49f8d0176ff4c5309ff1f922021fb16e88b4f1c0))

- **helpers**: Drop the session_mod and _stdin_is_tty re-exports
  ([#999](https://github.com/Gharib89/crm/pull/999),
  [`49f8d01`](https://github.com/Gharib89/crm/commit/49f8d0176ff4c5309ff1f922021fb16e88b4f1c0))

- **hooks**: Drop the unused core destructive-verb copy
  ([#999](https://github.com/Gharib89/crm/pull/999),
  [`49f8d01`](https://github.com/Gharib89/crm/commit/49f8d0176ff4c5309ff1f922021fb16e88b4f1c0))

- **query**: Delete test-only count_entity_set ([#999](https://github.com/Gharib89/crm/pull/999),
  [`49f8d01`](https://github.com/Gharib89/crm/commit/49f8d0176ff4c5309ff1f922021fb16e88b4f1c0))

- **repl**: Drop the input() fallback the ImportError removal orphaned
  ([#999](https://github.com/Gharib89/crm/pull/999),
  [`49f8d01`](https://github.com/Gharib89/crm/commit/49f8d0176ff4c5309ff1f922021fb16e88b4f1c0))

- **solution**: Drop the backward-compat re-exports
  ([#999](https://github.com/Gharib89/crm/pull/999),
  [`49f8d01`](https://github.com/Gharib89/crm/commit/49f8d0176ff4c5309ff1f922021fb16e88b4f1c0))

- **solution**: Qualify component names through a private module alias
  ([#999](https://github.com/Gharib89/crm/pull/999),
  [`49f8d01`](https://github.com/Gharib89/crm/commit/49f8d0176ff4c5309ff1f922021fb16e88b4f1c0))


## v1.81.1 (2026-09-30)

### Bug Fixes

- **profile**: Name --no-verify-ssl on an untrusted certificate and stop per-request TLS warnings
  ([#992](https://github.com/Gharib89/crm/pull/992),
  [`e19d788`](https://github.com/Gharib89/crm/commit/e19d788a0cc9a121b15fd09159f2e0592b580c89))


## v1.81.0 (2026-09-30)

### Bug Fixes

- Drop stale MSISAuth chunks when AD FS signs in again
  ([#991](https://github.com/Gharib89/crm/pull/991),
  [`28f27b9`](https://github.com/Gharib89/crm/commit/28f27b9874885d2d9512376fcfa5117ef86cc41f))

- Keep the profile domain when --auth-scheme adfs overrides an ntlm profile
  ([#991](https://github.com/Gharib89/crm/pull/991),
  [`28f27b9`](https://github.com/Gharib89/crm/commit/28f27b9874885d2d9512376fcfa5117ef86cc41f))

- **profile**: Harden adfs sign-in after self-review
  ([#991](https://github.com/Gharib89/crm/pull/991),
  [`28f27b9`](https://github.com/Gharib89/crm/commit/28f27b9874885d2d9512376fcfa5117ef86cc41f))

- **profile**: Name every AD FS username form in the token-request hint
  ([#991](https://github.com/Gharib89/crm/pull/991),
  [`28f27b9`](https://github.com/Gharib89/crm/commit/28f27b9874885d2d9512376fcfa5117ef86cc41f))

### Chores

- **Add a skill**: Added setup-harness skill
  ([`3fd9b99`](https://github.com/Gharib89/crm/commit/3fd9b99c9135ffbefed77e65757d2ef608bdbfb1))

- **ci**: Run the unit tests under xdist with sysmon coverage
  ([#990](https://github.com/Gharib89/crm/pull/990),
  [`be1b59b`](https://github.com/Gharib89/crm/commit/be1b59b9a313090a5b90c2a2116bb025c989f38e))

- **harness**: Set up the agent check harness ([#988](https://github.com/Gharib89/crm/pull/988),
  [`b9c8ee2`](https://github.com/Gharib89/crm/commit/b9c8ee2ebdfd1025fc6e824a27f47f5cec534b09))

- **skills**: Refresh derived skills ([#987](https://github.com/Gharib89/crm/pull/987),
  [`53e2eb0`](https://github.com/Gharib89/crm/commit/53e2eb0b21bdbc9dea61c40151c136f1719687d0))

- **skills**: Refresh derived skills ([#986](https://github.com/Gharib89/crm/pull/986),
  [`b010e9b`](https://github.com/Gharib89/crm/commit/b010e9bd18fce3da01c5386e403b3be976797f1e))

- **skills**: Refresh derived skills ([#985](https://github.com/Gharib89/crm/pull/985),
  [`bdf4600`](https://github.com/Gharib89/crm/commit/bdf460024b3829f124c73ec8eb43f585e02590c8))

### Documentation

- Replace ship's retired degraded wording, refresh the Ship block
  ([#985](https://github.com/Gharib89/crm/pull/985),
  [`bdf4600`](https://github.com/Gharib89/crm/commit/bdf460024b3829f124c73ec8eb43f585e02590c8))

- **profile**: Document the adfs auth scheme for IFD orgs
  ([#991](https://github.com/Gharib89/crm/pull/991),
  [`28f27b9`](https://github.com/Gharib89/crm/commit/28f27b9874885d2d9512376fcfa5117ef86cc41f))

### Features

- **profile**: Add an adfs auth scheme for on-prem IFD orgs via WS-Trust
  ([#991](https://github.com/Gharib89/crm/pull/991),
  [`28f27b9`](https://github.com/Gharib89/crm/commit/28f27b9874885d2d9512376fcfa5117ef86cc41f))


## v1.80.6 (2026-09-25)

### Bug Fixes

- Keep install.ps1 going when the temp zip cannot be deleted
  ([#984](https://github.com/Gharib89/crm/pull/984),
  [`a83f6af`](https://github.com/Gharib89/crm/commit/a83f6af446726cc6e336e07ba4d53fbd3c118301))

- Stop install.ps1 skipping PATH when $env:TEMP is an 8.3 short path
  ([#984](https://github.com/Gharib89/crm/pull/984),
  [`a83f6af`](https://github.com/Gharib89/crm/commit/a83f6af446726cc6e336e07ba4d53fbd3c118301))

### Testing

- Harden the install.ps1 harness for Windows PowerShell 5.1
  ([#984](https://github.com/Gharib89/crm/pull/984),
  [`a83f6af`](https://github.com/Gharib89/crm/commit/a83f6af446726cc6e336e07ba4d53fbd3c118301))

- Skip the POSIX delete-failure leg when running as root
  ([#984](https://github.com/Gharib89/crm/pull/984),
  [`a83f6af`](https://github.com/Gharib89/crm/commit/a83f6af446726cc6e336e07ba4d53fbd3c118301))

- Start Windows PowerShell 5.1 with its own module path
  ([#984](https://github.com/Gharib89/crm/pull/984),
  [`a83f6af`](https://github.com/Gharib89/crm/commit/a83f6af446726cc6e336e07ba4d53fbd3c118301))

- Unset PSMODULEPATH under its upper-cased Windows key
  ([#984](https://github.com/Gharib89/crm/pull/984),
  [`a83f6af`](https://github.com/Gharib89/crm/commit/a83f6af446726cc6e336e07ba4d53fbd3c118301))


## v1.80.5 (2026-09-25)

### Bug Fixes

- **tests**: Keep the unit suite off the developer's real OS keyring
  ([#983](https://github.com/Gharib89/crm/pull/983),
  [`50eb5c3`](https://github.com/Gharib89/crm/commit/50eb5c33aa6255ff0d4902acc7a3946e46dd3f97))

### Testing

- Address self-review nits on the keyring guard ([#983](https://github.com/Gharib89/crm/pull/983),
  [`50eb5c3`](https://github.com/Gharib89/crm/commit/50eb5c33aa6255ff0d4902acc7a3946e46dd3f97))

- Keep the unit suite off the developer's real OS keyring
  ([#983](https://github.com/Gharib89/crm/pull/983),
  [`50eb5c3`](https://github.com/Gharib89/crm/commit/50eb5c33aa6255ff0d4902acc7a3946e46dd3f97))


## v1.80.4 (2026-09-25)

### Bug Fixes

- **ship**: Address review of the generic-ship migration
  ([#981](https://github.com/Gharib89/crm/pull/981),
  [`184c3fe`](https://github.com/Gharib89/crm/commit/184c3fe288e8423f8c4b7fb0ff1aa62ac7547e75))

- **ship**: Resolve the gate's binaries from the venv in the cloud lane
  ([#981](https://github.com/Gharib89/crm/pull/981),
  [`184c3fe`](https://github.com/Gharib89/crm/commit/184c3fe288e8423f8c4b7fb0ff1aa62ac7547e75))

### Chores

- **ship**: Migrate to the generic ship skill from Gharib89/skills
  ([#981](https://github.com/Gharib89/crm/pull/981),
  [`184c3fe`](https://github.com/Gharib89/crm/commit/184c3fe288e8423f8c4b7fb0ff1aa62ac7547e75))


## v1.80.3 (2026-09-07)

### Bug Fixes

- Replace shipped runtime-invariant asserts with domain errors and gate them with ruff S101
  ([#977](https://github.com/Gharib89/crm/pull/977),
  [`fe3b874`](https://github.com/Gharib89/crm/commit/fe3b8748e9250b05ee0c44a93aa4f8bec203a8b0))

- **apply**: Normalize the unreachable-guard shape across all twelve sites
  ([#977](https://github.com/Gharib89/crm/pull/977),
  [`fe3b874`](https://github.com/Gharib89/crm/commit/fe3b8748e9250b05ee0c44a93aa4f8bec203a8b0))

### Documentation

- **agents**: Remove dated references from agent notes and skills
  ([#976](https://github.com/Gharib89/crm/pull/976),
  [`fc27615`](https://github.com/Gharib89/crm/commit/fc27615e171bd3ebaf9549213ab1bce1e7f064ca))


## v1.80.2 (2026-09-07)

### Bug Fixes

- **docs**: CodeRabbit reviews only on explicit trigger — re-document review lanes
  ([#975](https://github.com/Gharib89/crm/pull/975),
  [`af2398a`](https://github.com/Gharib89/crm/commit/af2398a772b4bc2beca517c29018d2dda4fc0673))

- **docs**: Merge gate must trigger a first CodeRabbit round when none exists
  ([#975](https://github.com/Gharib89/crm/pull/975),
  [`af2398a`](https://github.com/Gharib89/crm/commit/af2398a772b4bc2beca517c29018d2dda4fc0673))


## v1.80.1 (2026-09-06)

### Bug Fixes

- **optionsets**: Stop partial-write errors being their own __cause__
  ([#974](https://github.com/Gharib89/crm/pull/974),
  [`74113d4`](https://github.com/Gharib89/crm/commit/74113d4d08f7b3f95397ba8838e4df33da6200e8))

### Refactoring

- **apply**: Apps join the registry; app create becomes one core call
  ([#968](https://github.com/Gharib89/crm/pull/968),
  [`0df4879`](https://github.com/Gharib89/crm/commit/0df4879e7d7a40203a47fca9c848287ea87bec37))

- **apply**: Complete the plugin-step nested-kind reason string
  ([#973](https://github.com/Gharib89/crm/pull/973),
  [`a6d885c`](https://github.com/Gharib89/crm/commit/a6d885cfcd9d0969df5568c3294873165a0b49c0))

- **apply**: Declare prune eligibility on the kind's Adapter
  ([#966](https://github.com/Gharib89/crm/pull/966),
  [`5931943`](https://github.com/Gharib89/crm/commit/5931943fa8f3931beda12839b62375e25dda4519))

- **apply**: Drive every kind through one phase loop over the registry
  ([#973](https://github.com/Gharib89/crm/pull/973),
  [`a6d885c`](https://github.com/Gharib89/crm/commit/a6d885cfcd9d0969df5568c3294873165a0b49c0))

- **apply**: Forms join the registry as a reconcile-only kind
  ([#967](https://github.com/Gharib89/crm/pull/967),
  [`5086b94`](https://github.com/Gharib89/crm/commit/5086b9419cb7a155b9acb8eb88bd742dee02d5c2))

- **apply**: Make the plug-in step a layout kind, not an internal one
  ([#970](https://github.com/Gharib89/crm/pull/970),
  [`807cc7c`](https://github.com/Gharib89/crm/commit/807cc7ca5e77c8d25c7964622dad91ccda807bba))

- **apply**: Spec layout as data + registry↔layout contract test
  ([#970](https://github.com/Gharib89/crm/pull/970),
  [`807cc7c`](https://github.com/Gharib89/crm/commit/807cc7ca5e77c8d25c7964622dad91ccda807bba))

- **apply**: Stage-attribute the app create chain; de-duplicate its helpers
  ([#968](https://github.com/Gharib89/crm/pull/968),
  [`0df4879`](https://github.com/Gharib89/crm/commit/0df4879e7d7a40203a47fca9c848287ea87bec37))

- **apply**: Stamp the app chain's stage without a self-referential cause
  ([#968](https://github.com/Gharib89/crm/pull/968),
  [`0df4879`](https://github.com/Gharib89/crm/commit/0df4879e7d7a40203a47fca9c848287ea87bec37))

- **apply**: Tighten PruneSpec naming and pin the two prune shapes
  ([#966](https://github.com/Gharib89/crm/pull/966),
  [`5931943`](https://github.com/Gharib89/crm/commit/5931943fa8f3931beda12839b62375e25dda4519))


## v1.80.0 (2026-09-01)

### Bug Fixes

- **ribbon**: Run size check inside d365_errors after validation
  ([#959](https://github.com/Gharib89/crm/pull/959),
  [`ac0d6d7`](https://github.com/Gharib89/crm/commit/ac0d6d71fa44fdb15226286c01b8fc418265ebf3))

- **ribbon**: Surface solution-size warning on live write verbs
  ([#959](https://github.com/Gharib89/crm/pull/959),
  [`ac0d6d7`](https://github.com/Gharib89/crm/commit/ac0d6d71fa44fdb15226286c01b8fc418265ebf3))

- **ribbon**: Warn when the target solution is large enough to make ribbon writes slow
  ([#959](https://github.com/Gharib89/crm/pull/959),
  [`ac0d6d7`](https://github.com/Gharib89/crm/commit/ac0d6d71fa44fdb15226286c01b8fc418265ebf3))

### Documentation

- **ribbon**: Dedicated-solution guidance + size-warning docs
  ([#959](https://github.com/Gharib89/crm/pull/959),
  [`ac0d6d7`](https://github.com/Gharib89/crm/commit/ac0d6d71fa44fdb15226286c01b8fc418265ebf3))

- **ribbon**: Describe text-mode warning rendering accurately
  ([#959](https://github.com/Gharib89/crm/pull/959),
  [`ac0d6d7`](https://github.com/Gharib89/crm/commit/ac0d6d71fa44fdb15226286c01b8fc418265ebf3))

- **ribbon**: Drop the no-delay overclaim from the size-check note
  ([#959](https://github.com/Gharib89/crm/pull/959),
  [`ac0d6d7`](https://github.com/Gharib89/crm/commit/ac0d6d71fa44fdb15226286c01b8fc418265ebf3))

### Features

- **ribbon**: Add solution_size_warning pre-flight helper
  ([#959](https://github.com/Gharib89/crm/pull/959),
  [`ac0d6d7`](https://github.com/Gharib89/crm/commit/ac0d6d71fa44fdb15226286c01b8fc418265ebf3))


## v1.79.5 (2026-08-31)

### Bug Fixes

- Pin --yes flag default False (click 8.5 Sentinel.UNSET); drop parse-time writable check on --out
  ([#957](https://github.com/Gharib89/crm/pull/957),
  [`7559155`](https://github.com/Gharib89/crm/commit/7559155e997fc877c589d715e61f04e508163949))

- Review fixes — OSError envelope on --out write, data-shape output/bytes, restore round-trip e2e,
  README row ([#957](https://github.com/Gharib89/crm/pull/957),
  [`7559155`](https://github.com/Gharib89/crm/commit/7559155e997fc877c589d715e61f04e508163949))

- Webresource get --out backup + modifiedon projection; steer skill away from per-change solution
  export/import ([#957](https://github.com/Gharib89/crm/pull/957),
  [`7559155`](https://github.com/Gharib89/crm/commit/7559155e997fc877c589d715e61f04e508163949))

- Webresource get --out component-scoped backup + modifiedon projection
  ([#957](https://github.com/Gharib89/crm/pull/957),
  [`7559155`](https://github.com/Gharib89/crm/commit/7559155e997fc877c589d715e61f04e508163949))

### Chores

- **skills**: Resync vendored skills after upstream qa removal and rename
  ([#955](https://github.com/Gharib89/crm/pull/955),
  [`a6a9f86`](https://github.com/Gharib89/crm/commit/a6a9f861bfb4ddf8dbdd7c974486c57d75ac57ad))

### Code Style

- Ruff format test files ([#957](https://github.com/Gharib89/crm/pull/957),
  [`7559155`](https://github.com/Gharib89/crm/commit/7559155e997fc877c589d715e61f04e508163949))

### Documentation

- How-to backup-before-update for webresource get --out
  ([#957](https://github.com/Gharib89/crm/pull/957),
  [`7559155`](https://github.com/Gharib89/crm/commit/7559155e997fc877c589d715e61f04e508163949))

- Show full rollback command (--solution required, staged update publishes explicitly)
  ([#957](https://github.com/Gharib89/crm/pull/957),
  [`7559155`](https://github.com/Gharib89/crm/commit/7559155e997fc877c589d715e61f04e508163949))

- Tighten skill counter-note per writing-for-agents (positive-first, single source of truth)
  ([#957](https://github.com/Gharib89/crm/pull/957),
  [`7559155`](https://github.com/Gharib89/crm/commit/7559155e997fc877c589d715e61f04e508163949))


## v1.79.4 (2026-08-05)

### Bug Fixes

- **skill**: Teach lean server-side metadata sweeps via query odata
  ([#954](https://github.com/Gharib89/crm/pull/954),
  [`09b6b2a`](https://github.com/Gharib89/crm/commit/09b6b2a7096f8978d02f032a95917f2f1b603927))


## v1.79.3 (2026-08-05)

### Bug Fixes

- Report per-target bind_key for polymorphic lookups in metadata describe
  ([#953](https://github.com/Gharib89/crm/pull/953),
  [`6c8ab64`](https://github.com/Gharib89/crm/commit/6c8ab6411d6069dda65003c218351f9c81614911))

### Testing

- Assert monomorphic top-level bind_key in the describe e2e
  ([#953](https://github.com/Gharib89/crm/pull/953),
  [`6c8ab64`](https://github.com/Gharib89/crm/commit/6c8ab6411d6069dda65003c218351f9c81614911))


## v1.79.2 (2026-08-04)

### Bug Fixes

- **evals**: Repair 4 feasibility answer keys and ship the #948 skill-enhancement batch
  ([#952](https://github.com/Gharib89/crm/pull/952),
  [`9245f8f`](https://github.com/Gharib89/crm/commit/9245f8f6fe71e87f22d1600594f7cc6cd24f45f2))

- **evals**: Repair 4 feasibility answer keys that reject valid alternative paths
  ([#952](https://github.com/Gharib89/crm/pull/952),
  [`9245f8f`](https://github.com/Gharib89/crm/commit/9245f8f6fe71e87f22d1600594f7cc6cd24f45f2))

- **org**: Exclude Basic from org brief solution candidates
  ([#952](https://github.com/Gharib89/crm/pull/952),
  [`9245f8f`](https://github.com/Gharib89/crm/commit/9245f8f6fe71e87f22d1600594f7cc6cd24f45f2))

- **skills**: Address CodeRabbit round 1 ([#952](https://github.com/Gharib89/crm/pull/952),
  [`9245f8f`](https://github.com/Gharib89/crm/commit/9245f8f6fe71e87f22d1600594f7cc6cd24f45f2))

- **skills**: Ship the transcript-verified skill-enhancement batch from run 20260804T093635Z-5183
  ([#952](https://github.com/Gharib89/crm/pull/952),
  [`9245f8f`](https://github.com/Gharib89/crm/commit/9245f8f6fe71e87f22d1600594f7cc6cd24f45f2))

- **skills**: Trim help-restating prose per self-review
  ([#952](https://github.com/Gharib89/crm/pull/952),
  [`9245f8f`](https://github.com/Gharib89/crm/commit/9245f8f6fe71e87f22d1600594f7cc6cd24f45f2))

### Documentation

- **org**: Name Basic in the excluded system-solution set
  ([#952](https://github.com/Gharib89/crm/pull/952),
  [`9245f8f`](https://github.com/Gharib89/crm/commit/9245f8f6fe71e87f22d1600594f7cc6cd24f45f2))


## v1.79.1 (2026-08-04)

### Bug Fixes

- **evals**: Abort paired run on persistent agent infra failure
  ([#950](https://github.com/Gharib89/crm/pull/950),
  [`d18b294`](https://github.com/Gharib89/crm/commit/d18b294185faa9b13adae65d59d06ffb93a6c4c1))

- **evals**: Return exit 1 (not 2) on paired infra abort
  ([#950](https://github.com/Gharib89/crm/pull/950),
  [`d18b294`](https://github.com/Gharib89/crm/commit/d18b294185faa9b13adae65d59d06ffb93a6c4c1))


## v1.79.0 (2026-08-04)

### Bug Fixes

- **evals**: Allow the AAD login host through the cloud sandbox allowlist
  ([#949](https://github.com/Gharib89/crm/pull/949),
  [`891ea0e`](https://github.com/Gharib89/crm/commit/891ea0e32ef39d68a4bbe80de42314725670cec3))

- **evals**: Collision-proof the enforcement probe verdict markers
  ([#949](https://github.com/Gharib89/crm/pull/949),
  [`891ea0e`](https://github.com/Gharib89/crm/commit/891ea0e32ef39d68a4bbe80de42314725670cec3))

- **evals**: Gate off-target and diagnostic tasks out of the paired corpus
  ([#949](https://github.com/Gharib89/crm/pull/949),
  [`891ea0e`](https://github.com/Gharib89/crm/commit/891ea0e32ef39d68a4bbe80de42314725670cec3))

- **evals**: Harden reportability and resume integrity (review round 1)
  ([#949](https://github.com/Gharib89/crm/pull/949),
  [`891ea0e`](https://github.com/Gharib89/crm/commit/891ea0e32ef39d68a4bbe80de42314725670cec3))

- **evals**: Harden the paired skill-eval harness + first reportable run
  ([#949](https://github.com/Gharib89/crm/pull/949),
  [`891ea0e`](https://github.com/Gharib89/crm/commit/891ea0e32ef39d68a4bbe80de42314725670cec3))

- **evals**: Per-leg wall time and colorized verdicts in the progress stream
  ([#949](https://github.com/Gharib89/crm/pull/949),
  [`891ea0e`](https://github.com/Gharib89/crm/commit/891ea0e32ef39d68a4bbe80de42314725670cec3))

- **evals**: Pin sandbox egress with strictAllowlist (Claude Code >= 2.1.219)
  ([#949](https://github.com/Gharib89/crm/pull/949),
  [`891ea0e`](https://github.com/Gharib89/crm/commit/891ea0e32ef39d68a4bbe80de42314725670cec3))

- **evals**: Put the crm binary under test first on the agent's PATH
  ([#949](https://github.com/Gharib89/crm/pull/949),
  [`891ea0e`](https://github.com/Gharib89/crm/commit/891ea0e32ef39d68a4bbe80de42314725670cec3))

- **evals**: Retry a leg when the agent driver dies on an API error
  ([#949](https://github.com/Gharib89/crm/pull/949),
  [`891ea0e`](https://github.com/Gharib89/crm/commit/891ea0e32ef39d68a4bbe80de42314725670cec3))

### Documentation

- **evals**: Commit first reportable paired run + document saves/resume
  ([#949](https://github.com/Gharib89/crm/pull/949),
  [`891ea0e`](https://github.com/Gharib89/crm/commit/891ea0e32ef39d68a4bbe80de42314725670cec3))

### Features

- **evals**: Per-task durable saves, resume, and real progress for paired runs
  ([#949](https://github.com/Gharib89/crm/pull/949),
  [`891ea0e`](https://github.com/Gharib89/crm/commit/891ea0e32ef39d68a4bbe80de42314725670cec3))


## v1.78.0 (2026-08-04)

### Bug Fixes

- Address CodeRabbit review on form labels ([#947](https://github.com/Gharib89/crm/pull/947),
  [`28df22a`](https://github.com/Gharib89/crm/commit/28df22a00ab20ff66771bde25f88c2f63229de33))

- Harden form labels — dry-run preview, safe zip/XML parse
  ([#947](https://github.com/Gharib89/crm/pull/947),
  [`28df22a`](https://github.com/Gharib89/crm/commit/28df22a00ab20ff66771bde25f88c2f63229de33))

### Documentation

- Document form labels; add live e2e; refine human rendering
  ([#947](https://github.com/Gharib89/crm/pull/947),
  [`28df22a`](https://github.com/Gharib89/crm/commit/28df22a00ab20ff66771bde25f88c2f63229de33))

### Features

- Add crm form labels to dump element labels across all provisioned languages
  ([#947](https://github.com/Gharib89/crm/pull/947),
  [`28df22a`](https://github.com/Gharib89/crm/commit/28df22a00ab20ff66771bde25f88c2f63229de33))

- Add crm form labels to dump form element labels across all provisioned languages
  ([#947](https://github.com/Gharib89/crm/pull/947),
  [`28df22a`](https://github.com/Gharib89/crm/commit/28df22a00ab20ff66771bde25f88c2f63229de33))


## v1.77.8 (2026-08-04)

### Bug Fixes

- **solution**: Name both flag and per-row key in no-subcomponents error
  ([#946](https://github.com/Gharib89/crm/pull/946),
  [`3e2ce97`](https://github.com/Gharib89/crm/commit/3e2ce975932088ae14d8cb4da3b67939d6502ff5))

- **solution**: Scope add-component --no-subcomponents to entity roots
  ([#946](https://github.com/Gharib89/crm/pull/946),
  [`3e2ce97`](https://github.com/Gharib89/crm/commit/3e2ce975932088ae14d8cb4da3b67939d6502ff5))

- **solution**: Validate no-subcomponents before the cascade backend call
  ([#946](https://github.com/Gharib89/crm/pull/946),
  [`3e2ce97`](https://github.com/Gharib89/crm/commit/3e2ce975932088ae14d8cb4da3b67939d6502ff5))


## v1.77.7 (2026-08-04)

### Bug Fixes

- Select a Python >=3.13 in cloud-ship bootstrap instead of trusting the default
  ([#945](https://github.com/Gharib89/crm/pull/945),
  [`09fbc4b`](https://github.com/Gharib89/crm/commit/09fbc4b071dc0f7c07ef6975e80700706cdd02aa))

- Validate CLOUD_SHIP_PYTHON override and pin crm calls to the selected interpreter
  ([#945](https://github.com/Gharib89/crm/pull/945),
  [`09fbc4b`](https://github.com/Gharib89/crm/commit/09fbc4b071dc0f7c07ef6975e80700706cdd02aa))


## v1.77.6 (2026-08-04)

### Bug Fixes

- Warn when form labels are in a non-caller language
  ([#940](https://github.com/Gharib89/crm/pull/940),
  [`bae4c3a`](https://github.com/Gharib89/crm/commit/bae4c3a9141e4ba99ca4a83ce5d13a7700e2db91))


## v1.77.4 (2026-07-29)

### Bug Fixes

- **self-update**: Apply the Windows swap from a detached finisher
  ([#938](https://github.com/Gharib89/crm/pull/938),
  [`71e9d68`](https://github.com/Gharib89/crm/commit/71e9d689825661b4388ab3102eb46798f8320ba8))

- **self-update**: Apply the Windows swap from a detached finisher (#937)
  ([#938](https://github.com/Gharib89/crm/pull/938),
  [`71e9d68`](https://github.com/Gharib89/crm/commit/71e9d689825661b4388ab3102eb46798f8320ba8))

- **self-update**: Log every deferred swap outcome durably
  ([#938](https://github.com/Gharib89/crm/pull/938),
  [`71e9d68`](https://github.com/Gharib89/crm/commit/71e9d689825661b4388ab3102eb46798f8320ba8))

- **self-update**: Refuse a second stage while one swap is pending
  ([#938](https://github.com/Gharib89/crm/pull/938),
  [`71e9d68`](https://github.com/Gharib89/crm/commit/71e9d689825661b4388ab3102eb46798f8320ba8))

- **self-update**: Review round 1 — guard live swaps and stay honest on failure
  ([#938](https://github.com/Gharib89/crm/pull/938),
  [`71e9d68`](https://github.com/Gharib89/crm/commit/71e9d689825661b4388ab3102eb46798f8320ba8))

### Documentation

- **self-update**: Document the deferred Windows swap
  ([#938](https://github.com/Gharib89/crm/pull/938),
  [`71e9d68`](https://github.com/Gharib89/crm/commit/71e9d689825661b4388ab3102eb46798f8320ba8))


## v1.77.3 (2026-07-29)

### Bug Fixes

- **self-update**: Mark retry exhaustion at the source, not by error code
  ([#936](https://github.com/Gharib89/crm/pull/936),
  [`fa1c946`](https://github.com/Gharib89/crm/commit/fa1c9462d21f420ea7b7e0ce530a07847f977bb5))

- **self-update**: Retry a transient sharing violation during the Windows swap
  ([#936](https://github.com/Gharib89/crm/pull/936),
  [`fa1c946`](https://github.com/Gharib89/crm/commit/fa1c9462d21f420ea7b7e0ce530a07847f977bb5))

- **self-update**: Retry every mutating step of the Windows swap, not just renames
  ([#936](https://github.com/Gharib89/crm/pull/936),
  [`fa1c946`](https://github.com/Gharib89/crm/commit/fa1c9462d21f420ea7b7e0ce530a07847f977bb5))


## v1.77.2 (2026-07-29)

### Bug Fixes

- **self-update**: Confirm the frozen upgrade outcome in human output
  ([#934](https://github.com/Gharib89/crm/pull/934),
  [`d9307aa`](https://github.com/Gharib89/crm/commit/d9307aae61810b40b55f78d2739cd56910443281))

- **self-update**: Confirm the upgrade outcome in human output
  ([#934](https://github.com/Gharib89/crm/pull/934),
  [`d9307aa`](https://github.com/Gharib89/crm/commit/d9307aae61810b40b55f78d2739cd56910443281))

### Documentation

- **self-update**: Note the upgrade confirmation line
  ([#934](https://github.com/Gharib89/crm/pull/934),
  [`d9307aa`](https://github.com/Gharib89/crm/commit/d9307aae61810b40b55f78d2739cd56910443281))


## v1.77.1 (2026-07-29)

### Bug Fixes

- **self-update**: Evacuate files instead of renaming the live install dir on Windows
  ([#933](https://github.com/Gharib89/crm/pull/933),
  [`2ced455`](https://github.com/Gharib89/crm/commit/2ced455e24e2a957e25fd39f0a8793413561f763))

- **self-update**: Replace the Windows bundle in place instead of renaming the live install dir
  ([#933](https://github.com/Gharib89/crm/pull/933),
  [`2ced455`](https://github.com/Gharib89/crm/commit/2ced455e24e2a957e25fd39f0a8793413561f763))

- **self-update**: Report a failed restore instead of losing the parked bundle
  ([#933](https://github.com/Gharib89/crm/pull/933),
  [`2ced455`](https://github.com/Gharib89/crm/commit/2ced455e24e2a957e25fd39f0a8793413561f763))

### Chores

- Sync matt pocock skills
  ([`a73ca09`](https://github.com/Gharib89/crm/commit/a73ca09182bd1003164efa946bb985d258ec37d9))

- **evals**: Address review — align solutions-ALM answer keys/evidence
  ([#927](https://github.com/Gharib89/crm/pull/927),
  [`828456f`](https://github.com/Gharib89/crm/commit/828456f79eb8aff3426775a90b16ec31c23563b0))

- **evals**: Advisory blind L2 LLM judge ([#894](https://github.com/Gharib89/crm/pull/894),
  [`e7dbc3d`](https://github.com/Gharib89/crm/commit/e7dbc3df3340c138ac126e34f57881657e86bbf4))

- **evals**: Bind note-attach verifier to the task's contact
  ([#926](https://github.com/Gharib89/crm/pull/926),
  [`7f33e9c`](https://github.com/Gharib89/crm/commit/7f33e9c2f8c0559eb92adc6e326a49d5771429c5))

- **evals**: Bulk cluster corpus tasks + tier/source curation metadata
  ([#924](https://github.com/Gharib89/crm/pull/924),
  [`21a8019`](https://github.com/Gharib89/crm/commit/21a8019fcfdd1fa310befec28f68e8b0862a222d))

- **evals**: Guard tier bool-leak + note calibration filter rationale
  ([#924](https://github.com/Gharib89/crm/pull/924),
  [`21a8019`](https://github.com/Gharib89/crm/commit/21a8019fcfdd1fa310befec28f68e8b0862a222d))

- **evals**: Match judge sentinel with explicit is-not-None check
  ([#931](https://github.com/Gharib89/crm/pull/931),
  [`68b04ad`](https://github.com/Gharib89/crm/commit/68b04ade903acb479062b40aaf1eb26ead50e19e))

- **evals**: Records demand cluster corpus tasks ([#926](https://github.com/Gharib89/crm/pull/926),
  [`7f33e9c`](https://github.com/Gharib89/crm/commit/7f33e9c2f8c0559eb92adc6e326a49d5771429c5))

- **evals**: Records demand cluster corpus tasks (#896)
  ([#926](https://github.com/Gharib89/crm/pull/926),
  [`7f33e9c`](https://github.com/Gharib89/crm/commit/7f33e9c2f8c0559eb92adc6e326a49d5771429c5))

- **evals**: Security demand cluster corpus tasks (#898)
  ([#928](https://github.com/Gharib89/crm/pull/928),
  [`0c9dabc`](https://github.com/Gharib89/crm/commit/0c9dabca6e00cdca6dd173d95e16cd4ea0915919))

- **evals**: Solutions-ALM demand cluster corpus tasks
  ([#927](https://github.com/Gharib89/crm/pull/927),
  [`828456f`](https://github.com/Gharib89/crm/commit/828456f79eb8aff3426775a90b16ec31c23563b0))

- **evals**: Solutions-ALM demand cluster corpus tasks (#897)
  ([#927](https://github.com/Gharib89/crm/pull/927),
  [`828456f`](https://github.com/Gharib89/crm/commit/828456f79eb8aff3426775a90b16ec31c23563b0))

- **evals**: Surface advisory L2 judge scores in report.md
  ([#931](https://github.com/Gharib89/crm/pull/931),
  [`68b04ad`](https://github.com/Gharib89/crm/commit/68b04ade903acb479062b40aaf1eb26ead50e19e))

- **evals**: Tie reassign-parent tier to post-hoc calibration filter
  ([#926](https://github.com/Gharib89/crm/pull/926),
  [`7f33e9c`](https://github.com/Gharib89/crm/commit/7f33e9c2f8c0559eb92adc6e326a49d5771429c5))

- **evals**: Tighten tier/source validation + harden bulk verifiers (review round 1)
  ([#924](https://github.com/Gharib89/crm/pull/924),
  [`21a8019`](https://github.com/Gharib89/crm/commit/21a8019fcfdd1fa310befec28f68e8b0862a222d))

- **evals**: Wrap over-long comment (ruff E501) ([#924](https://github.com/Gharib89/crm/pull/924),
  [`21a8019`](https://github.com/Gharib89/crm/commit/21a8019fcfdd1fa310befec28f68e8b0862a222d))

### Documentation

- **adr**: Reconcile ADR-0028 to self-seeding corpus canon
  ([#925](https://github.com/Gharib89/crm/pull/925),
  [`da5236a`](https://github.com/Gharib89/crm/commit/da5236a271deed9d04bf0ed2446b8f6d96344403))

- **evals**: Document tier/source curation metadata + bulk cluster coverage
  ([#924](https://github.com/Gharib89/crm/pull/924),
  [`21a8019`](https://github.com/Gharib89/crm/commit/21a8019fcfdd1fa310befec28f68e8b0862a222d))

- **self-update**: Distinguish a successful restore from a failed one
  ([#933](https://github.com/Gharib89/crm/pull/933),
  [`2ced455`](https://github.com/Gharib89/crm/commit/2ced455e24e2a957e25fd39f0a8793413561f763))

- **self-update**: Document the windows in-place bundle swap
  ([#933](https://github.com/Gharib89/crm/pull/933),
  [`2ced455`](https://github.com/Gharib89/crm/commit/2ced455e24e2a957e25fd39f0a8793413561f763))

### Testing

- **evals**: Disclose scored-vs-advisory + scope README table to do-tasks
  ([#928](https://github.com/Gharib89/crm/pull/928),
  [`0c9dabc`](https://github.com/Gharib89/crm/commit/0c9dabca6e00cdca6dd173d95e16cd4ea0915919))

- **evals**: Disclose why impersonation is feasibility not do
  ([#928](https://github.com/Gharib89/crm/pull/928),
  [`0c9dabc`](https://github.com/Gharib89/crm/commit/0c9dabca6e00cdca6dd173d95e16cd4ea0915919))

- **evals**: Firsthand feasibility corpus batch ([#930](https://github.com/Gharib89/crm/pull/930),
  [`b4a19e4`](https://github.com/Gharib89/crm/commit/b4a19e4fbc5b5c319ac4905b68a99fdb295a777b))

- **evals**: Firsthand feasibility corpus batch (#900)
  ([#930](https://github.com/Gharib89/crm/pull/930),
  [`b4a19e4`](https://github.com/Gharib89/crm/commit/b4a19e4fbc5b5c319ac4905b68a99fdb295a777b))

- **evals**: Metadata demand cluster corpus tasks ([#899](https://github.com/Gharib89/crm/pull/899),
  [`1fa45bc`](https://github.com/Gharib89/crm/commit/1fa45bc56689389dbf8713a505075e63be38d3f7))

- **evals**: Security demand cluster corpus tasks ([#928](https://github.com/Gharib89/crm/pull/928),
  [`0c9dabc`](https://github.com/Gharib89/crm/commit/0c9dabca6e00cdca6dd173d95e16cd4ea0915919))

- **evals**: Tighten apps + ribbon feasibility answer keys (CodeRabbit)
  ([#930](https://github.com/Gharib89/crm/pull/930),
  [`b4a19e4`](https://github.com/Gharib89/crm/commit/b4a19e4fbc5b5c319ac4905b68a99fdb295a777b))

- **self-update**: Cover the full windows zip-to-onedir swap chain
  ([#933](https://github.com/Gharib89/crm/pull/933),
  [`2ced455`](https://github.com/Gharib89/crm/commit/2ced455e24e2a957e25fd39f0a8793413561f763))


## v1.77.0 (2026-07-24)

### Bug Fixes

- Best-effort cascade preview + soften audit-doc overclaims
  ([#920](https://github.com/Gharib89/crm/pull/920),
  [`ac1ca85`](https://github.com/Gharib89/crm/commit/ac1ca8550c46b6405139411d43262694c00b8a2b))

### Documentation

- Note best-effort cascade preview fallback in skill
  ([#920](https://github.com/Gharib89/crm/pull/920),
  [`ac1ca85`](https://github.com/Gharib89/crm/commit/ac1ca8550c46b6405139411d43262694c00b8a2b))

- Solution audit + add-component cascade confirmation
  ([#920](https://github.com/Gharib89/crm/pull/920),
  [`ac1ca85`](https://github.com/Gharib89/crm/commit/ac1ca8550c46b6405139411d43262694c00b8a2b))

### Features

- Solution audit for cascade / whole-entity drift + add-component cascade confirm
  ([#920](https://github.com/Gharib89/crm/pull/920),
  [`ac1ca85`](https://github.com/Gharib89/crm/commit/ac1ca8550c46b6405139411d43262694c00b8a2b))

- Solution audit for cascade / whole-entity drift + add-component cascade confirm (#916)
  ([#920](https://github.com/Gharib89/crm/pull/920),
  [`ac1ca85`](https://github.com/Gharib89/crm/commit/ac1ca8550c46b6405139411d43262694c00b8a2b))

### Refactoring

- Route #916 cascade keys through component_key + _ENTITY_TYPE
  ([#920](https://github.com/Gharib89/crm/pull/920),
  [`ac1ca85`](https://github.com/Gharib89/crm/commit/ac1ca8550c46b6405139411d43262694c00b8a2b))


## v1.76.0 (2026-07-24)

### Bug Fixes

- **evals**: Don't commit the live org host into public run.json/report.md
  ([#921](https://github.com/Gharib89/crm/pull/921),
  [`0627dd5`](https://github.com/Gharib89/crm/commit/0627dd56e159a733725a15521c529d0ac9fddde3))

### Chores

- **evals**: Skill-eval reporting — report.md, matrix.md, invocation signal, commit policy
  ([#921](https://github.com/Gharib89/crm/pull/921),
  [`0627dd5`](https://github.com/Gharib89/crm/commit/0627dd56e159a733725a15521c529d0ac9fddde3))

### Features

- **evals**: Skill-eval reporting — report.md, matrix.md, invocation signal, commit policy
  ([#921](https://github.com/Gharib89/crm/pull/921),
  [`0627dd5`](https://github.com/Gharib89/crm/commit/0627dd56e159a733725a15521c529d0ac9fddde3))

### Refactoring

- **evals**: Self-review fixes — dedup run scanner, reuse macro, typed split, honest staging
  ([#921](https://github.com/Gharib89/crm/pull/921),
  [`0627dd5`](https://github.com/Gharib89/crm/commit/0627dd56e159a733725a15521c529d0ac9fddde3))


## v1.75.0 (2026-07-23)

### Code Style

- Wrap long signatures, zip strict=, ruff format ([#919](https://github.com/Gharib89/crm/pull/919),
  [`196c370`](https://github.com/Gharib89/crm/commit/196c37035c68fb290fa45de492ae8653bacab11d))

### Features

- Batch solution add-component / remove-component (repeated --id + --components-file, transactional
  $batch) ([#919](https://github.com/Gharib89/crm/pull/919),
  [`196c370`](https://github.com/Gharib89/crm/commit/196c37035c68fb290fa45de492ae8653bacab11d))

### Testing

- Pin UTF-8 encoding on components-file fixture writes
  ([#919](https://github.com/Gharib89/crm/pull/919),
  [`196c370`](https://github.com/Gharib89/crm/commit/196c37035c68fb290fa45de492ae8653bacab11d))


## v1.74.0 (2026-07-23)

### Bug Fixes

- Explicitly $select MetadataId in attribute expand
  ([#918](https://github.com/Gharib89/crm/pull/918),
  [`59a857d`](https://github.com/Gharib89/crm/commit/59a857d90b0ac29baea3dd088662d4198a82ff38))

- Treat componenttype None like missing in resolve loop
  ([#918](https://github.com/Gharib89/crm/pull/918),
  [`59a857d`](https://github.com/Gharib89/crm/commit/59a857d90b0ac29baea3dd088662d4198a82ff38))

### Features

- Solution components --resolve (friendly names + behavior labels)
  ([#918](https://github.com/Gharib89/crm/pull/918),
  [`59a857d`](https://github.com/Gharib89/crm/commit/59a857d90b0ac29baea3dd088662d4198a82ff38))

- Solution components --resolve (friendly names + component-type + behavior labels)
  ([#918](https://github.com/Gharib89/crm/pull/918),
  [`59a857d`](https://github.com/Gharib89/crm/commit/59a857d90b0ac29baea3dd088662d4198a82ff38))

### Refactoring

- Harden --resolve per self-review + docs sync ([#918](https://github.com/Gharib89/crm/pull/918),
  [`59a857d`](https://github.com/Gharib89/crm/commit/59a857d90b0ac29baea3dd088662d4198a82ff38))


## v1.73.1 (2026-07-23)

### Bug Fixes

- Keep single-object projection when a --fields key matches a top-level key
  ([#917](https://github.com/Gharib89/crm/pull/917),
  [`5ba3d94`](https://github.com/Gharib89/crm/commit/5ba3d9433ce12953e408e2130aa9bd4792d62c30))

- Only descend into dict-of-arrays when every element is a row
  ([#917](https://github.com/Gharib89/crm/pull/917),
  [`5ba3d94`](https://github.com/Gharib89/crm/commit/5ba3d9433ce12953e408e2130aa9bd4792d62c30))

- Project --fields inside dict-of-arrays payloads ([#917](https://github.com/Gharib89/crm/pull/917),
  [`5ba3d94`](https://github.com/Gharib89/crm/commit/5ba3d9433ce12953e408e2130aa9bd4792d62c30))

- Project --fields inside dict-of-arrays payloads (e.g. metadata relationships)
  ([#917](https://github.com/Gharib89/crm/pull/917),
  [`5ba3d94`](https://github.com/Gharib89/crm/commit/5ba3d9433ce12953e408e2130aa9bd4792d62c30))

### Documentation

- Document dict-of-arrays --fields projection ([#917](https://github.com/Gharib89/crm/pull/917),
  [`5ba3d94`](https://github.com/Gharib89/crm/commit/5ba3d9433ce12953e408e2130aa9bd4792d62c30))

- State both descent conditions; drop stray apostrophe
  ([#917](https://github.com/Gharib89/crm/pull/917),
  [`5ba3d94`](https://github.com/Gharib89/crm/commit/5ba3d9433ce12953e408e2130aa9bd4792d62c30))


## v1.73.0 (2026-07-20)

### Bug Fixes

- **evals**: Baseline lookup before write; fail-safe subset default; skill-only summary
  ([#911](https://github.com/Gharib89/crm/pull/911),
  [`bcd77a9`](https://github.com/Gharib89/crm/commit/bcd77a95f6fe2c93a223146a702189560a21c34a))

- **evals**: Exclude subset runs from reportability; tidy regression internals
  ([#911](https://github.com/Gharib89/crm/pull/911),
  [`bcd77a9`](https://github.com/Gharib89/crm/commit/bcd77a95f6fe2c93a223146a702189560a21c34a))

### Chores

- **evals**: Skill-eval run presets, k, task selection + advisory regression
  ([#911](https://github.com/Gharib89/crm/pull/911),
  [`bcd77a9`](https://github.com/Gharib89/crm/commit/bcd77a95f6fe2c93a223146a702189560a21c34a))

### Code Style

- **evals**: Satisfy ruff line-length and formatting
  ([#911](https://github.com/Gharib89/crm/pull/911),
  [`bcd77a9`](https://github.com/Gharib89/crm/commit/bcd77a95f6fe2c93a223146a702189560a21c34a))

### Documentation

- **evals**: Document presets, k, selection + advisory regression in eval README
  ([#911](https://github.com/Gharib89/crm/pull/911),
  [`bcd77a9`](https://github.com/Gharib89/crm/commit/bcd77a95f6fe2c93a223146a702189560a21c34a))

### Features

- **evals**: Skill-eval run presets, k, task selection + advisory regression
  ([#911](https://github.com/Gharib89/crm/pull/911),
  [`bcd77a9`](https://github.com/Gharib89/crm/commit/bcd77a95f6fe2c93a223146a702189560a21c34a))

### Testing

- **evals**: Pin utf-8 encoding on run.json read in subset test
  ([#911](https://github.com/Gharib89/crm/pull/911),
  [`bcd77a9`](https://github.com/Gharib89/crm/commit/bcd77a95f6fe2c93a223146a702189560a21c34a))


## v1.72.0 (2026-07-20)

### Bug Fixes

- **evals**: Harden feasibility grading — UnicodeDecodeError + strict bool match
  ([#910](https://github.com/Gharib89/crm/pull/910),
  [`d40a1cc`](https://github.com/Gharib89/crm/commit/d40a1cc4c782924af072a480825a96016159ff49))

- **evals**: Tolerate a BOM in the feasibility answer file; fix task-file rationale
  ([#910](https://github.com/Gharib89/crm/pull/910),
  [`d40a1cc`](https://github.com/Gharib89/crm/commit/d40a1cc4c782924af072a480825a96016159ff49))

### Chores

- **evals**: Add feasibility task kind to the skill eval harness
  ([#910](https://github.com/Gharib89/crm/pull/910),
  [`d40a1cc`](https://github.com/Gharib89/crm/commit/d40a1cc4c782924af072a480825a96016159ff49))

- **evals**: Launch the agent under the ADR-compliant root sandbox
  ([#905](https://github.com/Gharib89/crm/pull/905),
  [`d0e33b6`](https://github.com/Gharib89/crm/commit/d0e33b6db751640b0bc2a0ee76a3e07b424ada23))

- **evals**: Paired skill-eval walking skeleton (Machine B)
  ([#890](https://github.com/Gharib89/crm/pull/890),
  [`5e358e1`](https://github.com/Gharib89/crm/commit/5e358e132f435ebdfaf296dbf08f95a055672e43))

- **evals**: Swap paired eval to Claude Code's built-in Bash sandbox
  ([#907](https://github.com/Gharib89/crm/pull/907),
  [`fe1e8ce`](https://github.com/Gharib89/crm/commit/fe1e8ce889df6b1ae2b5b2dfaf0d988fd16111da))

- **skills**: Harden scripts per review round 1 ([#909](https://github.com/Gharib89/crm/pull/909),
  [`db66f9a`](https://github.com/Gharib89/crm/commit/db66f9a22ca2e4fdfec62f36f5a50e3036b8eb3f))

- **skills**: Script the deterministic steps of ship and merge-gate
  ([#909](https://github.com/Gharib89/crm/pull/909),
  [`db66f9a`](https://github.com/Gharib89/crm/commit/db66f9a22ca2e4fdfec62f36f5a50e3036b8eb3f))

### Code Style

- **evals**: Rewrap two lines to satisfy ruff E501
  ([#910](https://github.com/Gharib89/crm/pull/910),
  [`d40a1cc`](https://github.com/Gharib89/crm/commit/d40a1cc4c782924af072a480825a96016159ff49))

### Features

- **evals**: Feasibility task kind for the skill eval harness
  ([#910](https://github.com/Gharib89/crm/pull/910),
  [`d40a1cc`](https://github.com/Gharib89/crm/commit/d40a1cc4c782924af072a480825a96016159ff49))


## v1.71.0 (2026-07-19)

### Documentation

- Address review round 1 — ADR front matter, wording, harden admin-merge guidance
  ([#902](https://github.com/Gharib89/crm/pull/902),
  [`b22ed41`](https://github.com/Gharib89/crm/commit/b22ed41f6eb492119df388e8631418be75d835af))

- ADR for the crm skill evaluation system ([#874](https://github.com/Gharib89/crm/pull/874),
  [`c40fb28`](https://github.com/Gharib89/crm/commit/c40fb28cec8bdecba5490a363f2825b96fd9d42e))

- Promote agent-memory knowledge into ADRs and contributor docs
  ([#902](https://github.com/Gharib89/crm/pull/902),
  [`b22ed41`](https://github.com/Gharib89/crm/commit/b22ed41f6eb492119df388e8631418be75d835af))

- Promote memory knowledge into repo — ADRs 0029/0030, CI traps, D365 Web API quirks
  ([#902](https://github.com/Gharib89/crm/pull/902),
  [`b22ed41`](https://github.com/Gharib89/crm/commit/b22ed41f6eb492119df388e8631418be75d835af))

- Record on-prem-priority stance in CLAUDE.md
  ([`f33bcbf`](https://github.com/Gharib89/crm/commit/f33bcbf666d5d213c20e1aac20eb551b636084e5))

- **research**: Pilot task harvest — community sourcing validates demand-weighted corpus
  ([#885](https://github.com/Gharib89/crm/pull/885),
  [`9bf00b5`](https://github.com/Gharib89/crm/commit/9bf00b5ac9572156bc1f9927338359060201e175))

- **skill sync**: Sync matt pocock skills
  ([`450092b`](https://github.com/Gharib89/crm/commit/450092b2714468a8054aa32d66aa5574b266f317))

### Features

- Add static skill-lint gate (Machine A) ([#901](https://github.com/Gharib89/crm/pull/901),
  [`f54dfb6`](https://github.com/Gharib89/crm/commit/f54dfb64adc0599a308b259e8bb06c1e4da1acef))

### Refactoring

- Give check_self_containment an explicit (router, references) signature
  ([#901](https://github.com/Gharib89/crm/pull/901),
  [`f54dfb6`](https://github.com/Gharib89/crm/commit/f54dfb64adc0599a308b259e8bb06c1e4da1acef))

- Harden skill-lint self-review findings ([#901](https://github.com/Gharib89/crm/pull/901),
  [`f54dfb6`](https://github.com/Gharib89/crm/commit/f54dfb64adc0599a308b259e8bb06c1e4da1acef))

- Retire skill-bundle checks now owned by the lint gate
  ([#901](https://github.com/Gharib89/crm/pull/901),
  [`f54dfb6`](https://github.com/Gharib89/crm/commit/f54dfb64adc0599a308b259e8bb06c1e4da1acef))

### Testing

- Add static skill-lint gate (Machine A) ([#901](https://github.com/Gharib89/crm/pull/901),
  [`f54dfb6`](https://github.com/Gharib89/crm/commit/f54dfb64adc0599a308b259e8bb06c1e4da1acef))


## v1.70.0 (2026-07-17)

### Bug Fixes

- Harden self-update per review ([#873](https://github.com/Gharib89/crm/pull/873),
  [`7384b70`](https://github.com/Gharib89/crm/commit/7384b70aaf281eaa170f3f443001876c3d8c72c5))

- Preserve payload on failed upgrade; surface refresh failures
  ([#873](https://github.com/Gharib89/crm/pull/873),
  [`7384b70`](https://github.com/Gharib89/crm/commit/7384b70aaf281eaa170f3f443001876c3d8c72c5))

### Documentation

- Document method-aware self-update; type + guard fixes
  ([#873](https://github.com/Gharib89/crm/pull/873),
  [`7384b70`](https://github.com/Gharib89/crm/commit/7384b70aaf281eaa170f3f443001876c3d8c72c5))

- Qualify self-update skill-refresh guarantee (failed upgrade leaves skills untouched)
  ([#873](https://github.com/Gharib89/crm/pull/873),
  [`7384b70`](https://github.com/Gharib89/crm/commit/7384b70aaf281eaa170f3f443001876c3d8c72c5))

### Features

- Make self-update install-method-aware ([#873](https://github.com/Gharib89/crm/pull/873),
  [`7384b70`](https://github.com/Gharib89/crm/commit/7384b70aaf281eaa170f3f443001876c3d8c72c5))

- Make self-update install-method-aware (uv/pipx upgrade, fix broken pip hint)
  ([#873](https://github.com/Gharib89/crm/pull/873),
  [`7384b70`](https://github.com/Gharib89/crm/commit/7384b70aaf281eaa170f3f443001876c3d8c72c5))


## v1.69.5 (2026-07-17)

### Bug Fixes

- **skill**: Hide internal dev skills from bare npx skills add
  ([#869](https://github.com/Gharib89/crm/pull/869),
  [`8bbb323`](https://github.com/Gharib89/crm/commit/8bbb32395273ecf0a05ae0b88b35ef64650babe1))

- **skill**: Make npx skills install banner actually install the crm skill
  ([#869](https://github.com/Gharib89/crm/pull/869),
  [`8bbb323`](https://github.com/Gharib89/crm/commit/8bbb32395273ecf0a05ae0b88b35ef64650babe1))

- **skill**: Make the npx skills install banner actually install the crm skill
  ([#869](https://github.com/Gharib89/crm/pull/869),
  [`8bbb323`](https://github.com/Gharib89/crm/commit/8bbb32395273ecf0a05ae0b88b35ef64650babe1))

- **skill**: Normalize any existing metadata.internal instead of duplicating
  ([#869](https://github.com/Gharib89/crm/pull/869),
  [`8bbb323`](https://github.com/Gharib89/crm/commit/8bbb32395273ecf0a05ae0b88b35ef64650babe1))

### Chores

- Share Claude skills with Codex
  ([`0ce22f7`](https://github.com/Gharib89/crm/commit/0ce22f7a3e447ef09494445287adad4ea0c9999e))

### Code Style

- Ruff format the plugin-manifest regression test ([#869](https://github.com/Gharib89/crm/pull/869),
  [`8bbb323`](https://github.com/Gharib89/crm/commit/8bbb32395273ecf0a05ae0b88b35ef64650babe1))

### Documentation

- **triage**: Record MCP server as out-of-scope ([#610](https://github.com/Gharib89/crm/pull/610),
  [`26dea69`](https://github.com/Gharib89/crm/commit/26dea691cf3b7ee541f4564422e8fc50dc6c2853))

### Testing

- **skill**: Assert manifest points at canonical ./crm/skills
  ([#869](https://github.com/Gharib89/crm/pull/869),
  [`8bbb323`](https://github.com/Gharib89/crm/commit/8bbb32395273ecf0a05ae0b88b35ef64650babe1))


## v1.69.4 (2026-07-13)

### Bug Fixes

- **plugin**: Default plugintypes.name to type name so workflow activities get a designer label
  ([#867](https://github.com/Gharib89/crm/pull/867),
  [`ee80d50`](https://github.com/Gharib89/crm/commit/ee80d50bdc763e67e01efc1c4e0ba8f5331f022e))

### Chores

- Adopt zizmor Actions security auditor + fix workflow hygiene
  ([#865](https://github.com/Gharib89/crm/pull/865),
  [`ba028f2`](https://github.com/Gharib89/crm/commit/ba028f218bb1888a4ce1972e302784c6cd45ea3e))


## v1.69.3 (2026-07-11)

### Bug Fixes

- **ribbon**: Wrap invalid base64 from b64decode at org boundaries
  ([#862](https://github.com/Gharib89/crm/pull/862),
  [`c814021`](https://github.com/Gharib89/crm/commit/c814021986c4008bd50047c33e37790f862b33aa))

### Chores

- Adopt semgrep CE with dry-run-contract house rule
  ([#856](https://github.com/Gharib89/crm/pull/856),
  [`58532fc`](https://github.com/Gharib89/crm/commit/58532fcabb0fc99f03d530c1e86d09eb1d0a2f3d))

- Adopt tooling-sweep quick wins — actionlint, codespell, coverage artifact
  ([#859](https://github.com/Gharib89/crm/pull/859),
  [`1370d28`](https://github.com/Gharib89/crm/commit/1370d284ea0c5874f2b13b5668915d35772b2a18))

- **review**: Wire post-trial review lanes — Copilot round 1 only, CodeRabbit owns iteration
  ([#863](https://github.com/Gharib89/crm/pull/863),
  [`b22bbae`](https://github.com/Gharib89/crm/commit/b22bbaef1fda1ce0df378b5179b4b981230ac054))


## v1.69.2 (2026-07-11)

### Bug Fixes

- Bump ruff target-version to py313 + mechanical UP/B905 sweep
  ([#857](https://github.com/Gharib89/crm/pull/857),
  [`112dbb7`](https://github.com/Gharib89/crm/commit/112dbb713d0efc16396c2034518218837d965020))

### Chores

- Exclude D205 permanently instead of as adoption debt
  ([#855](https://github.com/Gharib89/crm/pull/855),
  [`e253872`](https://github.com/Gharib89/crm/commit/e25387266fa72c94094adaa1fc0da3dafa09c771))


## v1.69.1 (2026-07-11)

### Bug Fixes

- **security**: Resolve initial CodeQL alerts (perms, action pinning, 0o644)
  ([#853](https://github.com/Gharib89/crm/pull/853),
  [`c719f28`](https://github.com/Gharib89/crm/commit/c719f28c435c79da5f6609fcc1f28df56f2d06f0))

### Chores

- Address CodeRabbit review on cloud-ship gh->MCP override
  ([#850](https://github.com/Gharib89/crm/pull/850),
  [`c110f1b`](https://github.com/Gharib89/crm/commit/c110f1b37d8fae50cd468548fa144033cb545bd6))

- Defer fire polling bound to ship's copilot-loop spec
  ([#850](https://github.com/Gharib89/crm/pull/850),
  [`c110f1b`](https://github.com/Gharib89/crm/commit/c110f1b37d8fae50cd468548fa144033cb545bd6))

- Extend cloud-ship gh->MCP override to repo docs (phase-1 claim)
  ([#850](https://github.com/Gharib89/crm/pull/850),
  [`c110f1b`](https://github.com/Gharib89/crm/commit/c110f1b37d8fae50cd468548fa144033cb545bd6))

- Make fire poll-ceiling defer to step-4/5, not "proceed"
  ([#850](https://github.com/Gharib89/crm/pull/850),
  [`c110f1b`](https://github.com/Gharib89/crm/commit/c110f1b37d8fae50cd468548fa144033cb545bd6))

- Reword blocked-hand-off label transform as plain prose
  ([#850](https://github.com/Gharib89/crm/pull/850),
  [`c110f1b`](https://github.com/Gharib89/crm/commit/c110f1b37d8fae50cd468548fa144033cb545bd6))

- Route cloud-ship GitHub ops through MCP connector
  ([#850](https://github.com/Gharib89/crm/pull/850),
  [`c110f1b`](https://github.com/Gharib89/crm/commit/c110f1b37d8fae50cd468548fa144033cb545bd6))


## v1.69.0 (2026-07-11)

### Chores

- **review**: Address round-1 review comments ([#845](https://github.com/Gharib89/crm/pull/845),
  [`aef8fec`](https://github.com/Gharib89/crm/commit/aef8fec3e0e0bdcc16bb041ab79debd2f624286d))

- **review**: Wire CodeRabbit engagement into agent PR workflows
  ([#845](https://github.com/Gharib89/crm/pull/845),
  [`aef8fec`](https://github.com/Gharib89/crm/commit/aef8fec3e0e0bdcc16bb041ab79debd2f624286d))

### Documentation

- **review**: Pin --pythonversion in CLAUDE.md lint cmd; note click 8.4.1 raise in ADR 0026
  ([#852](https://github.com/Gharib89/crm/pull/852),
  [`653ee85`](https://github.com/Gharib89/crm/commit/653ee85423b54b7f0988d273affe31b2ad93d41b))

### Features

- Raise Python floor to 3.13 with a single-version policy
  ([#852](https://github.com/Gharib89/crm/pull/852),
  [`653ee85`](https://github.com/Gharib89/crm/commit/653ee85423b54b7f0988d273affe31b2ad93d41b))


## v1.68.3 (2026-07-11)

### Bug Fixes

- Re-anchor type-ignore comments detached by the reformat
  ([#844](https://github.com/Gharib89/crm/pull/844),
  [`31a9aa3`](https://github.com/Gharib89/crm/commit/31a9aa3986c58471776768fe83320426ae286713))

- Repair autofix-removed re-exports, apply UP unsafe fixes, scoped ignores
  ([#844](https://github.com/Gharib89/crm/pull/844),
  [`31a9aa3`](https://github.com/Gharib89/crm/commit/31a9aa3986c58471776768fe83320426ae286713))

- Resolve remaining ruff findings (E501, B904, B023, F841, D41x, E741, F402)
  ([#844](https://github.com/Gharib89/crm/pull/844),
  [`31a9aa3`](https://github.com/Gharib89/crm/commit/31a9aa3986c58471776768fe83320426ae286713))

### Chores

- Add ruff config, dev deps, pre-commit hook, CI lint steps
  ([#844](https://github.com/Gharib89/crm/pull/844),
  [`31a9aa3`](https://github.com/Gharib89/crm/commit/31a9aa3986c58471776768fe83320426ae286713))

- Adopt ruff lint + format with pre-commit hook and CI gate
  ([#844](https://github.com/Gharib89/crm/pull/844),
  [`31a9aa3`](https://github.com/Gharib89/crm/commit/31a9aa3986c58471776768fe83320426ae286713))

- **review**: Derive all reviewers from the canonical coding-standards doc
  ([#842](https://github.com/Gharib89/crm/pull/842),
  [`d45a0e7`](https://github.com/Gharib89/crm/commit/d45a0e7fdf279762db39fb9b07ffce89ff7f0d96))

### Code Style

- One-time whole-tree ruff format + autofixes ([#844](https://github.com/Gharib89/crm/pull/844),
  [`31a9aa3`](https://github.com/Gharib89/crm/commit/31a9aa3986c58471776768fe83320426ae286713))

### Documentation

- Record D205 adoption debt in the canonical standards doc
  ([#844](https://github.com/Gharib89/crm/pull/844),
  [`31a9aa3`](https://github.com/Gharib89/crm/commit/31a9aa3986c58471776768fe83320426ae286713))

- **contributing**: Add canonical coding-standards.md
  ([#836](https://github.com/Gharib89/crm/pull/836),
  [`fa821c4`](https://github.com/Gharib89/crm/commit/fa821c462e72dec837275dd120cc89202f84eff4))


## v1.68.2 (2026-07-11)

### Bug Fixes

- Address Copilot review on safe_xml messaging ([#841](https://github.com/Gharib89/crm/pull/841),
  [`7f9def7`](https://github.com/Gharib89/crm/commit/7f9def70a5d74a9f1fedfcd57e5696b5e2ada582))

- Harden org-supplied XML parsing against entity-expansion bombs
  ([#841](https://github.com/Gharib89/crm/pull/841),
  [`7f9def7`](https://github.com/Gharib89/crm/commit/7f9def70a5d74a9f1fedfcd57e5696b5e2ada582))

- Wrap corrupt-export zip errors in _rewrite_customizations
  ([#841](https://github.com/Gharib89/crm/pull/841),
  [`7f9def7`](https://github.com/Gharib89/crm/commit/7f9def70a5d74a9f1fedfcd57e5696b5e2ada582))

### Chores

- **review**: Add tuned .coderabbit.yaml ([#840](https://github.com/Gharib89/crm/pull/840),
  [`f08b0ec`](https://github.com/Gharib89/crm/commit/f08b0ece1412551582f134523093ed52c7b39c53))

### Documentation

- **research**: Code-quality tooling sweep — 7-item shortlist beyond CodeRabbit/CodeQL
  ([#823](https://github.com/Gharib89/crm/pull/823),
  [`5118dcd`](https://github.com/Gharib89/crm/commit/5118dcd42e1632a2c76c7fb0d774fe3ecdb9a067))


## v1.68.1 (2026-07-11)

### Bug Fixes

- **metadata**: Add --behavior to update-attribute for the one-time datetime behavior change
  ([#834](https://github.com/Gharib89/crm/pull/834),
  [`4bd894c`](https://github.com/Gharib89/crm/commit/4bd894c7a7a51f57454ed9fc645ff65fbe08536f))


## v1.68.0 (2026-07-11)

### Bug Fixes

- **cli**: Honor trailing --json/--jq in the passive update-check guard
  ([#835](https://github.com/Gharib89/crm/pull/835),
  [`f654de9`](https://github.com/Gharib89/crm/commit/f654de9b8d040a72afa902e7392c0908d2a79beb))

- **cli**: Skip --fields/--jq values in the JSON-mode argv scan
  ([#835](https://github.com/Gharib89/crm/pull/835),
  [`f654de9`](https://github.com/Gharib89/crm/commit/f654de9b8d040a72afa902e7392c0908d2a79beb))

### Chores

- **skills**: Strip model-invocation flag in user-dir source too
  ([`1096124`](https://github.com/Gharib89/crm/commit/1096124ee989bc4984e395e6cde397583ee9ca6c))

### Documentation

- Add customizations-as-code golden-workflow guide + skill spine
  ([#815](https://github.com/Gharib89/crm/pull/815),
  [`95ca069`](https://github.com/Gharib89/crm/commit/95ca069aaa31c3dd226b914c5dbd777ccdc66517))

- Address Copilot round 2 — crm prefix in spine, unsplit code spans
  ([#815](https://github.com/Gharib89/crm/pull/815),
  [`95ca069`](https://github.com/Gharib89/crm/commit/95ca069aaa31c3dd226b914c5dbd777ccdc66517))

- Document dual-position global options ([#835](https://github.com/Gharib89/crm/pull/835),
  [`f654de9`](https://github.com/Gharib89/crm/commit/f654de9b8d040a72afa902e7392c0908d2a79beb))

- Fix stale-plan anchor + clarify plug-in projection in customizations-as-code guide
  ([#815](https://github.com/Gharib89/crm/pull/815),
  [`95ca069`](https://github.com/Gharib89/crm/commit/95ca069aaa31c3dd226b914c5dbd777ccdc66517))

- Make convergence-verify steps read-only (--dry-run)
  ([#815](https://github.com/Gharib89/crm/pull/815),
  [`95ca069`](https://github.com/Gharib89/crm/commit/95ca069aaa31c3dd226b914c5dbd777ccdc66517))

- Pass doc-example + skill-bundle gates; tighten skill spine
  ([#815](https://github.com/Gharib89/crm/pull/815),
  [`95ca069`](https://github.com/Gharib89/crm/commit/95ca069aaa31c3dd226b914c5dbd777ccdc66517))

- **research**: CodeQL evaluation — go on default setup + security-extended
  ([#822](https://github.com/Gharib89/crm/pull/822),
  [`1eca9d3`](https://github.com/Gharib89/crm/commit/1eca9d34fd41ec8e29f45509f59cf264d9bcfd69))

- **research**: CodeRabbit OSS plan eligibility + PR-level surface
  ([#820](https://github.com/Gharib89/crm/pull/820),
  [`19f94ff`](https://github.com/Gharib89/crm/commit/19f94ffd3d22613a34b3ea1da6ba1e3561d93cd8))

- **skills**: Address Copilot round 1 on audit-crm-skill snippets
  ([#816](https://github.com/Gharib89/crm/pull/816),
  [`94a1f4f`](https://github.com/Gharib89/crm/commit/94a1f4f15de3406d38a9604d6ba65d71fd378084))

- **skills**: Fix stale claims, add D365 best-practice gotchas, trim --help restatements
  ([#816](https://github.com/Gharib89/crm/pull/816),
  [`94a1f4f`](https://github.com/Gharib89/crm/commit/94a1f4f15de3406d38a9604d6ba65d71fd378084))

- **skills**: Register-image --step matches name or GUID, not name only
  ([#816](https://github.com/Gharib89/crm/pull/816),
  [`94a1f4f`](https://github.com/Gharib89/crm/commit/94a1f4f15de3406d38a9604d6ba65d71fd378084))

### Features

- **cli**: Accept --json/--fields/--jq/--profile/--dry-run after the subcommand
  ([#835](https://github.com/Gharib89/crm/pull/835),
  [`f654de9`](https://github.com/Gharib89/crm/commit/f654de9b8d040a72afa902e7392c0908d2a79beb))


## v1.67.0 (2026-07-10)

### Documentation

- **apply**: Document UI kinds in the approval-gated plan loop
  ([#813](https://github.com/Gharib89/crm/pull/813),
  [`20f60ef`](https://github.com/Gharib89/crm/commit/20f60efe4595b5e6fe766470e158654b2b4f8457))

### Features

- **apply**: Plan artifact + prune cover UI kinds (closes PRD #791)
  ([#813](https://github.com/Gharib89/crm/pull/813),
  [`20f60ef`](https://github.com/Gharib89/crm/commit/20f60efe4595b5e6fe766470e158654b2b4f8457))

- **apply**: Record UI-kind changed-field set in the plan artifact
  ([#813](https://github.com/Gharib89/crm/pull/813),
  [`20f60ef`](https://github.com/Gharib89/crm/commit/20f60efe4595b5e6fe766470e158654b2b4f8457))


## v1.66.1 (2026-07-10)

### Bug Fixes

- **apply**: App-publish and read back model-driven apps so apply-created apps are visible
  ([#812](https://github.com/Gharib89/crm/pull/812),
  [`fba9953`](https://github.com/Gharib89/crm/commit/fba995347246992efa80a16d8feb89f6e6778c17))


## v1.66.0 (2026-07-10)

### Bug Fixes

- **export-spec**: Warn on failed app-bindings read; fail-fast e2e poll
  ([#811](https://github.com/Gharib89/crm/pull/811),
  [`02f3bf9`](https://github.com/Gharib89/crm/commit/02f3bf91d45a1c221df5b722eccd105a28fe57c4))

### Features

- **export-spec**: Project model-driven apps + sitemap
  ([#811](https://github.com/Gharib89/crm/pull/811),
  [`02f3bf9`](https://github.com/Gharib89/crm/commit/02f3bf91d45a1c221df5b722eccd105a28fe57c4))

- **export-spec**: Project model-driven apps + sitemap (#797)
  ([#811](https://github.com/Gharib89/crm/pull/811),
  [`02f3bf9`](https://github.com/Gharib89/crm/commit/02f3bf91d45a1c221df5b722eccd105a28fe57c4))

### Performance Improvements

- **export-spec**: Filter app bindings-count query server-side
  ([#811](https://github.com/Gharib89/crm/pull/811),
  [`02f3bf9`](https://github.com/Gharib89/crm/commit/02f3bf91d45a1c221df5b722eccd105a28fe57c4))


## v1.65.0 (2026-07-10)

### Features

- **apply**: Converge app component set + sitemap on re-apply
  ([#810](https://github.com/Gharib89/crm/pull/810),
  [`5febbd1`](https://github.com/Gharib89/crm/commit/5febbd18d9d6e963d029fa0a2951a936d0e1ae30))


## v1.64.0 (2026-07-10)

### Bug Fixes

- **apply**: Fail hard when a created app's id can't be resolved
  ([#808](https://github.com/Gharib89/crm/pull/808),
  [`97ec6a1`](https://github.com/Gharib89/crm/commit/97ec6a12c72863850af1091d9633ca8d18cf680c))

### Documentation

- **apply**: Document apps: spec create path (model-driven app + sitemap)
  ([#808](https://github.com/Gharib89/crm/pull/808),
  [`97ec6a1`](https://github.com/Gharib89/crm/commit/97ec6a12c72863850af1091d9633ca8d18cf680c))

### Features

- **apply**: Apps: spec create path — model-driven app + sitemap
  ([#808](https://github.com/Gharib89/crm/pull/808),
  [`97ec6a1`](https://github.com/Gharib89/crm/commit/97ec6a12c72863850af1091d9633ca8d18cf680c))

- **apply**: Model-driven app + sitemap spec create path
  ([#808](https://github.com/Gharib89/crm/pull/808),
  [`97ec6a1`](https://github.com/Gharib89/crm/commit/97ec6a12c72863850af1091d9633ca8d18cf680c))

### Refactoring

- **apply**: Drop redundant _require in app-block validation
  ([#808](https://github.com/Gharib89/crm/pull/808),
  [`97ec6a1`](https://github.com/Gharib89/crm/commit/97ec6a12c72863850af1091d9633ca8d18cf680c))

### Testing

- **apply**: Live e2e for apps: create path; surface sitemapid
  ([#808](https://github.com/Gharib89/crm/pull/808),
  [`97ec6a1`](https://github.com/Gharib89/crm/commit/97ec6a12c72863850af1091d9633ca8d18cf680c))


## v1.63.0 (2026-07-10)

### Bug Fixes

- **apply**: Qualify forms dry-run diff keys by scope (Copilot round 2)
  ([#807](https://github.com/Gharib89/crm/pull/807),
  [`b83e9aa`](https://github.com/Gharib89/crm/commit/b83e9aa3fa505e7c29282abb9925165691ee5f39))

### Features

- **apply**: Converge or refuse drift in spec forms: blocks
  ([#807](https://github.com/Gharib89/crm/pull/807),
  [`b83e9aa`](https://github.com/Gharib89/crm/commit/b83e9aa3fa505e7c29282abb9925165691ee5f39))

- **apply**: Converge or refuse drift in spec forms: blocks (#793)
  ([#807](https://github.com/Gharib89/crm/pull/807),
  [`b83e9aa`](https://github.com/Gharib89/crm/commit/b83e9aa3fa505e7c29282abb9925165691ee5f39))

### Refactoring

- **apply**: Harden handler-prop validation + reorder perf (Copilot round 1)
  ([#807](https://github.com/Gharib89/crm/pull/807),
  [`b83e9aa`](https://github.com/Gharib89/crm/commit/b83e9aa3fa505e7c29282abb9925165691ee5f39))

### Testing

- **apply**: Fix pyright reportOptionalMemberAccess in forms reconcile test
  ([#807](https://github.com/Gharib89/crm/pull/807),
  [`b83e9aa`](https://github.com/Gharib89/crm/commit/b83e9aa3fa505e7c29282abb9925165691ee5f39))

- **apply**: Live e2e + section-order coverage; docs-sync for forms reconcile
  ([#807](https://github.com/Gharib89/crm/pull/807),
  [`b83e9aa`](https://github.com/Gharib89/crm/commit/b83e9aa3fa505e7c29282abb9925165691ee5f39))

- **apply**: Make forms-refuse e2e spec validation-valid
  ([#807](https://github.com/Gharib89/crm/pull/807),
  [`b83e9aa`](https://github.com/Gharib89/crm/commit/b83e9aa3fa505e7c29282abb9925165691ee5f39))


## v1.62.0 (2026-07-10)

### Documentation

- **export-spec**: Clarify skipped-bucket channel and envelope meta
  ([#806](https://github.com/Gharib89/crm/pull/806),
  [`65ba217`](https://github.com/Gharib89/crm/commit/65ba2173df4ddbc093ffb3c1d3a6e1ab47b1363a))

### Features

- **export-spec**: Project entity forms (seedable round-trip)
  ([#806](https://github.com/Gharib89/crm/pull/806),
  [`65ba217`](https://github.com/Gharib89/crm/commit/65ba2173df4ddbc093ffb3c1d3a6e1ab47b1363a))


## v1.61.0 (2026-07-10)

### Bug Fixes

- **apply**: Reject non-mapping form sub-blocks with a clean usage error
  ([#805](https://github.com/Gharib89/crm/pull/805),
  [`562ce27`](https://github.com/Gharib89/crm/commit/562ce27c2021dea0b9b5b471ac41053190f40709))

- **apply**: Report resolved form name/formid, not the placeholder
  ([#805](https://github.com/Gharib89/crm/pull/805),
  [`562ce27`](https://github.com/Gharib89/crm/commit/562ce27c2021dea0b9b5b471ac41053190f40709))

- **apply**: Tighten forms: spec validation up front
  ([#805](https://github.com/Gharib89/crm/pull/805),
  [`562ce27`](https://github.com/Gharib89/crm/commit/562ce27c2021dea0b9b5b471ac41053190f40709))

- **apply**: Treat `columns: null` as absent in form convergence
  ([#805](https://github.com/Gharib89/crm/pull/805),
  [`562ce27`](https://github.com/Gharib89/crm/commit/562ce27c2021dea0b9b5b471ac41053190f40709))

- **tests**: Type-clean forms-phase test helper for CI pyright
  ([#805](https://github.com/Gharib89/crm/pull/805),
  [`562ce27`](https://github.com/Gharib89/crm/commit/562ce27c2021dea0b9b5b471ac41053190f40709))

### Documentation

- **research**: Verify customizations-as-code market claims
  ([#801](https://github.com/Gharib89/crm/pull/801),
  [`3fc6299`](https://github.com/Gharib89/crm/commit/3fc6299db406a6efd0c6f960c1a60fb46feea9dd))

### Features

- **apply**: Converge entity forms from a spec forms: block
  ([#805](https://github.com/Gharib89/crm/pull/805),
  [`562ce27`](https://github.com/Gharib89/crm/commit/562ce27c2021dea0b9b5b471ac41053190f40709))

### Testing

- **apply**: Cover forms --stage-only + clarify apply_form_spec docstring
  ([#805](https://github.com/Gharib89/crm/pull/805),
  [`562ce27`](https://github.com/Gharib89/crm/commit/562ce27c2021dea0b9b5b471ac41053190f40709))


## v1.60.0 (2026-07-10)

### Bug Fixes

- Honest totals + None-safe human rendering in org brief
  ([#804](https://github.com/Gharib89/crm/pull/804),
  [`553f706`](https://github.com/Gharib89/crm/commit/553f7067094b0fbd370f26427fbc8b9879c3d46f))

- Make org brief request budget truly constant + generic docs placeholders
  ([#804](https://github.com/Gharib89/crm/pull/804),
  [`553f706`](https://github.com/Gharib89/crm/commit/553f7067094b0fbd370f26427fbc8b9879c3d46f))

### Documentation

- Clarify export-gap docstrings + sharpen completeness diagnostic
  ([#789](https://github.com/Gharib89/crm/pull/789),
  [`09cc3ed`](https://github.com/Gharib89/crm/commit/09cc3edc5fda5735afa6a2b6efc3ca3a4d5c297b))

- Tighten export-gap contract comments to modelled surface
  ([#789](https://github.com/Gharib89/crm/pull/789),
  [`09cc3ed`](https://github.com/Gharib89/crm/commit/09cc3edc5fda5735afa6a2b6efc3ca3a4d5c297b))

### Features

- Add `crm org brief` — one-call agent-first org inventory
  ([#804](https://github.com/Gharib89/crm/pull/804),
  [`553f706`](https://github.com/Gharib89/crm/commit/553f7067094b0fbd370f26427fbc8b9879c3d46f))

### Performance Improvements

- Narrow org brief $count reads with $select; clarify workflow page bound
  ([#804](https://github.com/Gharib89/crm/pull/804),
  [`553f706`](https://github.com/Gharib89/crm/commit/553f7067094b0fbd370f26427fbc8b9879c3d46f))

### Testing

- Prove EXPORTED_KEYS emit via maximal-payload roundtrip
  ([#799](https://github.com/Gharib89/crm/pull/799),
  [`f3dc245`](https://github.com/Gharib89/crm/commit/f3dc24529307d134f510e9611dfdeddaf6d10aa2))

- Prove EXPORTED_KEYS emit via maximal-payload roundtrip (#788)
  ([#799](https://github.com/Gharib89/crm/pull/799),
  [`f3dc245`](https://github.com/Gharib89/crm/commit/f3dc24529307d134f510e9611dfdeddaf6d10aa2))

- Reify export-spec adapter gaps as data + contract test
  ([#789](https://github.com/Gharib89/crm/pull/789),
  [`09cc3ed`](https://github.com/Gharib89/crm/commit/09cc3edc5fda5735afa6a2b6efc3ca3a4d5c297b))

- Reify export-spec adapter gaps as data + contract test (#787)
  ([#789](https://github.com/Gharib89/crm/pull/789),
  [`09cc3ed`](https://github.com/Gharib89/crm/commit/09cc3edc5fda5735afa6a2b6efc3ca3a4d5c297b))

- Report both directions in roundtrip-coverage guard message
  ([#799](https://github.com/Gharib89/crm/pull/799),
  [`f3dc245`](https://github.com/Gharib89/crm/commit/f3dc24529307d134f510e9611dfdeddaf6d10aa2))


## v1.59.1 (2026-07-10)

### Bug Fixes

- **forms**: Address review — placeholder GUIDs, case-insensitive preserve
  ([#786](https://github.com/Gharib89/crm/pull/786),
  [`1bd2a65`](https://github.com/Gharib89/crm/commit/1bd2a65dfaa42bde254e20a0adbb9de3e03d98c2))

- **forms**: Clone forms with a custom-control subgrid descriptor
  ([#786](https://github.com/Gharib89/crm/pull/786),
  [`1bd2a65`](https://github.com/Gharib89/crm/commit/1bd2a65dfaa42bde254e20a0adbb9de3e03d98c2))

### Documentation

- **xml_edit**: Note regenerate_guids preserve is value-scoped
  ([#786](https://github.com/Gharib89/crm/pull/786),
  [`1bd2a65`](https://github.com/Gharib89/crm/commit/1bd2a65dfaa42bde254e20a0adbb9de3e03d98c2))


## v1.59.0 (2026-07-09)

### Documentation

- Fix --to → --output in ribbon apply flow references (#784 review)
  ([#784](https://github.com/Gharib89/crm/pull/784),
  [`5b0c272`](https://github.com/Gharib89/crm/commit/5b0c2726c07d5caf12b14074148c8f55eb3f7b04))

### Features

- Ribbon working-copy flow — offline --diff-file edits + ribbon apply
  ([#784](https://github.com/Gharib89/crm/pull/784),
  [`5b0c272`](https://github.com/Gharib89/crm/commit/5b0c2726c07d5caf12b14074148c8f55eb3f7b04))

### Testing

- Fix pyright errors in ribbon working-copy tests ([#784](https://github.com/Gharib89/crm/pull/784),
  [`5b0c272`](https://github.com/Gharib89/crm/commit/5b0c2726c07d5caf12b14074148c8f55eb3f7b04))


## v1.58.1 (2026-07-09)

### Bug Fixes

- Exit 2 for a half-supplied disassociate flag pair
  ([#783](https://github.com/Gharib89/crm/pull/783),
  [`66d1e90`](https://github.com/Gharib89/crm/commit/66d1e905a0f053f32d6468a43ec72f6892f88aee))

- Reject invalid input and harden edge cases across nine commands
  ([#783](https://github.com/Gharib89/crm/pull/783),
  [`66d1e90`](https://github.com/Gharib89/crm/commit/66d1e905a0f053f32d6468a43ec72f6892f88aee))

### Documentation

- Explain the true/false-label compare-to-default guard rationale
  ([#783](https://github.com/Gharib89/crm/pull/783),
  [`66d1e90`](https://github.com/Gharib89/crm/commit/66d1e905a0f053f32d6468a43ec72f6892f88aee))

- Sync plugin image-type and auto-number-format guards with #693
  ([#783](https://github.com/Gharib89/crm/pull/783),
  [`66d1e90`](https://github.com/Gharib89/crm/commit/66d1e905a0f053f32d6468a43ec72f6892f88aee))


## v1.58.0 (2026-07-09)

### Bug Fixes

- Validate plan shape at load so a malformed plan is a clean error
  ([#781](https://github.com/Gharib89/crm/pull/781),
  [`e9940fb`](https://github.com/Gharib89/crm/commit/e9940fb12c0317bbd99e935679bf1b323a74a56f))

### Features

- Execute an approved plan with apply --from-plan (ADR 0022 slice 2)
  ([#781](https://github.com/Gharib89/crm/pull/781),
  [`e9940fb`](https://github.com/Gharib89/crm/commit/e9940fb12c0317bbd99e935679bf1b323a74a56f))

### Testing

- Add # pyright: basic header to marker guard test
  ([#782](https://github.com/Gharib89/crm/pull/782),
  [`55e80fd`](https://github.com/Gharib89/crm/commit/55e80fda24328928bc893da1e088ddde072c98d1))

- Mark shared e2e fixtures with a greppable E2E_MARKER
  ([#782](https://github.com/Gharib89/crm/pull/782),
  [`55e80fd`](https://github.com/Gharib89/crm/commit/55e80fda24328928bc893da1e088ddde072c98d1))

- Mark shared e2e fixtures with a greppable E2E_MARKER (#769)
  ([#782](https://github.com/Gharib89/crm/pull/782),
  [`55e80fd`](https://github.com/Gharib89/crm/commit/55e80fda24328928bc893da1e088ddde072c98d1))

- Satisfy pyright strict in the marker guard test ([#782](https://github.com/Gharib89/crm/pull/782),
  [`55e80fd`](https://github.com/Gharib89/crm/commit/55e80fda24328928bc893da1e088ddde072c98d1))

- Self-seed contacts in odata cursor e2e test ([#780](https://github.com/Gharib89/crm/pull/780),
  [`a6b4841`](https://github.com/Gharib89/crm/commit/a6b4841496e350058582e6d9184daabc18682299))

- Self-seed contacts in odata cursor e2e test so it runs on a bare org (#768)
  ([#780](https://github.com/Gharib89/crm/pull/780),
  [`a6b4841`](https://github.com/Gharib89/crm/commit/a6b4841496e350058582e6d9184daabc18682299))

- Sharpen _marker_prefix wording (self-review) ([#782](https://github.com/Gharib89/crm/pull/782),
  [`55e80fd`](https://github.com/Gharib89/crm/commit/55e80fda24328928bc893da1e088ddde072c98d1))


## v1.57.0 (2026-07-09)

### Bug Fixes

- Pin an unreadable payload as null instead of aborting the plan write
  ([#778](https://github.com/Gharib89/crm/pull/778),
  [`611d25d`](https://github.com/Gharib89/crm/commit/611d25dd6a3553bf1d46f8df7ade5c5ca553b5a7))

### Features

- Serialize the dry-run apply drift report as a plan artifact (-o/--plan-out)
  ([#778](https://github.com/Gharib89/crm/pull/778),
  [`611d25d`](https://github.com/Gharib89/crm/commit/611d25dd6a3553bf1d46f8df7ade5c5ca553b5a7))

### Refactoring

- Stream payload hashing and include resolved path in read error
  ([#778](https://github.com/Gharib89/crm/pull/778),
  [`611d25d`](https://github.com/Gharib89/crm/commit/611d25dd6a3553bf1d46f8df7ade5c5ca553b5a7))


## v1.56.1 (2026-07-09)

### Bug Fixes

- **test**: Remove leaked ribbon button before deleting its icon web resource
  ([#779](https://github.com/Gharib89/crm/pull/779),
  [`f9e6e0e`](https://github.com/Gharib89/crm/commit/f9e6e0e5adb1a7c1efc8c13f8c87a96d2488ce27))

### Chores

- **build**: Bundle jq engine in PyInstaller binaries
  ([#777](https://github.com/Gharib89/crm/pull/777),
  [`21947d7`](https://github.com/Gharib89/crm/commit/21947d7022d5479d137e3dca9b61cf4e6df0457b))


## v1.56.0 (2026-07-09)

### Bug Fixes

- Route --jq eval-error through the canonical error envelope
  ([#776](https://github.com/Gharib89/crm/pull/776),
  [`fc0f56a`](https://github.com/Gharib89/crm/commit/fc0f56a85c6914613fe9abb238e624242bafc762))

### Chores

- Color-code e2e_all.py live output by test outcome
  ([`89f2279`](https://github.com/Gharib89/crm/commit/89f2279cc6b539b96ea2994423e1df7a0a7aaed3))

### Documentation

- Document global --jq output shaper ([#776](https://github.com/Gharib89/crm/pull/776),
  [`fc0f56a`](https://github.com/Gharib89/crm/commit/fc0f56a85c6914613fe9abb238e624242bafc762))

### Features

- Add global --jq output shaper for --json payloads
  ([#776](https://github.com/Gharib89/crm/pull/776),
  [`fc0f56a`](https://github.com/Gharib89/crm/commit/fc0f56a85c6914613fe9abb238e624242bafc762))


## v1.55.0 (2026-07-09)

### Features

- Global --fields output projection at the emit seam
  ([#772](https://github.com/Gharib89/crm/pull/772),
  [`377c0be`](https://github.com/Gharib89/crm/commit/377c0be0b7fdc0768f4fa288fd78eaee048a1410))


## v1.54.0 (2026-07-09)

### Features

- Add ribbon button icon support (add-button flags + set-icon verb)
  ([`97b791c`](https://github.com/Gharib89/crm/commit/97b791cafa0a0c91cfebe83c8dcd8f29850c4f84))


## v1.53.3 (2026-07-09)

### Bug Fixes

- Retry CustomizationLockException on all customization writes
  ([#774](https://github.com/Gharib89/crm/pull/774),
  [`a8064eb`](https://github.com/Gharib89/crm/commit/a8064eb7fa047a60cd9921577c6c37a9ea0f051b))

- Ribbon set-label/set-rules guide to publish when staged diff is empty
  ([#766](https://github.com/Gharib89/crm/pull/766),
  [`05926ea`](https://github.com/Gharib89/crm/commit/05926ea5194352736addec953087b41f03bc4141))


## v1.53.2 (2026-07-09)

### Bug Fixes

- Convert validation-before-backend bad-argument sites to usage errors (exit 2)
  ([#770](https://github.com/Gharib89/crm/pull/770),
  [`8a502d8`](https://github.com/Gharib89/crm/commit/8a502d84a9e44986abda0b37bc1ae5abaa1c09fb))

- Keep empty --file/--xml-file as exit-1 content error, not a usage error
  ([#770](https://github.com/Gharib89/crm/pull/770),
  [`8a502d8`](https://github.com/Gharib89/crm/commit/8a502d84a9e44986abda0b37bc1ae5abaa1c09fb))

### Documentation

- Align exit-code contract notes with the usage-error reclassification
  ([#770](https://github.com/Gharib89/crm/pull/770),
  [`8a502d8`](https://github.com/Gharib89/crm/commit/8a502d84a9e44986abda0b37bc1ae5abaa1c09fb))

- **adr**: Reopen ADR 0012 — free durable cloud e2e org
  ([#760](https://github.com/Gharib89/crm/pull/760),
  [`dca1c4f`](https://github.com/Gharib89/crm/commit/dca1c4f212e184d42e7d35f8064e9e7b934fd86e))


## v1.53.1 (2026-07-09)

### Bug Fixes

- Add canonical --user-owned/--user-id/--display flags with hidden aliases
  ([#765](https://github.com/Gharib89/crm/pull/765),
  [`b3b2848`](https://github.com/Gharib89/crm/commit/b3b2848d0ced366b46047be268aeab57d5414637))


## v1.53.0 (2026-07-09)

### Bug Fixes

- Bulk-detect reports flagged records, not pairs ([#761](https://github.com/Gharib89/crm/pull/761),
  [`f823283`](https://github.com/Gharib89/crm/commit/f823283ad8a25bb426861d41f7f99e7ea1c2647f))

- Fail fast on malformed FetchXML; narrow dry-run test comment
  ([#761](https://github.com/Gharib89/crm/pull/761),
  [`f823283`](https://github.com/Gharib89/crm/commit/f823283ad8a25bb426861d41f7f99e7ea1c2647f))

- Follow paging in bulk-detect result read; placeholder test GUID
  ([#761](https://github.com/Gharib89/crm/pull/761),
  [`f823283`](https://github.com/Gharib89/crm/commit/f823283ad8a25bb426861d41f7f99e7ea1c2647f))

- Wrap app set-sitemap --xml-file read in clean error envelope
  ([#755](https://github.com/Gharib89/crm/pull/755),
  [`f8f92ff`](https://github.com/Gharib89/crm/commit/f8f92ff789efc472a6519967f2784ce3e7fb056a))

### Documentation

- Include job_name in bulk-detect examples; assert full pair in e2e
  ([#761](https://github.com/Gharib89/crm/pull/761),
  [`f823283`](https://github.com/Gharib89/crm/commit/f823283ad8a25bb426861d41f7f99e7ea1c2647f))

### Features

- Dup bulk-detect verb wrapping BulkDetectDuplicates job
  ([#761](https://github.com/Gharib89/crm/pull/761),
  [`f823283`](https://github.com/Gharib89/crm/commit/f823283ad8a25bb426861d41f7f99e7ea1c2647f))


## v1.52.1 (2026-07-09)

### Bug Fixes

- Address Copilot review — presence-based alias precedence, docstring
  ([#763](https://github.com/Gharib89/crm/pull/763),
  [`69e7d08`](https://github.com/Gharib89/crm/commit/69e7d0890d2946a2f87d1285eb6a024d2c869a47))

- Canonical --order-by for OData ordering with hidden aliases
  ([#763](https://github.com/Gharib89/crm/pull/763),
  [`69e7d08`](https://github.com/Gharib89/crm/commit/69e7d0890d2946a2f87d1285eb6a024d2c869a47))

### Chores

- **skills**: Sync-skills tool + vendor personal skills
  ([#762](https://github.com/Gharib89/crm/pull/762),
  [`88c328d`](https://github.com/Gharib89/crm/commit/88c328d8111cd9e5228a4e45eec8045a920e84c7))

### Documentation

- **merge-gate**: Harden review-skill invocation, e2e completion, issues section
  ([`99989bf`](https://github.com/Gharib89/crm/commit/99989bf7670fee885087153fbe04c79309028889))


## v1.52.0 (2026-07-09)

### Features

- Audit enablement via --audit/--no-audit on metadata create/update verbs
  ([#759](https://github.com/Gharib89/crm/pull/759),
  [`f5925a9`](https://github.com/Gharib89/crm/commit/f5925a9ce72f4d08c8bd59163af7160981967eed))


## v1.51.24 (2026-07-09)

### Bug Fixes

- Add --secure-configuration to plugin register-step
  ([#758](https://github.com/Gharib89/crm/pull/758),
  [`3fdbfc4`](https://github.com/Gharib89/crm/commit/3fdbfc4c07fc982e8dab880e4d36278c7cce75f0))

### Documentation

- Clarify --secure-configuration dry-run echo (Copilot review)
  ([#758](https://github.com/Gharib89/crm/pull/758),
  [`3fdbfc4`](https://github.com/Gharib89/crm/commit/3fdbfc4c07fc982e8dab880e4d36278c7cce75f0))


## v1.51.23 (2026-07-09)

### Bug Fixes

- **profile**: Add SSL-verification toggle to profile edit
  ([#757](https://github.com/Gharib89/crm/pull/757),
  [`1b82dfe`](https://github.com/Gharib89/crm/commit/1b82dfe4d3532352852de34a8fd04060b3ae4b9a))


## v1.51.22 (2026-07-08)

### Bug Fixes

- --publish parity on ribbon add-button/remove and app set-sitemap
  ([#754](https://github.com/Gharib89/crm/pull/754),
  [`edda0a3`](https://github.com/Gharib89/crm/commit/edda0a37f50b04924ac9c0cc41a783434e04ea0f))

- Add --skip-dependency-check and --formatted to solution stage-and-upgrade
  ([#756](https://github.com/Gharib89/crm/pull/756),
  [`de5e239`](https://github.com/Gharib89/crm/commit/de5e2390a42421284e6b8462aab979096832c8e3))


## v1.51.21 (2026-07-08)

### Performance Improvements

- Collapse redundant reads and cap batch Retry-After
  ([#753](https://github.com/Gharib89/crm/pull/753),
  [`0dd27e0`](https://github.com/Gharib89/crm/commit/0dd27e05bbfe23b0ae5185abbb04a2ab313c0779))

### Testing

- Make validate request-count assertions explicitly case-insensitive
  ([#753](https://github.com/Gharib89/crm/pull/753),
  [`0dd27e0`](https://github.com/Gharib89/crm/commit/0dd27e05bbfe23b0ae5185abbb04a2ab313c0779))


## v1.51.20 (2026-07-08)

### Bug Fixes

- Address Copilot review on #703 batching ([#752](https://github.com/Gharib89/crm/pull/752),
  [`c67cf23`](https://github.com/Gharib89/crm/commit/c67cf230291e162771f67111f7b651b258bc92b2))

### Documentation

- Note run_batched $batch retry semantics (#703 review)
  ([#752](https://github.com/Gharib89/crm/pull/752),
  [`c67cf23`](https://github.com/Gharib89/crm/commit/c67cf230291e162771f67111f7b651b258bc92b2))

### Performance Improvements

- Route four N+1 HTTP loops through $batch ([#752](https://github.com/Gharib89/crm/pull/752),
  [`c67cf23`](https://github.com/Gharib89/crm/commit/c67cf230291e162771f67111f7b651b258bc92b2))


## v1.51.19 (2026-07-08)

### Bug Fixes

- Harden apply spec-read + alt-key name-map seam + orphaned temp-file reap (#744 #743 #740 #739)
  ([`43ee3ae`](https://github.com/Gharib89/crm/commit/43ee3ae60f8c963083fa5147df9fd0d8ad4f763f))


## v1.51.18 (2026-07-08)

### Performance Improvements

- Lazy the appmodule saxutils and completion-registry subprocess/tempfile imports
  ([#749](https://github.com/Gharib89/crm/pull/749),
  [`1c9f6ef`](https://github.com/Gharib89/crm/commit/1c9f6efe05e9eeec3e5bf0c6bc71ece7489f3d4b))


## v1.51.17 (2026-07-08)

### Bug Fixes

- Allowlist ADR-0022 rejected/unshipped command examples
  ([#748](https://github.com/Gharib89/crm/pull/748),
  [`e3f9ed2`](https://github.com/Gharib89/crm/commit/e3f9ed27d6d0ceec8a7fcef6b4f877369a8af276))


## v1.51.16 (2026-07-08)

### Bug Fixes

- Preserve lookup schema-name casing and export entity/optionset/view descriptions
  ([#745](https://github.com/Gharib89/crm/pull/745),
  [`dba87c8`](https://github.com/Gharib89/crm/commit/dba87c85ab9b1d23f59af79ad8283711bd9982e7))

### Documentation

- ADR 0022 plan artifact (approval-gated apply) + glossary terms
  ([`5aadace`](https://github.com/Gharib89/crm/commit/5aadacef68f9f2305654d59b528611f085e06bf9))

- Clarify optionset description is applied on create, not update-reconciled
  ([#745](https://github.com/Gharib89/crm/pull/745),
  [`dba87c8`](https://github.com/Gharib89/crm/commit/dba87c85ab9b1d23f59af79ad8283711bd9982e7))


## v1.51.15 (2026-07-08)

### Bug Fixes

- Export Customer columns as the customer kind ([#742](https://github.com/Gharib89/crm/pull/742),
  [`5a7fa62`](https://github.com/Gharib89/crm/commit/5a7fa620d0141810d5bb74721eb9025271415835))

- Truth-pass discoverability surfaces (catalogue, error text, docstring, skill)
  ([#738](https://github.com/Gharib89/crm/pull/738),
  [`b6bd23a`](https://github.com/Gharib89/crm/commit/b6bd23a1c31b9912cc0a8c57ffa1ab899b6e1499))

### Documentation

- Note workflow-run + >5000-row seeds and the count-cache caveat
  ([`8ec3754`](https://github.com/Gharib89/crm/commit/8ec3754fb18634f195bc2728d2fcb465ab7e08e6))


## v1.51.14 (2026-07-08)

### Bug Fixes

- Create profile secret files 0600 and make atomic writes collision-safe
  ([#733](https://github.com/Gharib89/crm/pull/733),
  [`4688d5f`](https://github.com/Gharib89/crm/commit/4688d5fe6fb1edfdabdba9bee05711e4f84a6f28))

- Make atomic-write temp name independent of target name length
  ([#733](https://github.com/Gharib89/crm/pull/733),
  [`4688d5f`](https://github.com/Gharib89/crm/commit/4688d5fe6fb1edfdabdba9bee05711e4f84a6f28))

### Documentation

- Drop dead guides/session-locking.md reference from atomic-write docstring
  ([#733](https://github.com/Gharib89/crm/pull/733),
  [`4688d5f`](https://github.com/Gharib89/crm/commit/4688d5fe6fb1edfdabdba9bee05711e4f84a6f28))

### Testing

- Scope concurrent-writer stress test to POSIX ([#733](https://github.com/Gharib89/crm/pull/733),
  [`4688d5f`](https://github.com/Gharib89/crm/commit/4688d5fe6fb1edfdabdba9bee05711e4f84a6f28))


## v1.51.13 (2026-07-08)

### Bug Fixes

- Degrade alt-key column-type lookup gracefully; use explicit BOM escapes in tests
  ([#731](https://github.com/Gharib89/crm/pull/731),
  [`a8f1a9a`](https://github.com/Gharib89/crm/commit/a8f1a9afb4ac02215b84e66f4e6a28b513da185b))

- Make file-boundary reads UTF-8/BOM-tolerant and alt-key CSV values type-correct
  ([#731](https://github.com/Gharib89/crm/pull/731),
  [`a8f1a9a`](https://github.com/Gharib89/crm/commit/a8f1a9afb4ac02215b84e66f4e6a28b513da185b))

- Resolve alt-key column types through the cached name-map seam
  ([#731](https://github.com/Gharib89/crm/pull/731),
  [`a8f1a9a`](https://github.com/Gharib89/crm/commit/a8f1a9afb4ac02215b84e66f4e6a28b513da185b))

### Documentation

- Note durable on-demand workflow seed unblocking activate/clone e2e
  ([`d25dc4c`](https://github.com/Gharib89/crm/commit/d25dc4c3a0ddb20a72948c25a6bddb989d39b63e))


## v1.51.12 (2026-07-08)

### Bug Fixes

- Honor dry-run contract in workflow/plugin state changers
  ([#730](https://github.com/Gharib89/crm/pull/730),
  [`439daec`](https://github.com/Gharib89/crm/commit/439daecef42f8e7f06a059a99113b8336bcad24a))

### Documentation

- Document dry-run preview shapes for workflow/plugin state changers
  ([#730](https://github.com/Gharib89/crm/pull/730),
  [`439daec`](https://github.com/Gharib89/crm/commit/439daecef42f8e7f06a059a99113b8336bcad24a))


## v1.51.11 (2026-07-08)

### Bug Fixes

- Require confirmation for unguarded destructive commands
  ([#728](https://github.com/Gharib89/crm/pull/728),
  [`996be24`](https://github.com/Gharib89/crm/commit/996be24b630037bdd99f7db6d6ea08c50093948f))

### Chores

- **agents**: Add blindspot + quiz-before-merge skills, .agent symlink tree
  ([#729](https://github.com/Gharib89/crm/pull/729),
  [`df85958`](https://github.com/Gharib89/crm/commit/df85958850dbf2db2434f3cd977ba3e1c9554248))

- **agents**: Restructure CLAUDE.md, add blindspot + quiz-before-merge skills, .agent symlinks
  ([#729](https://github.com/Gharib89/crm/pull/729),
  [`df85958`](https://github.com/Gharib89/crm/commit/df85958850dbf2db2434f3cd977ba3e1c9554248))

### Documentation

- Add assert-under-optimize house rule to copilot instructions
  ([#729](https://github.com/Gharib89/crm/pull/729),
  [`df85958`](https://github.com/Gharib89/crm/commit/df85958850dbf2db2434f3cd977ba3e1c9554248))

- Add assert-under-optimize house rule to copilot instructions
  ([`d678151`](https://github.com/Gharib89/crm/commit/d678151d914c04b92a9e580df5f895352090659d))

- Restructure CLAUDE.md walls into scannable lists
  ([#729](https://github.com/Gharib89/crm/pull/729),
  [`df85958`](https://github.com/Gharib89/crm/commit/df85958850dbf2db2434f3cd977ba3e1c9554248))


## v1.51.10 (2026-07-08)

### Bug Fixes

- Keep read commands successful when session state can't be persisted
  ([#719](https://github.com/Gharib89/crm/pull/719),
  [`7c2ba3f`](https://github.com/Gharib89/crm/commit/7c2ba3f541fc0543df2e30076abb993e11315a94))


## v1.51.9 (2026-07-08)

### Bug Fixes

- Follow @odata.nextLink in workflow/solution list paths
  ([#727](https://github.com/Gharib89/crm/pull/727),
  [`71e2f44`](https://github.com/Gharib89/crm/commit/71e2f448cdc6db82bfa2eff95a0657602b9130a3))


## v1.51.8 (2026-07-08)

### Bug Fixes

- Prevent repl completion backend construction
  ([`4480495`](https://github.com/Gharib89/crm/commit/4480495a42517b5643e51f736e9fcc4157d31384))

### Documentation

- Restructure CLAUDE.md walls into scannable lists
  ([`dd8e19b`](https://github.com/Gharib89/crm/commit/dd8e19b08da65739d0555ae185a49c771ada4c92))


## v1.51.7 (2026-07-08)

### Bug Fixes

- Guard solution publish --xml-file read; parametrize the IO sweep
  ([#722](https://github.com/Gharib89/crm/pull/722),
  [`5d5d7a9`](https://github.com/Gharib89/crm/commit/5d5d7a9740d9437269630b9ea79e6eb118bf0914))

- Wrap unguarded file IO in the OSError→domain-error idiom
  ([#722](https://github.com/Gharib89/crm/pull/722),
  [`5d5d7a9`](https://github.com/Gharib89/crm/commit/5d5d7a9740d9437269630b9ea79e6eb118bf0914))

- Wrap unguarded file IO in the OSError→domain-error idiom (#699)
  ([#722](https://github.com/Gharib89/crm/pull/722),
  [`5d5d7a9`](https://github.com/Gharib89/crm/commit/5d5d7a9740d9437269630b9ea79e6eb118bf0914))

### Chores

- **agents**: Add merge-gate skill; ship deviation log; brief known-unknowns
  ([#724](https://github.com/Gharib89/crm/pull/724),
  [`9706f77`](https://github.com/Gharib89/crm/commit/9706f7785ad6fdf3e285740721d8afc42c0604f4))

### Testing

- Assert the operation (read/write), not just the path, in the IO sweep
  ([#722](https://github.com/Gharib89/crm/pull/722),
  [`5d5d7a9`](https://github.com/Gharib89/crm/commit/5d5d7a9740d9437269630b9ea79e6eb118bf0914))

- Isolate CRM_HOME in the file-IO sweep so CLI runs stay hermetic
  ([#722](https://github.com/Gharib89/crm/pull/722),
  [`5d5d7a9`](https://github.com/Gharib89/crm/commit/5d5d7a9740d9437269630b9ea79e6eb118bf0914))


## v1.51.6 (2026-07-08)

### Bug Fixes

- Render click exceptions as json envelopes ([#721](https://github.com/Gharib89/crm/pull/721),
  [`e4e54cc`](https://github.com/Gharib89/crm/commit/e4e54cc684baa3b1230bfbe2a4ec07d70f4a62bd))

### Chores

- **agents**: Align workflow skills, complete cloud-env skill closure
  ([`5e29c43`](https://github.com/Gharib89/crm/commit/5e29c43482e22c2c79e8bbc59db264240d0ecf44))


## v1.51.5 (2026-07-07)

### Bug Fixes

- Harden destructive confirmation helper ([#717](https://github.com/Gharib89/crm/pull/717),
  [`d0f1a1d`](https://github.com/Gharib89/crm/commit/d0f1a1d74dd34a62cc2d3afef1b6670804445228))


## v1.51.4 (2026-07-07)

### Bug Fixes

- Recognise entity FormXml system forms in reverse root-parity check
  ([#716](https://github.com/Gharib89/crm/pull/716),
  [`5bf86e9`](https://github.com/Gharib89/crm/commit/5bf86e96bb09e2164bcb1337ca74128d04edd75a))


## v1.51.3 (2026-07-07)

### Bug Fixes

- Guard backend construction against bad-profile tracebacks
  ([#698](https://github.com/Gharib89/crm/pull/698),
  [`9468bb5`](https://github.com/Gharib89/crm/commit/9468bb5c296eaec361938c62c8537f3b9e50e583))

### Chores

- Inject crm memory index into codex sessions
  ([`eedd279`](https://github.com/Gharib89/crm/commit/eedd2791dfd8a739dd295c6b169c35656c037982))


## v1.51.2 (2026-07-06)

### Bug Fixes

- Normalize update write payloads
  ([`12f4793`](https://github.com/Gharib89/crm/commit/12f47930276c0654f7679158ac2bcf476d0e762d))

### Documentation

- Clarify integer bounds helper contract
  ([`12f4793`](https://github.com/Gharib89/crm/commit/12f47930276c0654f7679158ac2bcf476d0e762d))

- Clarify read-shape update round trips
  ([`12f4793`](https://github.com/Gharib89/crm/commit/12f47930276c0654f7679158ac2bcf476d0e762d))


## v1.51.1 (2026-07-05)

### Bug Fixes

- Strip whitespace from profile URLs and test add before saving
  ([#677](https://github.com/Gharib89/crm/pull/677),
  [`d86cdd5`](https://github.com/Gharib89/crm/commit/d86cdd525d5d031ad952709304bd6526ed96fc96))

### Chores

- Add codex migration adapters
  ([`5a021ed`](https://github.com/Gharib89/crm/commit/5a021edeb7753d47a44596bfa9645e4fe61e04a1))

- **agents**: Extract live-e2e skill; gate commits for secrets + git discipline
  ([#674](https://github.com/Gharib89/crm/pull/674),
  [`8751873`](https://github.com/Gharib89/crm/commit/875187313a5e662bb3fbbcb46015f8717722a960))

### Refactoring

- **apply**: Migrate plugin assembly + step onto the component-kind adapter
  ([#673](https://github.com/Gharib89/crm/pull/673),
  [`cd16bf4`](https://github.com/Gharib89/crm/commit/cd16bf40f4c6a370da2ae6d3f33a6f10a92fe74b))


## v1.51.0 (2026-07-03)

### Bug Fixes

- **profile**: Address Copilot review — report enforced flag, clearer clear-refusal
  ([#672](https://github.com/Gharib89/crm/pull/672),
  [`2f6b43f`](https://github.com/Gharib89/crm/commit/2f6b43fa2a343e1bdafdb7e1c2a6be1ad13f9872))

- **profile**: Scope read-safe exemption to POST (Copilot round 2)
  ([#672](https://github.com/Gharib89/crm/pull/672),
  [`2f6b43f`](https://github.com/Gharib89/crm/commit/2f6b43fa2a343e1bdafdb7e1c2a6be1ad13f9872))

### Documentation

- Add crm prefix to read-only example comment (Copilot round 3)
  ([#672](https://github.com/Gharib89/crm/pull/672),
  [`2f6b43f`](https://github.com/Gharib89/crm/commit/2f6b43fa2a343e1bdafdb7e1c2a6be1ad13f9872))

### Features

- **profile**: Add read-only guardrail flag blocking org mutations
  ([#672](https://github.com/Gharib89/crm/pull/672),
  [`2f6b43f`](https://github.com/Gharib89/crm/commit/2f6b43fa2a343e1bdafdb7e1c2a6be1ad13f9872))

### Testing

- **profile**: Fix pyright types in read-only seam tests
  ([#672](https://github.com/Gharib89/crm/pull/672),
  [`2f6b43f`](https://github.com/Gharib89/crm/commit/2f6b43fa2a343e1bdafdb7e1c2a6be1ad13f9872))


## v1.50.2 (2026-07-03)

### Bug Fixes

- **examples**: Metadata write examples need --solution + colon option syntax
  ([#671](https://github.com/Gharib89/crm/pull/671),
  [`fd58531`](https://github.com/Gharib89/crm/commit/fd585316dea3c75ec781d47c9fb5a1c04dd32690))

### Testing

- **examples**: Guards accept Click's --flag=value form too
  ([#671](https://github.com/Gharib89/crm/pull/671),
  [`fd58531`](https://github.com/Gharib89/crm/commit/fd585316dea3c75ec781d47c9fb5a1c04dd32690))

- **examples**: Robust metadata-write guard + accurate failure-mode comment
  ([#671](https://github.com/Gharib89/crm/pull/671),
  [`fd58531`](https://github.com/Gharib89/crm/commit/fd585316dea3c75ec781d47c9fb5a1c04dd32690))


## v1.50.1 (2026-07-03)

### Bug Fixes

- **completion**: Also complete target_set/related_set positionals
  ([#670](https://github.com/Gharib89/crm/pull/670),
  [`87bc38e`](https://github.com/Gharib89/crm/commit/87bc38e955ff611310c29bdade58799580b0e225))

- **completion**: Honor --session in shell entity-set profile resolution
  ([#670](https://github.com/Gharib89/crm/pull/670),
  [`87bc38e`](https://github.com/Gharib89/crm/commit/87bc38e955ff611310c29bdade58799580b0e225))

- **completion**: REPL attribute-name + OS-shell entity-set completion
  ([#670](https://github.com/Gharib89/crm/pull/670),
  [`87bc38e`](https://github.com/Gharib89/crm/commit/87bc38e955ff611310c29bdade58799580b0e225))

### Documentation

- **completion**: Use entity-set name in REPL --select example
  ([#670](https://github.com/Gharib89/crm/pull/670),
  [`87bc38e`](https://github.com/Gharib89/crm/commit/87bc38e955ff611310c29bdade58799580b0e225))


## v1.50.0 (2026-07-03)

### Bug Fixes

- Gate examples picker on stdout TTY and relax gallery floor
  ([#669](https://github.com/Gharib89/crm/pull/669),
  [`d8b180b`](https://github.com/Gharib89/crm/commit/d8b180be6ed0c209b68d6dbabbd0cc0ab3f2627b))

- Generic placeholders in examples + resolver handles leading globals
  ([#669](https://github.com/Gharib89/crm/pull/669),
  [`d8b180b`](https://github.com/Gharib89/crm/commit/d8b180be6ed0c209b68d6dbabbd0cc0ab3f2627b))

### Features

- Add crm examples curated gallery with anti-drift parse gate
  ([#669](https://github.com/Gharib89/crm/pull/669),
  [`d8b180b`](https://github.com/Gharib89/crm/commit/d8b180be6ed0c209b68d6dbabbd0cc0ab3f2627b))


## v1.49.5 (2026-07-03)

### Bug Fixes

- Harden next-step hints per review — presence-based CRM_NO_HINTS, non-fatal store write
  ([#668](https://github.com/Gharib89/crm/pull/668),
  [`4d46e97`](https://github.com/Gharib89/crm/commit/4d46e97c78253459af4f6203f3cfdc75625dd114))

- Show-once next-step hints for new human users ([#668](https://github.com/Gharib89/crm/pull/668),
  [`4d46e97`](https://github.com/Gharib89/crm/commit/4d46e97c78253459af4f6203f3cfdc75625dd114))

### Documentation

- Use full crm-prefixed command names in next-step-hints section
  ([#668](https://github.com/Gharib89/crm/pull/668),
  [`4d46e97`](https://github.com/Gharib89/crm/commit/4d46e97c78253459af4f6203f3cfdc75625dd114))


## v1.49.4 (2026-07-03)

### Bug Fixes

- Address Copilot review — clearer picker-disabled message, test cleanups
  ([#667](https://github.com/Gharib89/crm/pull/667),
  [`0bc09a6`](https://github.com/Gharib89/crm/commit/0bc09a6307779abb4552834bf01579fa909b0450))

- Interactive solution picker for no-arg solution export
  ([#667](https://github.com/Gharib89/crm/pull/667),
  [`0bc09a6`](https://github.com/Gharib89/crm/commit/0bc09a6307779abb4552834bf01579fa909b0450))

### Refactoring

- **apply**: Migrate optionset, web resource, security role onto the component-kind adapter
  ([#666](https://github.com/Gharib89/crm/pull/666),
  [`6fb59cc`](https://github.com/Gharib89/crm/commit/6fb59ccd69cea18bff9e6e36170d7abfa03e17e7))

- **apply**: Reconcile on a security-role create race instead of replacing
  ([#666](https://github.com/Gharib89/crm/pull/666),
  [`6fb59cc`](https://github.com/Gharib89/crm/commit/6fb59ccd69cea18bff9e6e36170d7abfa03e17e7))


## v1.49.3 (2026-07-02)

### Bug Fixes

- Mask secret prompts with asterisks and add no-arg profile pickers
  ([`cd5a717`](https://github.com/Gharib89/crm/commit/cd5a7176bfe337ff5af075001de7617e60d0f1e7))

### Documentation

- **apply**: Correct extra_validate ordering comment
  ([#664](https://github.com/Gharib89/crm/pull/664),
  [`1d62c51`](https://github.com/Gharib89/crm/commit/1d62c513610923a34a7cf60e5682eed1a95f1605))

### Refactoring

- **apply**: Component-kind adapter interface + entity subtree migration
  ([#664](https://github.com/Gharib89/crm/pull/664),
  [`1d62c51`](https://github.com/Gharib89/crm/commit/1d62c513610923a34a7cf60e5682eed1a95f1605))


## v1.49.2 (2026-07-02)

### Bug Fixes

- **ribbon**: Route core ribbon errors through the D365Error contract
  ([#662](https://github.com/Gharib89/crm/pull/662),
  [`b1fedb3`](https://github.com/Gharib89/crm/commit/b1fedb3a2722dc0837cb14d47a3b49fcdc021b7e))

- **ribbon**: Translate malformed-response errors in the two core helpers
  ([#662](https://github.com/Gharib89/crm/pull/662),
  [`b1fedb3`](https://github.com/Gharib89/crm/commit/b1fedb3a2722dc0837cb14d47a3b49fcdc021b7e))


## v1.49.1 (2026-07-02)

### Bug Fixes

- **repl**: Reset entity-name completion cache on profile switch
  ([#661](https://github.com/Gharib89/crm/pull/661),
  [`a696f57`](https://github.com/Gharib89/crm/commit/a696f57644aa48c7c959fe27ba744677e3195486))


## v1.49.0 (2026-07-02)

### Bug Fixes

- **repl**: Extend tab-completion to commands, flags, choices, profiles
  ([`e7a85e3`](https://github.com/Gharib89/crm/commit/e7a85e34610eda2a51cdc7dca4b9f34980b35984))

- **repl**: Harden completion against internal errors, tighten docs
  ([`e7a85e3`](https://github.com/Gharib89/crm/commit/e7a85e34610eda2a51cdc7dca4b9f34980b35984))

- **session**: Make list_profiles() read-only, no mkdir side effect
  ([`e7a85e3`](https://github.com/Gharib89/crm/commit/e7a85e34610eda2a51cdc7dca4b9f34980b35984))

### Chores

- **cloud-ship**: Fix invalid --publisher-prefix in bootstrap script
  ([#653](https://github.com/Gharib89/crm/pull/653),
  [`906a924`](https://github.com/Gharib89/crm/commit/906a924bb913112e3947fa4de63291cdd527a9e0))

### Documentation

- Address Copilot round-1 nits (link style, key-1 grammar)
  ([#648](https://github.com/Gharib89/crm/pull/648),
  [`5173bbe`](https://github.com/Gharib89/crm/commit/5173bbea1392772a7ff0adf6a8191d6b35d4515f))

- Align frontmatter with step 2 (oldest open issue)
  ([#649](https://github.com/Gharib89/crm/pull/649),
  [`632c2c5`](https://github.com/Gharib89/crm/commit/632c2c51065a0aeb2fe638a51429dae45d278e01))

- Dedup crm skill invariants, split customizations ref, docs-sync anti-drift gates
  ([#650](https://github.com/Gharib89/crm/pull/650),
  [`2d7877c`](https://github.com/Gharib89/crm/commit/2d7877cd7d09f9f15ade9b5b5b4bb49d424c6dd3))

- Tighten cloud-ship skill; document sandbox subagent absence
  ([#649](https://github.com/Gharib89/crm/pull/649),
  [`632c2c5`](https://github.com/Gharib89/crm/commit/632c2c51065a0aeb2fe638a51429dae45d278e01))

- Tighten ship skill lanes + delegation rule ([#648](https://github.com/Gharib89/crm/pull/648),
  [`5173bbe`](https://github.com/Gharib89/crm/commit/5173bbea1392772a7ff0adf6a8191d6b35d4515f))

- **completion**: Document REPL's built-in tab-completion
  ([`e7a85e3`](https://github.com/Gharib89/crm/commit/e7a85e34610eda2a51cdc7dca4b9f34980b35984))

- **completion**: Mention OS-shell --profile dynamic completion
  ([`e7a85e3`](https://github.com/Gharib89/crm/commit/e7a85e34610eda2a51cdc7dca4b9f34980b35984))

- **skill**: Split metadata reference into read + write-gotchas files
  ([#651](https://github.com/Gharib89/crm/pull/651),
  [`5b93abb`](https://github.com/Gharib89/crm/commit/5b93abbda941f1cce36016bbbb9d1dd554f8c817))

### Features

- **repl**: Extend tab-completion to commands, flags, choices, profiles
  ([`e7a85e3`](https://github.com/Gharib89/crm/commit/e7a85e34610eda2a51cdc7dca4b9f34980b35984))


## v1.48.2 (2026-07-02)

### Bug Fixes

- Retry PublishAllXml on org-wide publish lock (0x80071151)
  ([#642](https://github.com/Gharib89/crm/pull/642),
  [`e2431ef`](https://github.com/Gharib89/crm/commit/e2431efb2b6e4a5d1645385fbef83d02f7c8c71c))


## v1.48.1 (2026-07-02)

### Bug Fixes

- Stage metadata writes by default; --publish becomes opt-in
  ([#641](https://github.com/Gharib89/crm/pull/641),
  [`7c7654c`](https://github.com/Gharib89/crm/commit/7c7654c4691e7fdee61b6d6b3319b03ff65eec91))

### Chores

- Drop stale --default-solution flag from cloud-ship bootstrap
  ([#640](https://github.com/Gharib89/crm/pull/640),
  [`f2f43f8`](https://github.com/Gharib89/crm/commit/f2f43f87bf04882d49d7233b8493dc9f997ac95b))

- Pin pyright to exact 1.1.411 so local lint matches CI
  ([#640](https://github.com/Gharib89/crm/pull/640),
  [`f2f43f8`](https://github.com/Gharib89/crm/commit/f2f43f87bf04882d49d7233b8493dc9f997ac95b))


## v1.48.0 (2026-07-02)

### Features

- **profile**: Add rename command; validate publisher-prefix on add/edit
  ([#639](https://github.com/Gharib89/crm/pull/639),
  [`0fd2b53`](https://github.com/Gharib89/crm/commit/0fd2b53ae337f4d94e75da16f6d4f3f206ad7a55))


## v1.47.0 (2026-07-01)

### Features

- Require explicit --solution for all customization writes
  ([#636](https://github.com/Gharib89/crm/pull/636),
  [`34967f9`](https://github.com/Gharib89/crm/commit/34967f9d7688e2c4cbe48c4e40e4b4d251ca9626))


## v1.46.1 (2026-07-01)

### Bug Fixes

- Flag clamped --count and signal more rows on a capped query page
  ([#635](https://github.com/Gharib89/crm/pull/635),
  [`06746c7`](https://github.com/Gharib89/crm/commit/06746c7d89140ac03cad0839473e39f83b033f90))


## v1.46.0 (2026-07-01)

### Features

- Identify serving profile/org/URL in JSON envelopes and whoami
  ([#630](https://github.com/Gharib89/crm/pull/630),
  [`a37bc74`](https://github.com/Gharib89/crm/commit/a37bc740381b7d37a8e3a9bbffb5800eddd5616a))


## v1.45.2 (2026-07-01)

### Bug Fixes

- Surface componenttypename in solution components JSON output
  ([#629](https://github.com/Gharib89/crm/pull/629),
  [`7de5e4d`](https://github.com/Gharib89/crm/commit/7de5e4dda20484a255f4eb4ef2918f16bd8a747d))

### Chores

- Add multi-target e2e runner (scripts/e2e_all.py)
  ([#622](https://github.com/Gharib89/crm/pull/622),
  [`4b4760d`](https://github.com/Gharib89/crm/commit/4b4760df3ed40760ab8cf5a1d3f42a549c8790a8))

- Multi-target e2e runner (scripts/e2e_all.py) ([#622](https://github.com/Gharib89/crm/pull/622),
  [`4b4760d`](https://github.com/Gharib89/crm/commit/4b4760df3ed40760ab8cf5a1d3f42a549c8790a8))

### Documentation

- Document componenttypename and component-type code list
  ([#629](https://github.com/Gharib89/crm/pull/629),
  [`7de5e4d`](https://github.com/Gharib89/crm/commit/7de5e4dda20484a255f4eb4ef2918f16bd8a747d))

### Testing

- Update solution components JSON-mode test for componenttypename
  ([#629](https://github.com/Gharib89/crm/pull/629),
  [`7de5e4d`](https://github.com/Gharib89/crm/commit/7de5e4dda20484a255f4eb4ef2918f16bd8a747d))

- **e2e**: Self-seed query saved/user skips; document workflow-activate fallback
  ([#621](https://github.com/Gharib89/crm/pull/621),
  [`767d2e5`](https://github.com/Gharib89/crm/commit/767d2e555e0a9ed59653fb4f88947bb6642a8b61))


## v1.45.1 (2026-06-28)

### Bug Fixes

- **plugin**: Create-message images key on "Id", not "Target"
  ([#620](https://github.com/Gharib89/crm/pull/620),
  [`6e0f204`](https://github.com/Gharib89/crm/commit/6e0f20447129832c5951ac4ca70586c676d5fe36))


## v1.45.0 (2026-06-28)

### Documentation

- Address self-review — README/ADR-0019 surface, BU/dispatch doc notes
  ([#614](https://github.com/Gharib89/crm/pull/614),
  [`4858f24`](https://github.com/Gharib89/crm/commit/4858f24143d792c56702cab1cdbe95710af47c86))

- Export-spec projects roles + web resources; apply accepts inline content
  ([#614](https://github.com/Gharib89/crm/pull/614),
  [`4858f24`](https://github.com/Gharib89/crm/commit/4858f24143d792c56702cab1cdbe95710af47c86))

### Features

- **solution**: Export-spec — project security roles + web resources
  ([#614](https://github.com/Gharib89/crm/pull/614),
  [`4858f24`](https://github.com/Gharib89/crm/commit/4858f24143d792c56702cab1cdbe95710af47c86))

### Testing

- Isolate CRM_HOME in scaffold tests (fixes #616)
  ([`b5a3bac`](https://github.com/Gharib89/crm/commit/b5a3bacda81450e55f9a5238a08d11449643a0d3))


## v1.44.0 (2026-06-28)

### Documentation

- **skill**: On-prem CI deploy spine recipe
  ([`c58f251`](https://github.com/Gharib89/crm/commit/c58f2515985f293b7df937340f1dc358bdd22faa))

### Features

- **solution**: Export-spec — project a solution into a merged apply-spec
  ([#615](https://github.com/Gharib89/crm/pull/615),
  [`95f0633`](https://github.com/Gharib89/crm/commit/95f06336797916f18c44c9b8e1ea0e9bd0697fe6))

### Refactoring

- **backend**: Thread solution= through write verbs; delete solution_headers()
  ([#609](https://github.com/Gharib89/crm/pull/609),
  [`f50507e`](https://github.com/Gharib89/crm/commit/f50507e7c4f092d744507141c74559dca4985060))


## v1.43.0 (2026-06-28)

### Features

- **apply**: Entity enable-only/identity + view record-PATCH reconcile
  ([#608](https://github.com/Gharib89/crm/pull/608),
  [`beb48fb`](https://github.com/Gharib89/crm/commit/beb48fb0ef8c92d2794b73087bbc29faae567195))


## v1.42.0 (2026-06-28)

### Documentation

- **adr**: Classify the wider apply-reconcile spec surface
  ([#598](https://github.com/Gharib89/crm/pull/598),
  [`044dd3e`](https://github.com/Gharib89/crm/commit/044dd3e2f7c9806baf9834bbeef08379cd231411))

### Features

- **apply**: Reconcile existing 1:N relationships + lookup attribute
  ([#607](https://github.com/Gharib89/crm/pull/607),
  [`67f40c2`](https://github.com/Gharib89/crm/commit/67f40c2c0167546392ff6f1eeb94befb37cb8406))


## v1.41.0 (2026-06-28)

### Bug Fixes

- **apply**: Export-spec emits relationship lookup_description too
  ([#604](https://github.com/Gharib89/crm/pull/604),
  [`7d22dd0`](https://github.com/Gharib89/crm/commit/7d22dd042087f0e49db38d7be7598482c21f86d5))

- **apply**: Keep export-spec menu output apply-valid; correct datetime caveat
  ([#604](https://github.com/Gharib89/crm/pull/604),
  [`7d22dd0`](https://github.com/Gharib89/crm/commit/7d22dd042087f0e49db38d7be7598482c21f86d5))

- **apply**: Scope view fetchxml parse to the root entity; complete docs
  ([#604](https://github.com/Gharib89/crm/pull/604),
  [`7d22dd0`](https://github.com/Gharib89/crm/commit/7d22dd042087f0e49db38d7be7598482c21f86d5))

### Documentation

- **metadata**: Correct remaining stale export-spec round-trip claims
  ([#604](https://github.com/Gharib89/crm/pull/604),
  [`7d22dd0`](https://github.com/Gharib89/crm/commit/7d22dd042087f0e49db38d7be7598482c21f86d5))

- **metadata**: Document the wider export-spec round-trip surface
  ([#604](https://github.com/Gharib89/crm/pull/604),
  [`7d22dd0`](https://github.com/Gharib89/crm/commit/7d22dd042087f0e49db38d7be7598482c21f86d5))

### Features

- **apply**: Export-spec emits the wider spec surface (lossless round-trip)
  ([#604](https://github.com/Gharib89/crm/pull/604),
  [`7d22dd0`](https://github.com/Gharib89/crm/commit/7d22dd042087f0e49db38d7be7598482c21f86d5))

### Testing

- **e2e**: Cover the wider export-spec round-trip live
  ([#604](https://github.com/Gharib89/crm/pull/604),
  [`7d22dd0`](https://github.com/Gharib89/crm/commit/7d22dd042087f0e49db38d7be7598482c21f86d5))


## v1.40.0 (2026-06-28)

### Chores

- **evals**: Address Copilot round 1 — active-leg progress key + env restore
  ([#587](https://github.com/Gharib89/crm/pull/587),
  [`dcc6cc3`](https://github.com/Gharib89/crm/commit/dcc6cc3c7bb2d43981c024e2331aeec45e294cc7))

- **evals**: Address Copilot round 2 — robust host parse, graceful leg, target guard
  ([#587](https://github.com/Gharib89/crm/pull/587),
  [`dcc6cc3`](https://github.com/Gharib89/crm/commit/dcc6cc3c7bb2d43981c024e2331aeec45e294cc7))

- **evals**: Default result.json + run.log into the run dir
  ([`51289b2`](https://github.com/Gharib89/crm/commit/51289b2ae7c218188b382e2be1b6cbbf5c9288ac))

- **evals**: Live stderr progress + python -m evals.skill run front door
  ([#587](https://github.com/Gharib89/crm/pull/587),
  [`dcc6cc3`](https://github.com/Gharib89/crm/commit/dcc6cc3c7bb2d43981c024e2331aeec45e294cc7))

- **evals**: Record 2026-06-26 baseline — cloud 100%, onprem 100%
  ([`4cbf83e`](https://github.com/Gharib89/crm/commit/4cbf83e15a37f4bb5daf763172d79e64b100e8ee))

- **evals**: Reject --update-baseline for a single target; drop dead return
  ([#587](https://github.com/Gharib89/crm/pull/587),
  [`dcc6cc3`](https://github.com/Gharib89/crm/commit/dcc6cc3c7bb2d43981c024e2331aeec45e294cc7))

- **evals**: Skill-efficacy review — persist traces, judge skill help/efficiency post-hoc
  ([#589](https://github.com/Gharib89/crm/pull/589),
  [`b609486`](https://github.com/Gharib89/crm/commit/b6094861fc03f968c6567d6c0d35e74a67ac2031))

- **evals**: Use host_of() in the prod-host guard for parser consistency
  ([#587](https://github.com/Gharib89/crm/pull/587),
  [`dcc6cc3`](https://github.com/Gharib89/crm/commit/dcc6cc3c7bb2d43981c024e2331aeec45e294cc7))

### Documentation

- **context**: Sharpen usage-error term + add validation-predicate
  ([#600](https://github.com/Gharib89/crm/pull/600),
  [`5a33012`](https://github.com/Gharib89/crm/commit/5a33012494738178ccb7d030be6be0097e65e532))

### Features

- **apply**: Let specs reach the full builder surface (attribute/relationship/entity/view)
  ([#603](https://github.com/Gharib89/crm/pull/603),
  [`a023108`](https://github.com/Gharib89/crm/commit/a0231082db9f1936331bff5cc4ba3e8ba466d325))

### Refactoring

- **metadata**: Explicit quoting in reorder ParamType error (Copilot)
  ([#600](https://github.com/Gharib89/crm/pull/600),
  [`5a33012`](https://github.com/Gharib89/crm/commit/5a33012494738178ccb7d030be6be0097e65e532))

- **metadata**: Sink command-body rules to core predicates + usage_guard
  ([#600](https://github.com/Gharib89/crm/pull/600),
  [`5a33012`](https://github.com/Gharib89/crm/commit/5a33012494738178ccb7d030be6be0097e65e532))

### Testing

- Audit & prune offline suite — remove 54 low-value tests, fix 6 drifted
  ([#591](https://github.com/Gharib89/crm/pull/591),
  [`d89b10b`](https://github.com/Gharib89/crm/commit/d89b10bc401f8d738972f30956ebcfcf4766fef4))

- Backfill offline coverage for testable blind spots (#592)
  ([#594](https://github.com/Gharib89/crm/pull/594),
  [`973dbc1`](https://github.com/Gharib89/crm/commit/973dbc1c7ecf33214189a8487af740ede2e2678b))

- Cover repl_skin pure layout helpers (_strip_ansi, _visible_len, _display_home_path)
  ([`1290908`](https://github.com/Gharib89/crm/commit/12909082ac112b1f686d614729d33d60ac0f1862))

- Prune round-2 audit findings — collapse redundancy, delete low-value tests (#590)
  ([#593](https://github.com/Gharib89/crm/pull/593),
  [`4380d87`](https://github.com/Gharib89/crm/commit/4380d87355a6136cff1c0cb82e466363bf2ed5d0))

- **repl_skin**: Make outside-home path test platform-independent
  ([#600](https://github.com/Gharib89/crm/pull/600),
  [`5a33012`](https://github.com/Gharib89/crm/commit/5a33012494738178ccb7d030be6be0097e65e532))


## v1.39.2 (2026-06-26)

### Bug Fixes

- **evals**: Harden row_suffix against absent keys and non-mapping rows
  ([#586](https://github.com/Gharib89/crm/pull/586),
  [`8f5d199`](https://github.com/Gharib89/crm/commit/8f5d19984573623fac14b5f04d45f2a5f510363b))

- **evals**: Make skill-eval predicates org-agnostic to stop false on-prem fails
  ([#586](https://github.com/Gharib89/crm/pull/586),
  [`8f5d199`](https://github.com/Gharib89/crm/commit/8f5d19984573623fac14b5f04d45f2a5f510363b))

### Chores

- **evals**: Add Machine B tracer — isolated single-task skill eval harness
  ([#576](https://github.com/Gharib89/crm/pull/576),
  [`b116fde`](https://github.com/Gharib89/crm/commit/b116fde2e6329d9d4485f6e97612fe141f65a3d1))

- **evals**: Add opt-in Claude --analyze pass to Machine B harness
  ([#579](https://github.com/Gharib89/crm/pull/579),
  [`6c96209`](https://github.com/Gharib89/crm/commit/6c962095f6893351d3d1c165bc23e4c022c29d9f))

- **evals**: Add opt-in Claude --analyze pass to the Machine B eval harness
  ([#579](https://github.com/Gharib89/crm/pull/579),
  [`6c96209`](https://github.com/Gharib89/crm/commit/6c962095f6893351d3d1c165bc23e4c022c29d9f))

- **evals**: Add workflow-per-domain skill-eval task set + set runner
  ([#577](https://github.com/Gharib89/crm/pull/577),
  [`b96eb52`](https://github.com/Gharib89/crm/commit/b96eb5281c0c0b4e2c08277b1d2c29e079d33adc))

- **evals**: Address Copilot round-1 — generic prefixes, stronger predicates
  ([#577](https://github.com/Gharib89/crm/pull/577),
  [`b96eb52`](https://github.com/Gharib89/crm/commit/b96eb5281c0c0b4e2c08277b1d2c29e079d33adc))

- **evals**: Address Copilot round-2 — accurate scored-vs-demonstrated comments
  ([#577](https://github.com/Gharib89/crm/pull/577),
  [`b96eb52`](https://github.com/Gharib89/crm/commit/b96eb5281c0c0b4e2c08277b1d2c29e079d33adc))

- **evals**: Address Copilot round-3 — test name + accurate prefix note
  ([#577](https://github.com/Gharib89/crm/pull/577),
  [`b96eb52`](https://github.com/Gharib89/crm/commit/b96eb5281c0c0b4e2c08277b1d2c29e079d33adc))

- **evals**: Address review round 2 — fix probe docstring + README wording
  ([#582](https://github.com/Gharib89/crm/pull/582),
  [`a65a4ee`](https://github.com/Gharib89/crm/commit/a65a4ee21b35e40ad70fb03f54661df54aaf1bc6))

- **evals**: Address review — prod-host guard on probe, utf-8 I/O, validate repeat
  ([#582](https://github.com/Gharib89/crm/pull/582),
  [`a65a4ee`](https://github.com/Gharib89/crm/commit/a65a4ee21b35e40ad70fb03f54661df54aaf1bc6))

- **evals**: Address review — reject empty end_state.query, assert task shape
  ([#579](https://github.com/Gharib89/crm/pull/579),
  [`6c96209`](https://github.com/Gharib89/crm/commit/6c962095f6893351d3d1c165bc23e4c022c29d9f))

- **evals**: Both-targets union runner + periodic baseline trend
  ([#582](https://github.com/Gharib89/crm/pull/582),
  [`a65a4ee`](https://github.com/Gharib89/crm/commit/a65a4ee21b35e40ad70fb03f54661df54aaf1bc6))

- **evals**: Both-targets union runner + periodic baseline trend (#573)
  ([#582](https://github.com/Gharib89/crm/pull/582),
  [`a65a4ee`](https://github.com/Gharib89/crm/commit/a65a4ee21b35e40ad70fb03f54661df54aaf1bc6))

- **evals**: Document --dangerously-skip-permissions for headless agent cmd
  ([#581](https://github.com/Gharib89/crm/pull/581),
  [`c2ae98f`](https://github.com/Gharib89/crm/commit/c2ae98f606758594bde1acf1c7ecae64728f70c5))

- **evals**: Enforce task target gate, capture agent exit, review polish
  ([#576](https://github.com/Gharib89/crm/pull/576),
  [`b116fde`](https://github.com/Gharib89/crm/commit/b116fde2e6329d9d4485f6e97612fe141f65a3d1))

- **evals**: Harden isolation env, task parsing, and cleanup (review round 1)
  ([#576](https://github.com/Gharib89/crm/pull/576),
  [`b116fde`](https://github.com/Gharib89/crm/commit/b116fde2e6329d9d4485f6e97612fe141f65a3d1))

- **evals**: Pass Claude subscription auth into skill-eval sandbox
  ([#580](https://github.com/Gharib89/crm/pull/580),
  [`0e3762d`](https://github.com/Gharib89/crm/commit/0e3762d05c87bf9809f646dfb624e1b49329e97f))

- **evals**: Record 2026-06-26 baseline — cloud 100%, onprem 67% (2 harness fails, #584)
  ([`50a9a2a`](https://github.com/Gharib89/crm/commit/50a9a2a789efaccc3c854b77c745324e6a72326b))

- **evals**: Run subprocesses from sandbox, validate expect shape (review round 2)
  ([#576](https://github.com/Gharib89/crm/pull/576),
  [`b116fde`](https://github.com/Gharib89/crm/commit/b116fde2e6329d9d4485f6e97612fe141f65a3d1))

- **evals**: Score diagnostic tasks from the analyzer verdict
  ([#579](https://github.com/Gharib89/crm/pull/579),
  [`6c96209`](https://github.com/Gharib89/crm/commit/6c962095f6893351d3d1c165bc23e4c022c29d9f))

- **evals**: Self-review polish — typing idiom, cleanup-limitation honesty
  ([#577](https://github.com/Gharib89/crm/pull/577),
  [`b96eb52`](https://github.com/Gharib89/crm/commit/b96eb5281c0c0b4e2c08277b1d2c29e079d33adc))

- **evals**: Skip diagnostic tasks in the set runner
  ([#579](https://github.com/Gharib89/crm/pull/579),
  [`6c96209`](https://github.com/Gharib89/crm/commit/6c962095f6893351d3d1c165bc23e4c022c29d9f))

- **evals**: Strip only delimiter newlines so prompt body stays verbatim (review round 3)
  ([#576](https://github.com/Gharib89/crm/pull/576),
  [`b116fde`](https://github.com/Gharib89/crm/commit/b116fde2e6329d9d4485f6e97612fe141f65a3d1))

### Documentation

- **evals**: Document the --analyze pass and diagnostic tasks
  ([#579](https://github.com/Gharib89/crm/pull/579),
  [`6c96209`](https://github.com/Gharib89/crm/commit/6c962095f6893351d3d1c165bc23e4c022c29d9f))

- **evals**: Note diagnostic VERDICT scoring in the analyze section
  ([#579](https://github.com/Gharib89/crm/pull/579),
  [`6c96209`](https://github.com/Gharib89/crm/commit/6c962095f6893351d3d1c165bc23e4c022c29d9f))


## v1.39.1 (2026-06-25)

### Bug Fixes

- Allowlist ADR 0015 prose shorthand in doc-example gate
  ([#575](https://github.com/Gharib89/crm/pull/575),
  [`399f914`](https://github.com/Gharib89/crm/commit/399f9145c8909185ffa459c21132811fa18c05a6))

### Documentation

- **adr**: Record skill-evaluation design (static gate + behavioral eval)
  ([`53d1484`](https://github.com/Gharib89/crm/commit/53d14840ffcf1c255598eea580156a117a4aadb2))

- **skill**: Add workflow-xaml composition reference
  ([#567](https://github.com/Gharib89/crm/pull/567),
  [`57cc4d2`](https://github.com/Gharib89/crm/commit/57cc4d2fdc0369aaf38d14814e4801c443aa48bc))

### Performance Improvements

- Cache catalogue() so the skill-coverage gate walks the CLI once
  ([#575](https://github.com/Gharib89/crm/pull/575),
  [`399f914`](https://github.com/Gharib89/crm/commit/399f9145c8909185ffa459c21132811fa18c05a6))

### Testing

- Add offline skill-coverage gate reconciling skill tree vs CLI catalogue
  ([#575](https://github.com/Gharib89/crm/pull/575),
  [`399f914`](https://github.com/Gharib89/crm/commit/399f9145c8909185ffa459c21132811fa18c05a6))

- Assert top-level names strictly superset groups in coverage gate
  ([#575](https://github.com/Gharib89/crm/pull/575),
  [`399f914`](https://github.com/Gharib89/crm/commit/399f9145c8909185ffa459c21132811fa18c05a6))


## v1.39.0 (2026-06-25)

### Features

- **webresource**: Push <dir> bulk-upserts a directory tree, publishes once
  ([#566](https://github.com/Gharib89/crm/pull/566),
  [`a7d05fb`](https://github.com/Gharib89/crm/commit/a7d05fb2203af635bd58adc1c1c4279d414e4f53))


## v1.38.0 (2026-06-25)

### Bug Fixes

- Reject --strict/--no-rollback without --xaml-file
  ([#565](https://github.com/Gharib89/crm/pull/565),
  [`ccd0406`](https://github.com/Gharib89/crm/commit/ccd04063f177ee5e1f8329aa2fe5d7ecef966a18))

- Route workflow XAML warnings via emit channel, guard file read
  ([#565](https://github.com/Gharib89/crm/pull/565),
  [`ccd0406`](https://github.com/Gharib89/crm/commit/ccd04063f177ee5e1f8329aa2fe5d7ecef966a18))

### Documentation

- Workflow update --xaml-file logic path (README, how-to, skill)
  ([#565](https://github.com/Gharib89/crm/pull/565),
  [`ccd0406`](https://github.com/Gharib89/crm/commit/ccd04063f177ee5e1f8329aa2fe5d7ecef966a18))

- **test**: Note workflow update --xaml-file target-divergent e2e pair
  ([#565](https://github.com/Gharib89/crm/pull/565),
  [`ccd0406`](https://github.com/Gharib89/crm/commit/ccd04063f177ee5e1f8329aa2fe5d7ecef966a18))

### Features

- Workflow update --xaml-file on-prem XAML step-editing
  ([#565](https://github.com/Gharib89/crm/pull/565),
  [`ccd0406`](https://github.com/Gharib89/crm/commit/ccd04063f177ee5e1f8329aa2fe5d7ecef966a18))

### Refactoring

- Tighten workflow XAML rollback + provenance tests
  ([#565](https://github.com/Gharib89/crm/pull/565),
  [`ccd0406`](https://github.com/Gharib89/crm/commit/ccd04063f177ee5e1f8329aa2fe5d7ecef966a18))

### Testing

- **e2e**: Workflow update --xaml-file onprem-accept + cloud-refuse
  ([#565](https://github.com/Gharib89/crm/pull/565),
  [`ccd0406`](https://github.com/Gharib89/crm/commit/ccd04063f177ee5e1f8329aa2fe5d7ecef966a18))


## v1.37.0 (2026-06-25)

### Bug Fixes

- **apply**: Reject null source_type and present formula on simple columns up front
  ([#564](https://github.com/Gharib89/crm/pull/564),
  [`ab1f22d`](https://github.com/Gharib89/crm/commit/ab1f22dbcecd4e1fcc7bf126498f6cfdeaab520b))

### Documentation

- **export-spec**: Document calculated/rollup source_type + formula_definition
  ([#564](https://github.com/Gharib89/crm/pull/564),
  [`ab1f22d`](https://github.com/Gharib89/crm/commit/ab1f22dbcecd4e1fcc7bf126498f6cfdeaab520b))

### Features

- **export-spec**: Capture calculated/rollup FormulaDefinition for round-trip
  ([#564](https://github.com/Gharib89/crm/pull/564),
  [`ab1f22d`](https://github.com/Gharib89/crm/commit/ab1f22dbcecd4e1fcc7bf126498f6cfdeaab520b))

### Testing

- **apply**: Reject formula on simple column + chained export→apply round-trip
  ([#564](https://github.com/Gharib89/crm/pull/564),
  [`ab1f22d`](https://github.com/Gharib89/crm/commit/ab1f22dbcecd4e1fcc7bf126498f6cfdeaab520b))


## v1.36.0 (2026-06-25)

### Bug Fixes

- Address review — NCName-safe prefix scan; drop dead mxswa URI loop
  ([#557](https://github.com/Gharib89/crm/pull/557),
  [`83a1991`](https://github.com/Gharib89/crm/commit/83a19914cd3f6e21f05da8c651629b22b66314ec))

- Address review — skip mxswa property-elements; drop dead constants; tidy prefix scan
  ([#557](https://github.com/Gharib89/crm/pull/557),
  [`83a1991`](https://github.com/Gharib89/crm/commit/83a19914cd3f6e21f05da8c651629b22b66314ec))

- Report the real undeclared XAML namespace prefix, not 'xmlns'
  ([#557](https://github.com/Gharib89/crm/pull/557),
  [`83a1991`](https://github.com/Gharib89/crm/commit/83a19914cd3f6e21f05da8c651629b22b66314ec))

### Documentation

- Cross-link CONTEXT.md terms to their ADRs and code seams
  ([#563](https://github.com/Gharib89/crm/pull/563),
  [`f709768`](https://github.com/Gharib89/crm/commit/f7097687c41098f7a8eeee3e3d8c1d8398af6d0e))

### Features

- Add validate_workflow_xaml pure reference-validator
  ([#557](https://github.com/Gharib89/crm/pull/557),
  [`83a1991`](https://github.com/Gharib89/crm/commit/83a19914cd3f6e21f05da8c651629b22b66314ec))

- Validate_workflow_xaml - pure XAML reference-validator
  ([#557](https://github.com/Gharib89/crm/pull/557),
  [`83a1991`](https://github.com/Gharib89/crm/commit/83a19914cd3f6e21f05da8c651629b22b66314ec))

### Testing

- Add validate_workflow_xaml fixtures (red) ([#557](https://github.com/Gharib89/crm/pull/557),
  [`83a1991`](https://github.com/Gharib89/crm/commit/83a19914cd3f6e21f05da8c651629b22b66314ec))


## v1.35.0 (2026-06-25)

### Features

- **apply**: Opt-in --prune to delete solution components absent from the spec
  ([#553](https://github.com/Gharib89/crm/pull/553),
  [`5c8670b`](https://github.com/Gharib89/crm/commit/5c8670bfdf397101d4f1279b1eb4178a7ad08509))


## v1.34.0 (2026-06-25)

### Documentation

- Rebrand docs site and README to the gradient CRM logo
  ([#560](https://github.com/Gharib89/crm/pull/560),
  [`cf6cb75`](https://github.com/Gharib89/crm/commit/cf6cb757c0113a5b70e2433fbfe9eb549067caf8))

### Features

- **apply**: Declare plug-ins (assembly/types/steps/images) in the spec
  ([#561](https://github.com/Gharib89/crm/pull/561),
  [`743d7de`](https://github.com/Gharib89/crm/commit/743d7de4ebd878d6b76f541f675e4ca511d2cee7))


## v1.33.0 (2026-06-25)

### Bug Fixes

- **apply**: Fail-fast spec validation + accurate publish/convergence docs (review round 2)
  ([#559](https://github.com/Gharib89/crm/pull/559),
  [`8025d9e`](https://github.com/Gharib89/crm/commit/8025d9eeaee4eefe20e67c8e82a92aeffa6dbad9))

- **apply**: Harden spec validation and dry-run contract (review round 1)
  ([#559](https://github.com/Gharib89/crm/pull/559),
  [`8025d9e`](https://github.com/Gharib89/crm/commit/8025d9eeaee4eefe20e67c8e82a92aeffa6dbad9))

### Documentation

- **apply**: Document web resource & security role kinds; review fixes
  ([#559](https://github.com/Gharib89/crm/pull/559),
  [`8025d9e`](https://github.com/Gharib89/crm/commit/8025d9eeaee4eefe20e67c8e82a92aeffa6dbad9))

### Features

- **apply**: Declare web resources and security roles in the spec
  ([#559](https://github.com/Gharib89/crm/pull/559),
  [`8025d9e`](https://github.com/Gharib89/crm/commit/8025d9eeaee4eefe20e67c8e82a92aeffa6dbad9))


## v1.32.0 (2026-06-25)

### Features

- **apply**: --dry-run emits a full drift report
  ([`b1fe805`](https://github.com/Gharib89/crm/commit/b1fe805abdcf3746b56bc8c70f86ca4f6373c5c4))


## v1.31.0 (2026-06-25)

### Chores

- Relicense under PolyForm Noncommercial 1.0.0
  ([`5963212`](https://github.com/Gharib89/crm/commit/5963212a36528ad79600eb87a72ed3bebe82ba6f))

### Documentation

- **adr**: Record 0004 reconsideration — codegen stays external
  ([`e2c17f8`](https://github.com/Gharib89/crm/commit/e2c17f8ce6862e4650f212b0adc934e25f2399f2))

### Features

- **apply**: Convergent desired-state reconciliation for entity/attribute/optionset
  ([#556](https://github.com/Gharib89/crm/pull/556),
  [`0f74931`](https://github.com/Gharib89/crm/commit/0f749319b2118da845a08079beb84d99fb60ec7c))


## v1.30.1 (2026-06-24)

### Bug Fixes

- Note .NET SDK prereq in pac install hint
  ([`1de97dd`](https://github.com/Gharib89/crm/commit/1de97dd91be498054112417b3276e620af272486))

### Refactoring

- De-duplicate four byte-identical helpers (#543) ([#546](https://github.com/Gharib89/crm/pull/546),
  [`4f1a1a3`](https://github.com/Gharib89/crm/commit/4f1a1a34cc089eb637cbdb1dcd5042cf043d55c8))

- Remove dead TypedDicts, REPL skin cruft, metadata leftovers
  ([#545](https://github.com/Gharib89/crm/pull/545),
  [`f88f0be`](https://github.com/Gharib89/crm/commit/f88f0be2b1179c2941ccc1c69a75f0997fd8167f))


## v1.30.0 (2026-06-24)

### Documentation

- Add ADR 0013 + Provenance wall term for on-prem workflow xaml editing
  ([`73189b5`](https://github.com/Gharib89/crm/commit/73189b58ce944a16d876dba827fafda0efd4dc41))

- Add workflow create/update feasibility spec
  ([`bb63a73`](https://github.com/Gharib89/crm/commit/bb63a7351c66b6663d2997acba4ea5cee1352e9c))

- Enrich workflow feasibility spec with deep-research findings
  ([`0153878`](https://github.com/Gharib89/crm/commit/01538781f0c631963c33cb648185c7aa55598398))

- **context**: Add Failure enrichment term to the CLI contract
  ([`218a5fd`](https://github.com/Gharib89/crm/commit/218a5fd21c09b524c96604e1f86096f1a988a798))

### Features

- Add `workflow update` for editing workflow metadata on both targets
  ([#542](https://github.com/Gharib89/crm/pull/542),
  [`ca9f371`](https://github.com/Gharib89/crm/commit/ca9f37146613bea9dc3f92976575689d035abd48))

### Refactoring

- Deepen d365_errors with an additive enrich(exc) callback
  ([#533](https://github.com/Gharib89/crm/pull/533),
  [`6d575b3`](https://github.com/Gharib89/crm/commit/6d575b35d1f137628490d82457e83c36d9d6414e))

### Testing

- Add live e2e coverage for workflow clone/import/delete
  ([#534](https://github.com/Gharib89/crm/pull/534),
  [`39c16e9`](https://github.com/Gharib89/crm/commit/39c16e960682311a1e78fb7a70088ddfba7c6bf7))

- Add offline gate validating doc CLI examples against describe
  ([#532](https://github.com/Gharib89/crm/pull/532),
  [`b87f2d7`](https://github.com/Gharib89/crm/commit/b87f2d7d981335843c848abf1c5122cf96eb7dfd))


## v1.29.0 (2026-06-23)

### Documentation

- Fix e2e worktree-CLI note — cwd beats PYTHONPATH, not the editable finder
  ([`329ae1e`](https://github.com/Gharib89/crm/commit/329ae1ec9f11e021392944e39e4d2e38838ccaad))

### Features

- **plugin**: Add register-type verb; correct auto-created-plugintype docstrings
  ([`e94956e`](https://github.com/Gharib89/crm/commit/e94956e9bba089bcc5eca69d60e6bf514b740679))

### Testing

- **e2e**: Provision pac in CI + live offline solution pack/extract roundtrip
  ([#530](https://github.com/Gharib89/crm/pull/530),
  [`2867320`](https://github.com/Gharib89/crm/commit/28673201d90d9555330c6590ba8a30e2e15347e0))


## v1.28.0 (2026-06-23)

### Documentation

- Fix non-working CLI examples in quickstart/index/agent
  ([`41ba0ba`](https://github.com/Gharib89/crm/commit/41ba0ba2087645ea6be33ccbef6439e248e26941))

### Features

- **solution**: Migrate extract/pack to cross-platform `pac solution`
  ([#527](https://github.com/Gharib89/crm/pull/527),
  [`1c6c508`](https://github.com/Gharib89/crm/commit/1c6c508ceb133b004f7775e0f123035e0dba546f))


## v1.27.6 (2026-06-23)

### Bug Fixes

- Bump-guard messages reflect title-or-body breaking change
  ([#526](https://github.com/Gharib89/crm/pull/526),
  [`fc3ec66`](https://github.com/Gharib89/crm/commit/fc3ec66b444647eda9baf0ff0604bcb41389737c))

- Stop bump-guard stalling agent feat PRs; only major is label-gated
  ([#526](https://github.com/Gharib89/crm/pull/526),
  [`fc3ec66`](https://github.com/Gharib89/crm/commit/fc3ec66b444647eda9baf0ff0604bcb41389737c))

### Testing

- **e2e**: Cover solution stage-and-upgrade + apply-upgrade (single-org managed recipe)
  ([#525](https://github.com/Gharib89/crm/pull/525),
  [`8cc88db`](https://github.com/Gharib89/crm/commit/8cc88dbaf588f541534bb898d5d2caabf7f07b02))


## v1.27.5 (2026-06-22)

### Bug Fixes

- Sla create writes numeric ObjectTypeCode to objecttypecode
  ([#524](https://github.com/Gharib89/crm/pull/524),
  [`0605420`](https://github.com/Gharib89/crm/commit/06054207f9eeee9f6c3c44662a31bafd802ada9e))

### Testing

- **e2e**: Assert persisted cancreate is not allowed
  ([#522](https://github.com/Gharib89/crm/pull/522),
  [`bb6a42f`](https://github.com/Gharib89/crm/commit/bb6a42f0a5d973ad6f1c096f995cb65204770e34))

- **e2e**: Cover fieldsec add-permission on a secured custom column
  ([#522](https://github.com/Gharib89/crm/pull/522),
  [`bb6a42f`](https://github.com/Gharib89/crm/commit/bb6a42f0a5d973ad6f1c096f995cb65204770e34))

- **e2e**: Cover workflow run dispatch-only vs seeded on-demand workflow
  ([`1cde24b`](https://github.com/Gharib89/crm/commit/1cde24b6a8406c965a86727681f8cf0a6450cf0b))


## v1.27.4 (2026-06-22)

### Bug Fixes

- Workflow run surfaces async_operation_id from asyncoperation entity
  ([#521](https://github.com/Gharib89/crm/pull/521),
  [`2383f1c`](https://github.com/Gharib89/crm/commit/2383f1c0fb1272c1090511c0dd887f8f54b30315))

### Continuous Integration

- **e2e**: Add .NET SDK step + document dedicated CS trial as cloud e2e target (ADR 0012)
  ([#515](https://github.com/Gharib89/crm/pull/515),
  [`26e4505`](https://github.com/Gharib89/crm/commit/26e4505c1b065e314952d08fbec9e81a56363abb))

### Documentation

- Clarify CS-trial profile wording + workflow provisioning step
  ([#515](https://github.com/Gharib89/crm/pull/515),
  [`26e4505`](https://github.com/Gharib89/crm/commit/26e4505c1b065e314952d08fbec9e81a56363abb))

- Record 2026-06-22 e2e live run (on-prem + cloud) in TEST.md
  ([`d08407f`](https://github.com/Gharib89/crm/commit/d08407ffbbfaa336e54703ee23f4cfa356be3039))

- **adr**: Dedicated CS Dataverse sandbox as the cloud e2e target
  ([`4b42fae`](https://github.com/Gharib89/crm/commit/4b42faecba5b9c9a445f05dcca84e12e9dd746ab))

### Testing

- **e2e**: Address review on theme publish test ([#520](https://github.com/Gharib89/crm/pull/520),
  [`6433923`](https://github.com/Gharib89/crm/commit/6433923a32c8b755beb127cbc1241df3f228889e))

- **e2e**: Assert seed filter matches zero rows before submit
  ([#513](https://github.com/Gharib89/crm/pull/513),
  [`791f30e`](https://github.com/Gharib89/crm/commit/791f30eb6c86902882a662cb62fab82bf94c3fb3))

- **e2e**: Correct the 5 keep-skipped E2E_SKIP reasons + refresh TEST.md
  ([#516](https://github.com/Gharib89/crm/pull/516),
  [`e58728f`](https://github.com/Gharib89/crm/commit/e58728f842af655d9997704021152bbe5f9ee963))

- **e2e**: Cover async cancel + solution job-cancel via future-dated BulkDelete
  ([#513](https://github.com/Gharib89/crm/pull/513),
  [`791f30e`](https://github.com/Gharib89/crm/commit/791f30eb6c86902882a662cb62fab82bf94c3fb3))

- **e2e**: Cover audit detail by generating an audit row inline
  ([#519](https://github.com/Gharib89/crm/pull/519),
  [`e99ed3a`](https://github.com/Gharib89/crm/commit/e99ed3a034787fefaac76a217bbc1195eaa2d846))

- **e2e**: Cover plugin assembly register/unregister lifecycle (build signed .dll from C# source)
  ([`41b4349`](https://github.com/Gharib89/crm/commit/41b434958af7e4a0f2d4fe6ba0f8cbe8b4e4bb8b))

- **e2e**: Cover theme publish (capture -> publish throwaway -> restore)
  ([#520](https://github.com/Gharib89/crm/pull/520),
  [`6433923`](https://github.com/Gharib89/crm/commit/6433923a32c8b755beb127cbc1241df3f228889e))

- **e2e**: Poll audits table before skipping audit-detail test
  ([#519](https://github.com/Gharib89/crm/pull/519),
  [`e99ed3a`](https://github.com/Gharib89/crm/commit/e99ed3a034787fefaac76a217bbc1195eaa2d846))


## v1.27.3 (2026-06-22)

### Bug Fixes

- Skip uncreatable lookup companion columns in clone-entity spec
  ([#501](https://github.com/Gharib89/crm/pull/501),
  [`c4fa0c2`](https://github.com/Gharib89/crm/commit/c4fa0c2a2d5b9108635a58f03c59ff78dd0ca968))


## v1.27.2 (2026-06-22)

### Bug Fixes

- App create --if-exists skip swallows on-prem duplicate fault (0x80040216/500)
  ([#499](https://github.com/Gharib89/crm/pull/499),
  [`50b9b3a`](https://github.com/Gharib89/crm/commit/50b9b3a10dfa36d1ebbaaa191eb25e41653eb21f))


## v1.27.1 (2026-06-22)

### Bug Fixes

- Sitemap add-subarea --pass-params + validate --dashboard exists
  ([`a38f1c0`](https://github.com/Gharib89/crm/commit/a38f1c01312255bc09011f772432cf006d2a82b5))


## v1.27.0 (2026-06-22)

### Features

- Sitemap set-title / set-description (localized titles/descriptions)
  ([#492](https://github.com/Gharib89/crm/pull/492),
  [`563dcce`](https://github.com/Gharib89/crm/commit/563dcce5a549f32b1eda62c9b161b097001bf476))


## v1.26.0 (2026-06-22)

### Bug Fixes

- **view**: Cascade-prune emptied parent filters on remove-filter
  ([#493](https://github.com/Gharib89/crm/pull/493),
  [`c9a1295`](https://github.com/Gharib89/crm/commit/c9a129551350b4fd27146eb1244950b101dc041d))

- **view**: Harden remove-filter multi-condition path
  ([#493](https://github.com/Gharib89/crm/pull/493),
  [`c9a1295`](https://github.com/Gharib89/crm/commit/c9a129551350b4fd27146eb1244950b101dc041d))

### Features

- **view**: Add add-filter / remove-filter for FetchXML conditions
  ([#493](https://github.com/Gharib89/crm/pull/493),
  [`c9a1295`](https://github.com/Gharib89/crm/commit/c9a129551350b4fd27146eb1244950b101dc041d))


## v1.25.0 (2026-06-21)

### Documentation

- Document sitemap move-node (reorder) ([#491](https://github.com/Gharib89/crm/pull/491),
  [`408d7ab`](https://github.com/Gharib89/crm/commit/408d7ab3ef6e5b0afb1bec18b8a8ba01455bb318))

### Features

- Add sitemap move-node to reorder a navigation node
  ([#491](https://github.com/Gharib89/crm/pull/491),
  [`408d7ab`](https://github.com/Gharib89/crm/commit/408d7ab3ef6e5b0afb1bec18b8a8ba01455bb318))

- Add sitemap move-node to reorder a navigation node (B12)
  ([#491](https://github.com/Gharib89/crm/pull/491),
  [`408d7ab`](https://github.com/Gharib89/crm/commit/408d7ab3ef6e5b0afb1bec18b8a8ba01455bb318))

### Refactoring

- Tighten move-node same-type sibling semantics and test typing
  ([#491](https://github.com/Gharib89/crm/pull/491),
  [`408d7ab`](https://github.com/Gharib89/crm/commit/408d7ab3ef6e5b0afb1bec18b8a8ba01455bb318))


## v1.24.0 (2026-06-21)

### Bug Fixes

- Harden dashboard web-resource warning and correct skill JSON contract
  ([#490](https://github.com/Gharib89/crm/pull/490),
  [`f5b6d66`](https://github.com/Gharib89/crm/commit/f5b6d664c8d5869e9de99bc134634df31a60fe8e))

- Reject blank --url / --webresource in the command layer
  ([#490](https://github.com/Gharib89/crm/pull/490),
  [`f5b6d66`](https://github.com/Gharib89/crm/commit/f5b6d664c8d5869e9de99bc134634df31a60fe8e))

- Validate remove-component selectors in the command layer
  ([#490](https://github.com/Gharib89/crm/pull/490),
  [`f5b6d66`](https://github.com/Gharib89/crm/commit/f5b6d664c8d5869e9de99bc134634df31a60fe8e))

### Documentation

- Document dashboard add-iframe / add-webresource / remove-component
  ([#490](https://github.com/Gharib89/crm/pull/490),
  [`f5b6d66`](https://github.com/Gharib89/crm/commit/f5b6d664c8d5869e9de99bc134634df31a60fe8e))

### Features

- Add dashboard add-iframe / add-webresource / remove-component
  ([#490](https://github.com/Gharib89/crm/pull/490),
  [`f5b6d66`](https://github.com/Gharib89/crm/commit/f5b6d664c8d5869e9de99bc134634df31a60fe8e))

### Testing

- Use _rowspan helper to satisfy pyright on rowspan assertion
  ([#490](https://github.com/Gharib89/crm/pull/490),
  [`f5b6d66`](https://github.com/Gharib89/crm/commit/f5b6d664c8d5869e9de99bc134634df31a60fe8e))


## v1.23.0 (2026-06-21)

### Bug Fixes

- Address Copilot review on view editors ([#489](https://github.com/Gharib89/crm/pull/489),
  [`c65e815`](https://github.com/Gharib89/crm/commit/c65e8156566d1e23826ce11524d115cbc5fa6fb6))

- Insert new view column attribute before order/filter in fetchxml
  ([#489](https://github.com/Gharib89/crm/pull/489),
  [`c65e815`](https://github.com/Gharib89/crm/commit/c65e8156566d1e23826ce11524d115cbc5fa6fb6))

### Documentation

- Document view edit-columns / set-order (B7) ([#489](https://github.com/Gharib89/crm/pull/489),
  [`c65e815`](https://github.com/Gharib89/crm/commit/c65e8156566d1e23826ce11524d115cbc5fa6fb6))

### Features

- View edit-columns / set-order editors (B7) ([#489](https://github.com/Gharib89/crm/pull/489),
  [`c65e815`](https://github.com/Gharib89/crm/commit/c65e8156566d1e23826ce11524d115cbc5fa6fb6))

### Refactoring

- Hoist attribute_info_or_raise to metadata, reuse in views
  ([#489](https://github.com/Gharib89/crm/pull/489),
  [`c65e815`](https://github.com/Gharib89/crm/commit/c65e8156566d1e23826ce11524d115cbc5fa6fb6))

### Testing

- Fix pyright return-type on e2e _cells helper ([#489](https://github.com/Gharib89/crm/pull/489),
  [`c65e815`](https://github.com/Gharib89/crm/commit/c65e8156566d1e23826ce11524d115cbc5fa6fb6))


## v1.22.0 (2026-06-21)

### Bug Fixes

- Address review — usage-error for exclusive flags, cleaner JSON keys
  ([#486](https://github.com/Gharib89/crm/pull/486),
  [`f6d6fe2`](https://github.com/Gharib89/crm/commit/f6d6fe234b97fbc917372839ad599a5102948d44))

- Uniform global node-id uniqueness + parent-aware sitemap T3
  ([#486](https://github.com/Gharib89/crm/pull/486),
  [`f6d6fe2`](https://github.com/Gharib89/crm/commit/f6d6fe234b97fbc917372839ad599a5102948d44))

- Warn against chaining --no-publish sitemap edits; strip subarea flags
  ([#486](https://github.com/Gharib89/crm/pull/486),
  [`f6d6fe2`](https://github.com/Gharib89/crm/commit/f6d6fe234b97fbc917372839ad599a5102948d44))

### Documentation

- Sync sitemap live-edit verbs (README, how-to, skill) + bundle spec
  ([#486](https://github.com/Gharib89/crm/pull/486),
  [`f6d6fe2`](https://github.com/Gharib89/crm/commit/f6d6fe234b97fbc917372839ad599a5102948d44))

### Features

- Add sitemap live-edit verbs (add-area/group/subarea, remove-node)
  ([#486](https://github.com/Gharib89/crm/pull/486),
  [`f6d6fe2`](https://github.com/Gharib89/crm/commit/f6d6fe234b97fbc917372839ad599a5102948d44))

- Sitemap live-edit verbs (add-area/group/subarea, remove-node) (B6)
  ([#486](https://github.com/Gharib89/crm/pull/486),
  [`f6d6fe2`](https://github.com/Gharib89/crm/commit/f6d6fe234b97fbc917372839ad599a5102948d44))

### Refactoring

- Unquote annotations + cover comment-out T3 in sitemap e2e
  ([#486](https://github.com/Gharib89/crm/pull/486),
  [`f6d6fe2`](https://github.com/Gharib89/crm/commit/f6d6fe234b97fbc917372839ad599a5102948d44))


## v1.21.0 (2026-06-21)

### Documentation

- Clarify set-label solution requirement; e2e selects provisioned LCID
  ([#484](https://github.com/Gharib89/crm/pull/484),
  [`267129c`](https://github.com/Gharib89/crm/commit/267129c3056e6854600e316f612a891903c11558))

- Sync set-label docs + strengthen e2e LocLabel/tooltip assertions
  ([#484](https://github.com/Gharib89/crm/pull/484),
  [`267129c`](https://github.com/Gharib89/crm/commit/267129c3056e6854600e316f612a891903c11558))

### Features

- Add `ribbon set-label` to set custom-button labels/tooltips
  ([#484](https://github.com/Gharib89/crm/pull/484),
  [`267129c`](https://github.com/Gharib89/crm/commit/267129c3056e6854600e316f612a891903c11558))

- Add `ribbon set-label` to set custom-button labels/tooltips (B11)
  ([#484](https://github.com/Gharib89/crm/pull/484),
  [`267129c`](https://github.com/Gharib89/crm/commit/267129c3056e6854600e316f612a891903c11558))

### Testing

- Tighten set-label --lcid e2e assertion to resolved label or directive
  ([#484](https://github.com/Gharib89/crm/pull/484),
  [`267129c`](https://github.com/Gharib89/crm/commit/267129c3056e6854600e316f612a891903c11558))


## v1.20.1 (2026-06-21)

### Bug Fixes

- Add --solution to security create-role ([#485](https://github.com/Gharib89/crm/pull/485),
  [`fe292b1`](https://github.com/Gharib89/crm/commit/fe292b13bf598f1ea0017eb52ab700c152e881be))

- Document if-exists-skip rationale; pyright-clean entity test
  ([#485](https://github.com/Gharib89/crm/pull/485),
  [`fe292b1`](https://github.com/Gharib89/crm/commit/fe292b13bf598f1ea0017eb52ab700c152e881be))

### Documentation

- Document create-role --solution and if-exists-skip nuance
  ([#485](https://github.com/Gharib89/crm/pull/485),
  [`fe292b1`](https://github.com/Gharib89/crm/commit/fe292b13bf598f1ea0017eb52ab700c152e881be))

### Testing

- E2e for create-role --solution membership (cloud-verified)
  ([#485](https://github.com/Gharib89/crm/pull/485),
  [`fe292b1`](https://github.com/Gharib89/crm/commit/fe292b13bf598f1ea0017eb52ab700c152e881be))


## v1.20.0 (2026-06-21)

### Features

- Author custom security roles — `security create-role` + `security set-role-privileges`
  ([`3018c65`](https://github.com/Gharib89/crm/commit/3018c65e1cc849e02b16e12b602bab283f241bf1))


## v1.19.0 (2026-06-21)

### Bug Fixes

- Harden ribbon validate_rule_ids against invalid kind; clarify docs
  ([#481](https://github.com/Gharib89/crm/pull/481),
  [`6934f34`](https://github.com/Gharib89/crm/commit/6934f343f01a998213f78637b7e00b33bcf5c196))

- Reject mis-cased Mscrm.* ribbon rule ids (case-insensitive prefix guard)
  ([#481](https://github.com/Gharib89/crm/pull/481),
  [`6934f34`](https://github.com/Gharib89/crm/commit/6934f343f01a998213f78637b7e00b33bcf5c196))

### Documentation

- Ribbon set-rules / add-custom-rule (how-to, skill, README)
  ([#481](https://github.com/Gharib89/crm/pull/481),
  [`6934f34`](https://github.com/Gharib89/crm/commit/6934f343f01a998213f78637b7e00b33bcf5c196))

### Features

- Ribbon set-rules / add-custom-rule (enable/display rules)
  ([#481](https://github.com/Gharib89/crm/pull/481),
  [`6934f34`](https://github.com/Gharib89/crm/commit/6934f343f01a998213f78637b7e00b33bcf5c196))

### Testing

- Assert ElementTree.find results non-None in ribbon rule tests (pyright)
  ([#481](https://github.com/Gharib89/crm/pull/481),
  [`6934f34`](https://github.com/Gharib89/crm/commit/6934f343f01a998213f78637b7e00b33bcf5c196))

- Assert ribbon rule set by parsed value in e2e T3 (no drop/reorder)
  ([#481](https://github.com/Gharib89/crm/pull/481),
  [`6934f34`](https://github.com/Gharib89/crm/commit/6934f343f01a998213f78637b7e00b33bcf5c196))


## v1.18.0 (2026-06-21)

### Documentation

- Clarify hide-action confirmation UX (interactive prompt, --yes skips)
  ([#479](https://github.com/Gharib89/crm/pull/479),
  [`74aab32`](https://github.com/Gharib89/crm/commit/74aab32d809b4e404bcf5c4f7f527c3d19e2809e))

### Features

- Add `ribbon hide-button` to hide OOB command-bar buttons
  ([#479](https://github.com/Gharib89/crm/pull/479),
  [`74aab32`](https://github.com/Gharib89/crm/commit/74aab32d809b4e404bcf5c4f7f527c3d19e2809e))

### Testing

- Satisfy pyright basic-mode optional/attribute checks in ribbon tests
  ([#479](https://github.com/Gharib89/crm/pull/479),
  [`74aab32`](https://github.com/Gharib89/crm/commit/74aab32d809b4e404bcf5c4f7f527c3d19e2809e))


## v1.17.0 (2026-06-21)

### Features

- Chart editors — update/set-fetch/add-series/remove-series/set-groupby (B5)
  ([#478](https://github.com/Gharib89/crm/pull/478),
  [`16739c4`](https://github.com/Gharib89/crm/commit/16739c43cb6734aa1ab65d19421cb8ec8852a00d))


## v1.16.0 (2026-06-21)

### Bug Fixes

- Harden dashboard tile add per review (guard, occupied section, input ranges)
  ([#477](https://github.com/Gharib89/crm/pull/477),
  [`ba23f43`](https://github.com/Gharib89/crm/commit/ba23f43ef0e3da820ee34d55a6077e5b51e7eb52))

- Top-align dashboard tile placement; clarify --section is empty-only
  ([#477](https://github.com/Gharib89/crm/pull/477),
  [`ba23f43`](https://github.com/Gharib89/crm/commit/ba23f43ef0e3da820ee34d55a6077e5b51e7eb52))

### Documentation

- Explain why dashboard tile commit skips the in-process T3 read-back
  ([#477](https://github.com/Gharib89/crm/pull/477),
  [`ba23f43`](https://github.com/Gharib89/crm/commit/ba23f43ef0e3da820ee34d55a6077e5b51e7eb52))

- Sync dashboard add-chart / add-view tile editors
  ([#477](https://github.com/Gharib89/crm/pull/477),
  [`ba23f43`](https://github.com/Gharib89/crm/commit/ba23f43ef0e3da820ee34d55a6077e5b51e7eb52))

### Features

- Add dashboard add-chart / add-view (ChartGrid tiles)
  ([#477](https://github.com/Gharib89/crm/pull/477),
  [`ba23f43`](https://github.com/Gharib89/crm/commit/ba23f43ef0e3da820ee34d55a6077e5b51e7eb52))

### Testing

- Satisfy pyright on dashboard tile tests (assert Element non-None)
  ([#477](https://github.com/Gharib89/crm/pull/477),
  [`ba23f43`](https://github.com/Gharib89/crm/commit/ba23f43ef0e3da820ee34d55a6077e5b51e7eb52))

- Use valid placeholder GUIDs for existing dashboard cells
  ([#477](https://github.com/Gharib89/crm/pull/477),
  [`ba23f43`](https://github.com/Gharib89/crm/commit/ba23f43ef0e3da820ee34d55a6077e5b51e7eb52))


## v1.15.0 (2026-06-21)

### Features

- Add form set-field-props editor for field presentation properties
  ([#476](https://github.com/Gharib89/crm/pull/476),
  [`30bc45f`](https://github.com/Gharib89/crm/commit/30bc45f4cd5b817afdf8469d90a6525709f81c67))


## v1.14.0 (2026-06-21)

### Documentation

- Clarify sibling-guard message (PATCH not POST) and dry-run comment
  ([#475](https://github.com/Gharib89/crm/pull/475),
  [`64a1ae4`](https://github.com/Gharib89/crm/commit/64a1ae46df9f9ccc72101b1c68dd9dcf37b46545))

### Features

- Add form tab & section structure editors (B8) ([#475](https://github.com/Gharib89/crm/pull/475),
  [`64a1ae4`](https://github.com/Gharib89/crm/commit/64a1ae46df9f9ccc72101b1c68dd9dcf37b46545))

### Testing

- Add offline command-layer + dry-run coverage for form tab/section verbs
  ([#475](https://github.com/Gharib89/crm/pull/475),
  [`64a1ae4`](https://github.com/Gharib89/crm/commit/64a1ae46df9f9ccc72101b1c68dd9dcf37b46545))


## v1.13.0 (2026-06-21)

### Documentation

- Clarify assert_external_guids_intact compares a multiset
  ([#473](https://github.com/Gharib89/crm/pull/473),
  [`6c1357e`](https://github.com/Gharib89/crm/commit/6c1357ec2d583513c6f5ae4ba176d8c957096f38))

- **research**: Safe customization-XML editors feasibility study
  ([`e46f05e`](https://github.com/Gharib89/crm/commit/e46f05ec07deae3bca9541b789b8fa1b40b3dc49))

- **triage**: Document kind label axis (refactor, chore)
  ([`f05c757`](https://github.com/Gharib89/crm/commit/f05c757fc1b0da4299b3412959f8a6957ed7cb95))

- **triage**: Record SOAP-only messages as out-of-scope
  ([#453](https://github.com/Gharib89/crm/pull/453),
  [`f5e3928`](https://github.com/Gharib89/crm/commit/f5e3928340aed732abb2db35472dbdd52e6af084))

### Features

- Add form JS event/handler & library wiring verbs
  ([#474](https://github.com/Gharib89/crm/pull/474),
  [`a3cfdef`](https://github.com/Gharib89/crm/commit/a3cfdefff16651b7f471ef5f93448123fb340a01))

### Refactoring

- Enforce publish-before-read-back in commit_xml_patch
  ([#473](https://github.com/Gharib89/crm/pull/473),
  [`6c1357e`](https://github.com/Gharib89/crm/commit/6c1357ec2d583513c6f5ae4ba176d8c957096f38))

- Extract shared xml_edit primitives + generalized direct-PATCH commit
  ([#473](https://github.com/Gharib89/crm/pull/473),
  [`6c1357e`](https://github.com/Gharib89/crm/commit/6c1357ec2d583513c6f5ae4ba176d8c957096f38))

- Extract shared xml_edit primitives and generalize the direct-PATCH commit
  ([#473](https://github.com/Gharib89/crm/pull/473),
  [`6c1357e`](https://github.com/Gharib89/crm/commit/6c1357ec2d583513c6f5ae4ba176d8c957096f38))


## v1.12.0 (2026-06-20)

### Features

- **metadata**: Hierarchical relationships, virtual entities, can-relate
  ([#454](https://github.com/Gharib89/crm/pull/454),
  [`99e2815`](https://github.com/Gharib89/crm/commit/99e28151bd654528219014cf825698b0930eab04))


## v1.11.0 (2026-06-20)

### Bug Fixes

- Use UsageError + guard file I/O in discovery read commands
  ([#456](https://github.com/Gharib89/crm/pull/456),
  [`66380fb`](https://github.com/Gharib89/crm/commit/66380fb2a28151c8dba9eb8370dc442272330365))

### Chores

- Re-trigger CI (missed synchronize dispatch) ([#456](https://github.com/Gharib89/crm/pull/456),
  [`66380fb`](https://github.com/Gharib89/crm/commit/66380fb2a28151c8dba9eb8370dc442272330365))

### Documentation

- Sync README, how-to, skill, e2e for discovery reads
  ([#456](https://github.com/Gharib89/crm/pull/456),
  [`66380fb`](https://github.com/Gharib89/crm/commit/66380fb2a28151c8dba9eb8370dc442272330365))

### Features

- Add solution/metadata/ribbon discovery reads ([#456](https://github.com/Gharib89/crm/pull/456),
  [`66380fb`](https://github.com/Gharib89/crm/commit/66380fb2a28151c8dba9eb8370dc442272330365))

### Refactoring

- Address self-review for discovery reads ([#456](https://github.com/Gharib89/crm/pull/456),
  [`66380fb`](https://github.com/Gharib89/crm/commit/66380fb2a28151c8dba9eb8370dc442272330365))


## v1.10.0 (2026-06-20)

### Features

- **metadata**: Add 'metadata changes --since' for incremental metadata sync
  ([#455](https://github.com/Gharib89/crm/pull/455),
  [`cadc910`](https://github.com/Gharib89/crm/commit/cadc910b3b26e67b65e258550e5f0a7b6bd27082))


## v1.8.1 (2026-06-20)

### Bug Fixes

- **solution**: Add help string to 'solution info' command
  ([`468de62`](https://github.com/Gharib89/crm/commit/468de627d5b7164ea7fd4f1243a3c18a1769f3fd))

### Documentation

- Audit crm skill CLI coverage + slim router; add skill-authoring tooling
  ([`b7fe5ec`](https://github.com/Gharib89/crm/commit/b7fe5ecac82a9a3d666770aaa6f01ca1a31f0168))


## v1.3.1 (2026-06-20)

### Bug Fixes

- Add --type rollup|calculated and --formula-file to metadata add-attribute
  ([#443](https://github.com/Gharib89/crm/pull/443),
  [`edcbd0d`](https://github.com/Gharib89/crm/commit/edcbd0d5ebf0d256a6b304163102f4515e7359f7))


## v1.0.0 (2026-06-18)

- Initial Release

## Pre-1.0 development history

The sections below (`v0.12.0` → `v4.31.1`) record `crm`'s pre-launch development.
Before its first public release the project reset its version to `1.0.0` to shed
the misleading inflated number (see
[ADR 0011](https://github.com/Gharib89/crm/blob/main/docs/adr/0011-reset-to-1.0.0-and-label-gated-bumps.md));
this history is kept for the record. Releases from `1.0.0` on are inserted above
this line by python-semantic-release.

## v4.31.1 (2026-06-18)

### Bug Fixes

- **cli**: Align solution import publish/overwrite flags to opt-in pairs (#378)
  ([#414](https://github.com/Gharib89/crm/pull/414),
  [`c4a3969`](https://github.com/Gharib89/crm/commit/c4a3969df6010a114bb249cc3c91d9cc65477d80))


## v4.31.0 (2026-06-18)

### Bug Fixes

- **translation**: Add --publish to translation import (#377)
  ([#413](https://github.com/Gharib89/crm/pull/413),
  [`6f2af59`](https://github.com/Gharib89/crm/commit/6f2af59fd293125e4d16b26caa8ef306d5d53c60))

- **translation**: Restore publish-all warning when --publish skipped by dry-run
  ([#413](https://github.com/Gharib89/crm/pull/413),
  [`6f2af59`](https://github.com/Gharib89/crm/commit/6f2af59fd293125e4d16b26caa8ef306d5d53c60))

### Documentation

- **translation**: Document --publish flag on translation import
  ([#413](https://github.com/Gharib89/crm/pull/413),
  [`6f2af59`](https://github.com/Gharib89/crm/commit/6f2af59fd293125e4d16b26caa8ef306d5d53c60))

### Features

- **translation**: Add --publish flag to translation import
  ([#413](https://github.com/Gharib89/crm/pull/413),
  [`6f2af59`](https://github.com/Gharib89/crm/commit/6f2af59fd293125e4d16b26caa8ef306d5d53c60))


## v4.30.1 (2026-06-18)

### Bug Fixes

- **solution**: Add solution import --skip-dependency-check
  ([#412](https://github.com/Gharib89/crm/pull/412),
  [`8ceb564`](https://github.com/Gharib89/crm/commit/8ceb564b60281bff9d55b109607fad9f734ade97))


## v4.30.0 (2026-06-18)

### Features

- **async**: Async list --order-by/--filter
  ([`153f279`](https://github.com/Gharib89/crm/commit/153f279804358b43e157bad10aad4dea5b8bf60b))


## v4.29.0 (2026-06-18)

### Features

- **data**: First-class server-side BulkDelete verb
  ([#410](https://github.com/Gharib89/crm/pull/410),
  [`b9c7029`](https://github.com/Gharib89/crm/commit/b9c7029e74247f4e8de20e9ea222b68b6f684f1f))


## v4.28.0 (2026-06-18)

### Documentation

- **ship**: Address copilot review nits ([#407](https://github.com/Gharib89/crm/pull/407),
  [`2631c23`](https://github.com/Gharib89/crm/commit/2631c2352356ce43517fd408dde0408ade3a4a08))

- **ship**: Address copilot round-2 nit ([#407](https://github.com/Gharib89/crm/pull/407),
  [`2631c23`](https://github.com/Gharib89/crm/commit/2631c2352356ce43517fd408dde0408ade3a4a08))

- **ship**: Instruct phase 6 to fill the repo PR template
  ([#407](https://github.com/Gharib89/crm/pull/407),
  [`2631c23`](https://github.com/Gharib89/crm/commit/2631c2352356ce43517fd408dde0408ade3a4a08))

- **ship**: Trim SKILL.md, add Claude+Gemini model tiers
  ([#407](https://github.com/Gharib89/crm/pull/407),
  [`2631c23`](https://github.com/Gharib89/crm/commit/2631c2352356ce43517fd408dde0408ade3a4a08))

- **skill**: Note plugin set-step-state in automation reference
  ([#409](https://github.com/Gharib89/crm/pull/409),
  [`250f7cc`](https://github.com/Gharib89/crm/commit/250f7cc4600c7911eea4122082b3981c189535dd))

### Features

- Add plugin step and image registration options ([#409](https://github.com/Gharib89/crm/pull/409),
  [`250f7cc`](https://github.com/Gharib89/crm/commit/250f7cc4600c7911eea4122082b3981c189535dd))


## v4.27.1 (2026-06-18)

### Bug Fixes

- **metadata**: Add --auto-number-format and entities --filter/--managed-only
  ([#373](https://github.com/Gharib89/crm/pull/373),
  [`bc5007d`](https://github.com/Gharib89/crm/commit/bc5007d78285897d5910fc611e8a4ab5da97282e))

### Chores

- Expand PR template to cover all merge gates ([#408](https://github.com/Gharib89/crm/pull/408),
  [`b8011b0`](https://github.com/Gharib89/crm/commit/b8011b0c878677c23618a7ee302fd9d7de57b8ac))


## v4.27.0 (2026-06-18)

### Features

- **plugin**: Register webhook service endpoints and bind steps to them
  ([#406](https://github.com/Gharib89/crm/pull/406),
  [`ef2ec37`](https://github.com/Gharib89/crm/commit/ef2ec37c77a6b879528fd928a82671a6f5be28f9))


## v4.26.1 (2026-06-18)

### Bug Fixes

- **docs**: Correct phrasing in documentation regarding docs-sync subagent usage
  ([`fd653fd`](https://github.com/Gharib89/crm/commit/fd653fda4855cd48d3d07ab6fd1969fb7376f263))


## v4.26.0 (2026-06-18)

### Features

- **security**: Add --name-contains filter to list-roles, document direct-only scope on
  list-user-roles
  ([`75a4235`](https://github.com/Gharib89/crm/commit/75a42359a2442fa55a9f7a053277886d2a263839))


## v4.25.1 (2026-06-18)

### Bug Fixes

- **view**: Add --query-type and --description to view create
  ([#403](https://github.com/Gharib89/crm/pull/403),
  [`e1fa769`](https://github.com/Gharib89/crm/commit/e1fa769d273bc4f79658fdca85e08fac5e36a679))

### Documentation

- **ship**: Fold issue claim + PR-status reflection into the ship skill
  ([#401](https://github.com/Gharib89/crm/pull/401),
  [`1903d4d`](https://github.com/Gharib89/crm/commit/1903d4d4569edba1d9726ecbe783bc441e245172))


## v4.25.0 (2026-06-18)

### Documentation

- Add AGENTS.md pointing agents to CLAUDE.md
  ([`db08c31`](https://github.com/Gharib89/crm/commit/db08c31fde0250f58a1b4a8efda4fcde1234242f))

### Features

- **records**: Round out data-plane flags (--apply, --if-none-match, --mode delete)
  ([#402](https://github.com/Gharib89/crm/pull/402),
  [`ddcd419`](https://github.com/Gharib89/crm/commit/ddcd419df369b6e7aa88cc94b9ffa34a81de97b9))


## v4.24.0 (2026-06-18)

### Documentation

- Clarify version bump discipline (feat=minor for real features only)
  ([`95a829d`](https://github.com/Gharib89/crm/commit/95a829d4c43df0b67c483e574a916708c023a7e5))

### Features

- **metadata**: Add --kind customer composite lookup
  ([#400](https://github.com/Gharib89/crm/pull/400),
  [`124fab3`](https://github.com/Gharib89/crm/commit/124fab3b1e8669667908e51576adfabd4437bbd8))

### Refactoring

- **cli**: Unify the output-file flag to --output/-o
  ([#362](https://github.com/Gharib89/crm/pull/362),
  [`7482496`](https://github.com/Gharib89/crm/commit/7482496f0eabe60b10e37ca25768a7d345e3f221))


## v4.23.0 (2026-06-18)

### Features

- **security**: Add record sharing verbs (grant/revoke/list-access)
  ([#397](https://github.com/Gharib89/crm/pull/397),
  [`94e5a56`](https://github.com/Gharib89/crm/commit/94e5a56b4ec1b3cbb2ce6016600f97afcdbd2f01))


## v4.22.0 (2026-06-18)

### Features

- **action**: Parameter aliases and @odata.id record-reference params for action function
  ([#396](https://github.com/Gharib89/crm/pull/396),
  [`acece55`](https://github.com/Gharib89/crm/commit/acece555d43c336feaa45e7c777b97308617ed0f))


## v4.21.0 (2026-06-18)

### Features

- **query**: Add change tracking via --track-changes/--delta-token
  ([#395](https://github.com/Gharib89/crm/pull/395),
  [`052ea60`](https://github.com/Gharib89/crm/commit/052ea60100629011c750a11023c5a251ccdda03e))


## v4.20.0 (2026-06-18)

### Features

- **audit**: Retrieve server-side audit change history
  ([#394](https://github.com/Gharib89/crm/pull/394),
  [`82c063c`](https://github.com/Gharib89/crm/commit/82c063c356635861031e738ce348a011fc70c780))


## v4.19.0 (2026-06-18)

### Features

- **plugin**: Consistent --solution across register-assembly/step/image
  ([#393](https://github.com/Gharib89/crm/pull/393),
  [`14a734b`](https://github.com/Gharib89/crm/commit/14a734b86cf927b228ef90c51febb625d3911d8d))


## v4.18.0 (2026-06-18)

### Features

- **form**: Add --type/--all to form list to expose form types
  ([#392](https://github.com/Gharib89/crm/pull/392),
  [`5cf7c4a`](https://github.com/Gharib89/crm/commit/5cf7c4a2ac7d4aff1ac131f1b4f51a4704220297))

### Testing

- **form**: Make form list tests encoder- and org-independent
  ([#392](https://github.com/Gharib89/crm/pull/392),
  [`5cf7c4a`](https://github.com/Gharib89/crm/commit/5cf7c4a2ac7d4aff1ac131f1b4f51a4704220297))


## v4.17.0 (2026-06-18)

### Documentation

- **metadata**: Clarify datetime default — CLI sends Format, server defaults behavior
  ([#391](https://github.com/Gharib89/crm/pull/391),
  [`a46a059`](https://github.com/Gharib89/crm/commit/a46a059c6f1c7e6fa8bb5ecd75a76bbaf50c0601))

### Features

- **metadata**: Add-attribute --behavior to set DateTimeBehavior
  ([#391](https://github.com/Gharib89/crm/pull/391),
  [`a46a059`](https://github.com/Gharib89/crm/commit/a46a059c6f1c7e6fa8bb5ecd75a76bbaf50c0601))


## v4.16.1 (2026-06-18)

### Bug Fixes

- **query**: Default --annotations to True on query odata/fetchxml
  ([#390](https://github.com/Gharib89/crm/pull/390),
  [`0af693c`](https://github.com/Gharib89/crm/commit/0af693cc7a9ce63c9301f7f83d353fe45e40374e))


## v4.16.0 (2026-06-18)

### Features

- **app**: Add app remove-components (RemoveAppComponents)
  ([#389](https://github.com/Gharib89/crm/pull/389),
  [`e81967d`](https://github.com/Gharib89/crm/commit/e81967de6e4cf59faf795fb7e8c426a2ee4f8b20))


## v4.15.0 (2026-06-17)

### Features

- **security**: Add `security user-privileges` (RetrieveUserPrivileges)
  ([#388](https://github.com/Gharib89/crm/pull/388),
  [`17bac1b`](https://github.com/Gharib89/crm/commit/17bac1b2722a44c0865930b7b2b1a66bba315a12))


## v4.14.0 (2026-06-17)

### Features

- **solution**: Add standalone apply-upgrade (DeleteAndPromote)
  ([#387](https://github.com/Gharib89/crm/pull/387),
  [`7648343`](https://github.com/Gharib89/crm/commit/76483433f77650e8787f0fc25a67b814ee2f2b58))


## v4.13.0 (2026-06-17)

### Features

- **view**: Add view list <entity> ([#386](https://github.com/Gharib89/crm/pull/386),
  [`b616f0f`](https://github.com/Gharib89/crm/commit/b616f0f2c7ba4f16925f1673c6796fd3bac45d55))


## v4.12.0 (2026-06-17)

### Documentation

- **metadata**: Document is_bound/return_type/is_composable on list-actions/list-functions
  ([#385](https://github.com/Gharib89/crm/pull/385),
  [`a2ff49c`](https://github.com/Gharib89/crm/commit/a2ff49c8224b9a9cce692a7d75fe50da04af53d9))

### Features

- **metadata**: Surface is_bound/return_type/is_composable in list-actions/list-functions
  ([#385](https://github.com/Gharib89/crm/pull/385),
  [`a2ff49c`](https://github.com/Gharib89/crm/commit/a2ff49c8224b9a9cce692a7d75fe50da04af53d9))


## v4.11.0 (2026-06-17)

### Features

- **action**: Let action function invoke bound functions
  ([#384](https://github.com/Gharib89/crm/pull/384),
  [`7949fb8`](https://github.com/Gharib89/crm/commit/7949fb8e10aec8c079751da3c7c9989f29c51312))


## v4.10.0 (2026-06-17)

### Features

- **query**: Add --all/--max-records to follow @odata.nextLink
  ([#383](https://github.com/Gharib89/crm/pull/383),
  [`5b297e5`](https://github.com/Gharib89/crm/commit/5b297e51ac163de1e91e705fca6af7555a7c4a5e))


## v4.9.0 (2026-06-17)

### Features

- **metadata**: Create and delete alternate keys (EntityKeyMetadata)
  ([#382](https://github.com/Gharib89/crm/pull/382),
  [`99da3a6`](https://github.com/Gharib89/crm/commit/99da3a66f04b3de6752d2952fcfe1bcdf692cb2e))


## v4.8.2 (2026-06-17)

### Bug Fixes

- **cli**: Emit JSON envelope for form/ribbon export to stdout (#349)
  ([#381](https://github.com/Gharib89/crm/pull/381),
  [`2832b24`](https://github.com/Gharib89/crm/commit/2832b24def83692047dd496f558fa14c8c4629fa))


## v4.8.1 (2026-06-17)

### Bug Fixes

- **cli**: Guard entity disassociate/clear-lookup and workflow deactivate behind the destructive
  confirm ([#380](https://github.com/Gharib89/crm/pull/380),
  [`d9f3c72`](https://github.com/Gharib89/crm/commit/d9f3c72fa70531946d09e50c69221dbc526b79fb))


## v4.8.0 (2026-06-17)

### Bug Fixes

- **import**: Gate bulk alt-key enrichment on json mode (when-to-pay)
  ([#379](https://github.com/Gharib89/crm/pull/379),
  [`1847649`](https://github.com/Gharib89/crm/commit/1847649565038d674eceda170122dab5a40f6ea8))

### Continuous Integration

- Build binaries once, trust PR as the gate ([#344](https://github.com/Gharib89/crm/pull/344),
  [`9d94f10`](https://github.com/Gharib89/crm/commit/9d94f10e9d9d84bbd97366fded11d0843fae7d22))

### Documentation

- Add section on subagents for code exploration using the Explore agent
  ([`ed5b4df`](https://github.com/Gharib89/crm/commit/ed5b4df894e0c9c39d693082af2fb204e5001e3e))

- **adr**: Correct 0010 required-checks list + record PSR admin bypass
  ([`d8f9de8`](https://github.com/Gharib89/crm/commit/d8f9de85d45c02983c79a189bf1f97cae27f1ec2))

- **adr**: Record build-once, trust-PR CI/CD pipeline decision (0010)
  ([`c097b14`](https://github.com/Gharib89/crm/commit/c097b1457b4ed8e1eac9f067e2554707d60f71ca))

### Features

- **import**: Surface alternate-key collision hints on bulk data import failures
  ([#379](https://github.com/Gharib89/crm/pull/379),
  [`1847649`](https://github.com/Gharib89/crm/commit/1847649565038d674eceda170122dab5a40f6ea8))


## v4.7.0 (2026-06-16)

### Documentation

- Clarify RequiredLevel string vs null in skill contract
  ([#343](https://github.com/Gharib89/crm/pull/343),
  [`a4bed9d`](https://github.com/Gharib89/crm/commit/a4bed9db47fcd7ccea5925d5c9ca81e7df5c4d8b))

### Features

- Expose write/read validity + required level in metadata attributes
  ([#343](https://github.com/Gharib89/crm/pull/343),
  [`a4bed9d`](https://github.com/Gharib89/crm/commit/a4bed9db47fcd7ccea5925d5c9ca81e7df5c4d8b))


## v4.6.1 (2026-06-16)

### Bug Fixes

- **entity**: Point --data @file users to --data-file
  ([#342](https://github.com/Gharib89/crm/pull/342),
  [`79812af`](https://github.com/Gharib89/crm/commit/79812afc9f919aabf2cc836964ab54178756916a))


## v4.6.0 (2026-06-16)

### Bug Fixes

- Reject empty --key and stray alt_key; clarify docs (review)
  ([#341](https://github.com/Gharib89/crm/pull/341),
  [`0101e30`](https://github.com/Gharib89/crm/commit/0101e301ae668017f34de0777741b1c454c36979))

### Documentation

- Document upsert by alternate key (--key) ([#341](https://github.com/Gharib89/crm/pull/341),
  [`0101e30`](https://github.com/Gharib89/crm/commit/0101e301ae668017f34de0777741b1c454c36979))

### Features

- Upsert by alternate key (entity upsert --key / data import --key)
  ([#341](https://github.com/Gharib89/crm/pull/341),
  [`0101e30`](https://github.com/Gharib89/crm/commit/0101e301ae668017f34de0777741b1c454c36979))


## v4.5.2 (2026-06-16)

### Bug Fixes

- Import-side rebind of exported _<attr>_value lookups
  ([#333](https://github.com/Gharib89/crm/pull/333),
  [`ce27287`](https://github.com/Gharib89/crm/commit/ce272873b771aa499da04e8adb41fb813d000e1f))


## v4.5.1 (2026-06-16)

### Bug Fixes

- Data import reports per-record failures, not just counts
  ([#339](https://github.com/Gharib89/crm/pull/339),
  [`54712d1`](https://github.com/Gharib89/crm/commit/54712d19ed79c8f18015e3fc75a77d066fd30e66))

- Human-mode import failure line always leads with row index
  ([#339](https://github.com/Gharib89/crm/pull/339),
  [`54712d1`](https://github.com/Gharib89/crm/commit/54712d19ed79c8f18015e3fc75a77d066fd30e66))


## v4.5.0 (2026-06-16)

### Features

- **form**: Add field-editing verbs (add-field/remove-field/set-field)
  ([#338](https://github.com/Gharib89/crm/pull/338),
  [`be7353c`](https://github.com/Gharib89/crm/commit/be7353cfc128fac3dc07692d7aec2ae675c90a31))


## v4.4.0 (2026-06-15)

### Features

- Add `app delete` verb that sweeps FK-blocking dependents (#324)
  ([#331](https://github.com/Gharib89/crm/pull/331),
  [`f48e183`](https://github.com/Gharib89/crm/commit/f48e18322bc866d133d04de9e1a582c3efbaaf59))


## v4.3.0 (2026-06-15)

### Documentation

- Reword package-version note in module docstring ([#330](https://github.com/Gharib89/crm/pull/330),
  [`6bc55db`](https://github.com/Gharib89/crm/commit/6bc55db309d8a7548bbb0c5f41bc34546d886382))

### Features

- **solution**: Check package version ceiling in validate --against-org
  ([#330](https://github.com/Gharib89/crm/pull/330),
  [`6bc55db`](https://github.com/Gharib89/crm/commit/6bc55db309d8a7548bbb0c5f41bc34546d886382))


## v4.2.0 (2026-06-15)

### Features

- Add webresource delete verb ([#329](https://github.com/Gharib89/crm/pull/329),
  [`10913f1`](https://github.com/Gharib89/crm/commit/10913f153a7774446bb6f6a274561de49b684f78))


## v4.1.1 (2026-06-15)

### Bug Fixes

- App create --if-exists skip survives publish-before-read duplicate fault
  ([#328](https://github.com/Gharib89/crm/pull/328),
  [`6aa21c6`](https://github.com/Gharib89/crm/commit/6aa21c6d87e64f4f348f38c722f8686bec405917))

- Default max_length for string/memo attributes when omitted
  ([#327](https://github.com/Gharib89/crm/pull/327),
  [`fcf4bc1`](https://github.com/Gharib89/crm/commit/fcf4bc1305fae4315b32aecde2a2643edd10758e))

### Documentation

- **skill**: Add flag-free customization spines + ADR 0009
  ([#320](https://github.com/Gharib89/crm/pull/320),
  [`284725f`](https://github.com/Gharib89/crm/commit/284725fa78811688465f818703f8611a5ea38e30))


## v4.1.0 (2026-06-15)

### Chores

- **claude**: Add docs-sync subagent + edit-guard hooks, wire ship gate
  ([#318](https://github.com/Gharib89/crm/pull/318),
  [`7b63126`](https://github.com/Gharib89/crm/commit/7b631261ea44d2886ecdae2ecaee0516c2f16d43))

### Documentation

- **docs-sync**: Update model from opus to sonnet
  ([`f8ca3fd`](https://github.com/Gharib89/crm/commit/f8ca3fd707d179675556eecd3580192615d574b9))

- **ship-skill**: Add context-discipline guidance for long runs
  ([`f4fc41e`](https://github.com/Gharib89/crm/commit/f4fc41eff90e9178b76f3312fff483feee8245af))

### Features

- **output**: Concise human single-record render with --full escape hatch
  ([#319](https://github.com/Gharib89/crm/pull/319),
  [`3894a1c`](https://github.com/Gharib89/crm/commit/3894a1cf649418a47921723e3d17f17f4f79aa9d))


## v4.0.0 (2026-06-15)

### Features

- **output**: Curate the --json data contract (ADR 0008)
  ([#317](https://github.com/Gharib89/crm/pull/317),
  [`ae75bb3`](https://github.com/Gharib89/crm/commit/ae75bb3dd7b6c98e34f775486177b86fad7bdd99))

### Breaking Changes

- **output**: `query odata` `--json` rows move from `data.value` to a bare array in `data`, and
  `@odata.context`/`@odata.nextLink` leave `data` for `meta`. `entity delete` `--json` renames `id`
  to `_entity_id`. Single-record `--json` `data` has `@odata.*` stripped. Pre-1.0, permitted.


## v3.12.9 (2026-06-15)

### Bug Fixes

- Don't crash profile add when keyring backend panics at the Rust layer
  ([#316](https://github.com/Gharib89/crm/pull/316),
  [`8fc8281`](https://github.com/Gharib89/crm/commit/8fc8281ab0fccfe497cb47d4a9003eb37ee3809e))


## v3.12.8 (2026-06-15)

### Bug Fixes

- **output**: Render solution-component and relationship lists as tables
  ([#315](https://github.com/Gharib89/crm/pull/315),
  [`d7a51fc`](https://github.com/Gharib89/crm/commit/d7a51fc120fdfaaaf49194149c9e0d54824b7b1a))


## v3.12.7 (2026-06-15)

### Bug Fixes

- **query**: Count accepts the entity-set name and is case-insensitive
  ([#314](https://github.com/Gharib89/crm/pull/314),
  [`48a323e`](https://github.com/Gharib89/crm/commit/48a323e656ad90807e7a2448172b50638f18dfc8))

### Documentation

- **cloud-ship-routine**: Force Skill-tool invocation + task-tool fallback
  ([`6fca0fe`](https://github.com/Gharib89/crm/commit/6fca0fe99151802dafa88f2ed226d72094be9033))


## v3.12.6 (2026-06-15)

### Bug Fixes

- **skill**: Echo destination directory on uninstall no-op
  ([#313](https://github.com/Gharib89/crm/pull/313),
  [`d2cf6eb`](https://github.com/Gharib89/crm/commit/d2cf6eb479a951ef803c612a205cf8d9608e84cc))

### Testing

- **skill**: Assert uninstall exit codes before parsing JSON
  ([#313](https://github.com/Gharib89/crm/pull/313),
  [`d2cf6eb`](https://github.com/Gharib89/crm/commit/d2cf6eb479a951ef803c612a205cf8d9608e84cc))


## v3.12.5 (2026-06-15)

### Bug Fixes

- **repl**: Ignore an optional leading 'crm' prefix
  ([#312](https://github.com/Gharib89/crm/pull/312),
  [`620dba2`](https://github.com/Gharib89/crm/commit/620dba202ed16a39db5a66e901fceee4785c4584))


## v3.12.4 (2026-06-14)

### Bug Fixes

- **cli**: Clarify --profile help points at profiles/ under CRM_HOME
  ([#311](https://github.com/Gharib89/crm/pull/311),
  [`6fc5d83`](https://github.com/Gharib89/crm/commit/6fc5d8305ea9ca876912b822f4ae26f352e1f956))

- **cli**: Root help reflects cloud + on-prem; drop hardcoded --profile path
  ([#311](https://github.com/Gharib89/crm/pull/311),
  [`6fc5d83`](https://github.com/Gharib89/crm/commit/6fc5d8305ea9ca876912b822f4ae26f352e1f956))


## v3.12.3 (2026-06-14)

### Bug Fixes

- **cli**: Suggest near-miss top-level command names
  ([#310](https://github.com/Gharib89/crm/pull/310),
  [`3fb1f99`](https://github.com/Gharib89/crm/commit/3fb1f99b9e63b0a126a350f66c2fb718733fe56a))


## v3.12.2 (2026-06-14)

### Bug Fixes

- **cli**: Hint that global flags go before the subcommand
  ([#309](https://github.com/Gharib89/crm/pull/309),
  [`ece8923`](https://github.com/Gharib89/crm/commit/ece892359c8e9acb2f6e2604e0e7593c6fadac43))

### Chores

- **agents**: Cloud ship routine (vendored skills + bootstrap + runbook)
  ([`8f1ce23`](https://github.com/Gharib89/crm/commit/8f1ce2326c5dfd4ae1d9397317497aeac7b05cca))

- **agents**: Install gh in cloud routine + branch/merge-gate fixes
  ([`b1c3ff7`](https://github.com/Gharib89/crm/commit/b1c3ff7cc05b413fc9ffaf920510f96f6261c2ee))

- **metadata**: Drop unused _admin_header_options/_admin_kwargs imports
  ([`20b0668`](https://github.com/Gharib89/crm/commit/20b0668888436f1d8dfccff15ec5d98a0dcd2051))

### Documentation

- **adr**: Record CLI output contract + glossary terms (ADR 0008)
  ([`e0d366d`](https://github.com/Gharib89/crm/commit/e0d366d1856c6056a7a0be730a94475b68d7f067))

- **claude**: Note zsh output-capture traps when driving the CLI
  ([`3fcb54e`](https://github.com/Gharib89/crm/commit/3fcb54e6a5feb3320965e5cc1dc0baf8d641a27b))


## v3.12.1 (2026-06-14)

### Bug Fixes

- **commands**: Clean exit-2 on non-int value:label option input
  ([#296](https://github.com/Gharib89/crm/pull/296),
  [`2eb4102`](https://github.com/Gharib89/crm/commit/2eb410241edc1035a2660342a2cee5275d75bea4))

### Documentation

- Purge real test-org GUIDs from published docs ([#259](https://github.com/Gharib89/crm/pull/259),
  [`5ab576a`](https://github.com/Gharib89/crm/commit/5ab576a6097cc19eb86531b9c766f6f599d9b941))

- **claude**: Note single-test command and pytest e2e default
  ([`34c008e`](https://github.com/Gharib89/crm/commit/34c008ed8ad7ad23cff8ec97c3362327221c20f8))

- **metadata**: Align --update-option help with parser error wording
  ([#296](https://github.com/Gharib89/crm/pull/296),
  [`2eb4102`](https://github.com/Gharib89/crm/commit/2eb410241edc1035a2660342a2cee5275d75bea4))

### Refactoring

- **commands**: Composable seams for per-verb boilerplate
  ([#264](https://github.com/Gharib89/crm/pull/264),
  [`aeee16f`](https://github.com/Gharib89/crm/commit/aeee16f31444a7b6c8b7a79335fca322d3eac0d6))

- **commands**: Split _helpers grab-bag into a package
  ([#271](https://github.com/Gharib89/crm/pull/271),
  [`8cdacce`](https://github.com/Gharib89/crm/commit/8cdacce0b921dd9dd24e0a7d5f2f1e16f9b2b3d6))

- **core**: Single seam for metadata constraint vocabularies
  ([#295](https://github.com/Gharib89/crm/pull/295),
  [`3cca964`](https://github.com/Gharib89/crm/commit/3cca96427f38d0ed06c7992205e6744103e56572))

- **core**: Split solution.py into lifecycle / components / transfer
  ([#265](https://github.com/Gharib89/crm/pull/265),
  [`8e88986`](https://github.com/Gharib89/crm/commit/8e889869691deb52bfac537a92dd36708aef38dc))


## v3.12.0 (2026-06-14)

### Bug Fixes

- **completion**: Quote PS dot-source path; positive-guard the completer loop
  ([#288](https://github.com/Gharib89/crm/pull/288),
  [`a533710`](https://github.com/Gharib89/crm/commit/a5337102a038f09a220d2fdc338ad794cb3ee485))

### Features

- **completion**: Add PowerShell tab-completion ([#288](https://github.com/Gharib89/crm/pull/288),
  [`a533710`](https://github.com/Gharib89/crm/commit/a5337102a038f09a220d2fdc338ad794cb3ee485))


## v3.11.0 (2026-06-14)

### Documentation

- **skill**: Add customization-lifecycle reference + query count example
  ([`ac87ece`](https://github.com/Gharib89/crm/commit/ac87ece842ff5894ae525dd7cf5720d5c22cfe5e))

### Features

- **dry-run**: Resolve & report referenced objects on name-taking writes
  ([#286](https://github.com/Gharib89/crm/pull/286),
  [`d2e54aa`](https://github.com/Gharib89/crm/commit/d2e54aae435274514ad5a5df276655125397c024))

### Refactoring

- Consolidate entity-name resolution into one cache-backed seam
  ([#261](https://github.com/Gharib89/crm/pull/261),
  [`95e1d84`](https://github.com/Gharib89/crm/commit/95e1d84a2151522f24531c94fca74288f4cbb092))

- Deepen the OData response surface on D365Backend
  ([#280](https://github.com/Gharib89/crm/pull/280),
  [`509f564`](https://github.com/Gharib89/crm/commit/509f564ac5421f29a204dee760734c8b0f32b49e))

### Testing

- Finish shared-conftest dedup — drop remaining fixture shadows
  ([#285](https://github.com/Gharib89/crm/pull/285),
  [`4930753`](https://github.com/Gharib89/crm/commit/4930753fd61d669cc351f1b7897433053e7ec86d))

- Shared unit-suite conftest + canonical FakeBackend adapter
  ([#283](https://github.com/Gharib89/crm/pull/283),
  [`2714a06`](https://github.com/Gharib89/crm/commit/2714a063df69e6152f11932e16a1b712ea62e59d))


## v3.10.0 (2026-06-13)

### Features

- Add crm completion command + docs, auto-refresh on self-update
  ([#279](https://github.com/Gharib89/crm/pull/279),
  [`e666861`](https://github.com/Gharib89/crm/commit/e666861bb37b7eb53b2ebb7aa954570508e88310))


## v3.9.4 (2026-06-13)

### Bug Fixes

- **metadata**: Update-relationship writes to un-cast RelationshipDefinitions path
  ([#278](https://github.com/Gharib89/crm/pull/278),
  [`dac4ecc`](https://github.com/Gharib89/crm/commit/dac4ecc409b548a294b38150b661f347f1e2dbdb))


## v3.9.3 (2026-06-13)

### Bug Fixes

- **metadata**: Request $metadata CSDL with XML Accept header (#266)
  ([#277](https://github.com/Gharib89/crm/pull/277),
  [`5974c7c`](https://github.com/Gharib89/crm/commit/5974c7c40bdd741612b8eca55807df2a4d5e4fa2))

### Documentation

- Name agent-on-prem/agent-cloud as the live profiles, document Copilot auto-review
  ([`6e67adc`](https://github.com/Gharib89/crm/commit/6e67adcc891c66202a29dc2b495c120eba417880))


## v3.9.2 (2026-06-13)

### Bug Fixes

- **ribbon**: Unblock add-button/remove on round-trip solution import
  ([#276](https://github.com/Gharib89/crm/pull/276),
  [`cd9ea28`](https://github.com/Gharib89/crm/commit/cd9ea280cb95f83d8921334c78eb6c6e9f6ad451))

### Documentation

- Add worktree-e2e, host-guard, and test-target rules to CLAUDE.md
  ([`25a77e1`](https://github.com/Gharib89/crm/commit/25a77e110f64657093fc5c8781793cccabaf8e15))


## v3.9.1 (2026-06-13)

### Bug Fixes

- **form**: Regenerate internal ids on clone to avoid on-prem collisions
  ([#275](https://github.com/Gharib89/crm/pull/275),
  [`7477088`](https://github.com/Gharib89/crm/commit/74770880359b48d67c0ee56865e9dcc13e387038))

### Documentation

- **agents**: Document priority + effort label axes
  ([#272](https://github.com/Gharib89/crm/pull/272),
  [`30f6384`](https://github.com/Gharib89/crm/commit/30f6384eaeefa41a5e15fb69d1306172b564f4cd))

- **plans**: E2e test completeness implementation plan
  ([`44a69b4`](https://github.com/Gharib89/crm/commit/44a69b449ea0e016b39f4e63b9a9646a795077a6))

- **specs**: E2e test completeness design
  ([`143aa5d`](https://github.com/Gharib89/crm/commit/143aa5d49a517517555207a84771a096dc044c29))

- **specs**: Harden e2e design after review
  ([`3b440fa`](https://github.com/Gharib89/crm/commit/3b440faf3e6a6eba1aadd6ab59fd84b425570a3d))

### Testing

- **e2e**: Complete live coverage + offline enforcement gate
  ([#270](https://github.com/Gharib89/crm/pull/270),
  [`75f4ae7`](https://github.com/Gharib89/crm/commit/75f4ae7e2e93a6be03c6f38026a8cef628113702))

- **e2e**: Profile-based target + credential selection for live suite
  ([#274](https://github.com/Gharib89/crm/pull/274),
  [`df08be8`](https://github.com/Gharib89/crm/commit/df08be8348c508db38e7424ef730927b83f3e274))

- **form**: Use obvious placeholder GUIDs for external-ref constants
  ([#275](https://github.com/Gharib89/crm/pull/275),
  [`7477088`](https://github.com/Gharib89/crm/commit/74770880359b48d67c0ee56865e9dcc13e387038))


## v3.9.0 (2026-06-12)

### Features

- **entity**: Add `entity clone --with-children` (#256)
  ([#258](https://github.com/Gharib89/crm/pull/258),
  [`a053a89`](https://github.com/Gharib89/crm/commit/a053a89930f7e0da97923c486807a83f0c4c99a4))


## v3.8.0 (2026-06-11)

### Features

- **entity**: Add `entity clone` — single-record clone with overrides
  ([#255](https://github.com/Gharib89/crm/pull/255),
  [`dc757d2`](https://github.com/Gharib89/crm/commit/dc757d271ab443d8fcb2d613a5eac14c07ead517))


## v3.7.0 (2026-06-11)

### Bug Fixes

- **entity**: Narrow children $select; validate --filter-entities at CLI boundary
  ([#254](https://github.com/Gharib89/crm/pull/254),
  [`9a9cdd0`](https://github.com/Gharib89/crm/commit/9a9cdd00d98d79614e161fd43d7560427afa018b))

- **entity**: Run children counts under --dry-run; validate regex + chunk size
  ([#254](https://github.com/Gharib89/crm/pull/254),
  [`9a9cdd0`](https://github.com/Gharib89/crm/commit/9a9cdd00d98d79614e161fd43d7560427afa018b))

### Documentation

- **entity**: Say children uses chunked $batch, not "one batched call"
  ([#254](https://github.com/Gharib89/crm/pull/254),
  [`9a9cdd0`](https://github.com/Gharib89/crm/commit/9a9cdd00d98d79614e161fd43d7560427afa018b))

### Features

- **entity**: Add children — per-1:N related-record counts via $batch
  ([#254](https://github.com/Gharib89/crm/pull/254),
  [`9a9cdd0`](https://github.com/Gharib89/crm/commit/9a9cdd00d98d79614e161fd43d7560427afa018b))

- **entity**: Add children — per-1:N related-record counts via $batch (#234)
  ([#254](https://github.com/Gharib89/crm/pull/254),
  [`9a9cdd0`](https://github.com/Gharib89/crm/commit/9a9cdd00d98d79614e161fd43d7560427afa018b))

### Testing

- **e2e**: Seed custom solution + xfail bigint kind
  ([#252](https://github.com/Gharib89/crm/pull/252),
  [`d04f32e`](https://github.com/Gharib89/crm/commit/d04f32e346e4b2a512d7195b829ca2f7bd85dd66))


## v3.6.1 (2026-06-11)

### Performance Improvements

- Lazy-load the HTTP-transport stack so local commands skip the import tax
  ([`d88c754`](https://github.com/Gharib89/crm/commit/d88c754d02dc28f07f86f902820f597eb5acaf0a))


## v3.6.0 (2026-06-11)

### Chores

- **test**: Remove unused imports (call, D365Backend) in fetchxml test
  ([#250](https://github.com/Gharib89/crm/pull/250),
  [`0d70d73`](https://github.com/Gharib89/crm/commit/0d70d73884fa5ba2ef955f9a476243ccdafd0223))

### Features

- **query**: Make ENTITY_SET optional on fetchxml — derive from XML
  ([#250](https://github.com/Gharib89/crm/pull/250),
  [`0d70d73`](https://github.com/Gharib89/crm/commit/0d70d73884fa5ba2ef955f9a476243ccdafd0223))

- **query**: Make ENTITY_SET optional on fetchxml — derive from XML (#202)
  ([#250](https://github.com/Gharib89/crm/pull/250),
  [`0d70d73`](https://github.com/Gharib89/crm/commit/0d70d73884fa5ba2ef955f9a476243ccdafd0223))

### Refactoring

- **query**: Guard empty logical_name in resolver; drop type: ignore in fetchxml cmd
  ([#250](https://github.com/Gharib89/crm/pull/250),
  [`0d70d73`](https://github.com/Gharib89/crm/commit/0d70d73884fa5ba2ef955f9a476243ccdafd0223))

### Testing

- **query**: Strengthen fetchxml tests per round-3 review
  ([#250](https://github.com/Gharib89/crm/pull/250),
  [`0d70d73`](https://github.com/Gharib89/crm/commit/0d70d73884fa5ba2ef955f9a476243ccdafd0223))


## v3.5.0 (2026-06-11)

### Features

- **metadata**: Hint did_you_mean on describe 404 for set-name mistakes
  ([#249](https://github.com/Gharib89/crm/pull/249),
  [`ad7ca98`](https://github.com/Gharib89/crm/commit/ad7ca984cafcb049f60d7215d38fc6865a39b4f1))


## v3.4.0 (2026-06-11)

### Bug Fixes

- **entity**: Address Copilot review comments on duplicate-key enrichment
  ([#248](https://github.com/Gharib89/crm/pull/248),
  [`8aadbe7`](https://github.com/Gharib89/crm/commit/8aadbe76f86562b8e4a81d5f7ca285eb2a68c9f8))

### Features

- **metadata**: Add metadata keys command + enrich duplicate-key errors
  ([#248](https://github.com/Gharib89/crm/pull/248),
  [`8aadbe7`](https://github.com/Gharib89/crm/commit/8aadbe76f86562b8e4a81d5f7ca285eb2a68c9f8))


## v3.3.0 (2026-06-11)

### Features

- **workflow**: Accept friendly names for --category on workflow list
  ([#246](https://github.com/Gharib89/crm/pull/246),
  [`d51e87f`](https://github.com/Gharib89/crm/commit/d51e87f365827aa48f4b266e8b0c3c19d92d58bb))


## v3.2.0 (2026-06-11)

### Bug Fixes

- **emit**: Print warnings before error in human mode
  ([#244](https://github.com/Gharib89/crm/pull/244),
  [`f093b4f`](https://github.com/Gharib89/crm/commit/f093b4fc133464d123aa4b7c4527a162d922d22c))

- **entity**: Thread validate warnings through create D365Error path; simplify payload check
  ([#244](https://github.com/Gharib89/crm/pull/244),
  [`f093b4f`](https://github.com/Gharib89/crm/commit/f093b4fc133464d123aa4b7c4527a162d922d22c))

- **entity**: Tighten human-mode warning test; annotate payload type
  ([#244](https://github.com/Gharib89/crm/pull/244),
  [`f093b4f`](https://github.com/Gharib89/crm/commit/f093b4fc133464d123aa4b7c4527a162d922d22c))

### Documentation

- **entity**: Clarify validate_payload docstring — 1-3 GETs not always 3
  ([#244](https://github.com/Gharib89/crm/pull/244),
  [`f093b4f`](https://github.com/Gharib89/crm/commit/f093b4fc133464d123aa4b7c4527a162d922d22c))

### Features

- **entity**: Warn when create payload contains the primary id
  ([#244](https://github.com/Gharib89/crm/pull/244),
  [`f093b4f`](https://github.com/Gharib89/crm/commit/f093b4fc133464d123aa4b7c4527a162d922d22c))

- **entity**: Warn when create payload contains the primary id (#233)
  ([#244](https://github.com/Gharib89/crm/pull/244),
  [`f093b4f`](https://github.com/Gharib89/crm/commit/f093b4fc133464d123aa4b7c4527a162d922d22c))


## v3.1.5 (2026-06-11)

### Bug Fixes

- **self-update**: Fall back to current_version() when frozen install is up-to-date
  ([#245](https://github.com/Gharib89/crm/pull/245),
  [`b809468`](https://github.com/Gharib89/crm/commit/b8094685a9e1b9c0de9c75085119f4ea1485cfe6))

- **self-update**: Progress messages, clear version labels, expanded skills output
  ([#245](https://github.com/Gharib89/crm/pull/245),
  [`b809468`](https://github.com/Gharib89/crm/commit/b8094685a9e1b9c0de9c75085119f4ea1485cfe6))

- **self-update**: Show progress, fix misleading version label, expand skills output
  ([#245](https://github.com/Gharib89/crm/pull/245),
  [`b809468`](https://github.com/Gharib89/crm/commit/b8094685a9e1b9c0de9c75085119f4ea1485cfe6))


## v3.1.4 (2026-06-11)

### Bug Fixes

- **query**: Widen error message and test matrix to cover all three path forms
  ([#243](https://github.com/Gharib89/crm/pull/243),
  [`51a1687`](https://github.com/Gharib89/crm/commit/51a168720cf5f8fa9421514b1dee6b1f0c7b3360))

### Code Style

- **tests,docs**: Replace real-looking GUID with obvious placeholder
  ([#243](https://github.com/Gharib89/crm/pull/243),
  [`51a1687`](https://github.com/Gharib89/crm/commit/51a168720cf5f8fa9421514b1dee6b1f0c7b3360))

### Documentation

- **query**: Promote odata path-arg contract to documented, tested behavior
  ([#243](https://github.com/Gharib89/crm/pull/243),
  [`51a1687`](https://github.com/Gharib89/crm/commit/51a168720cf5f8fa9421514b1dee6b1f0c7b3360))


## v3.1.3 (2026-06-11)

### Bug Fixes

- **metadata**: Picklist command returns options for State/Status attributes (#229)
  ([#242](https://github.com/Gharib89/crm/pull/242),
  [`c82909c`](https://github.com/Gharib89/crm/commit/c82909c7a97fb6c7a7cbb39df927933907678e64))


## v3.1.2 (2026-06-11)

### Bug Fixes

- **entity**: Accept both --no-return and --return-record on create and update
  ([#241](https://github.com/Gharib89/crm/pull/241),
  [`ddfb1a9`](https://github.com/Gharib89/crm/commit/ddfb1a97e0bbff4736145ee7b6963ecebfc6ade6))


## v3.1.1 (2026-06-11)

### Bug Fixes

- **metadata**: Derive bind_key from referencing nav property, not referenced
  ([#240](https://github.com/Gharib89/crm/pull/240),
  [`e8fdb5e`](https://github.com/Gharib89/crm/commit/e8fdb5ebf17273cdfde088cb4015d529e5a0d988))

### Documentation

- **claude**: Mandate worktree-per-feature for shared checkout
  ([`59a7d97`](https://github.com/Gharib89/crm/commit/59a7d97551164d4b4d071c2bbeed7da8314c0d28))


## v3.1.0 (2026-06-11)

### Documentation

- Record-clone glossary terms + ADR 0007 (no rollback)
  ([#231](https://github.com/Gharib89/crm/pull/231),
  [`89956a3`](https://github.com/Gharib89/crm/commit/89956a38d34f1b33253e58ca4d71b1dd28c289f2))

### Features

- **solution**: Add layer-conflicts to detect unmanaged-layer overlap
  ([#239](https://github.com/Gharib89/crm/pull/239),
  [`93599ce`](https://github.com/Gharib89/crm/commit/93599ce4f0f721efe4b9c87f374fd5c232976a6d))


## v3.0.0 (2026-06-11)

### Documentation

- **out-of-scope**: Reject raw http passthrough verb
  ([#235](https://github.com/Gharib89/crm/pull/235),
  [`512275a`](https://github.com/Gharib89/crm/commit/512275ac1909c6647686cefeb2d239497c908c3a))

### Features

- Dry-run previews only mutations; reads execute ([#236](https://github.com/Gharib89/crm/pull/236),
  [`fb347fa`](https://github.com/Gharib89/crm/commit/fb347fa95ef2c47ed5511662fd09df4938482da8))

### Breaking Changes

- Read verbs under --dry-run (query odata, entity get, action function, …) now execute the real GET
  and return live data instead of returning the {_dry_run, method, url, …} request echo. The
  envelope still carries meta.dry_run: true. The root --dry-run help ("Preview HTTP request without
  issuing it") was a documented contract, so this is a breaking change.


## v2.12.0 (2026-06-11)

### Features

- **skill**: Default install to claude, confirm-overwrite, refresh on self-update
  ([`3f12923`](https://github.com/Gharib89/crm/commit/3f12923f756c6c8f7174581e147a3652f98dfb84))


## v2.11.1 (2026-06-11)

### Bug Fixes

- **self-update**: Suppress upgrade notice after self-update runs
  ([`c63890f`](https://github.com/Gharib89/crm/commit/c63890f1cfa9bb26ee10e0380caeda6748b6dce9))


## v2.11.0 (2026-06-11)

### Build System

- **docs**: Cap mkdocs deps below 2.0 to keep strict build reproducible
  ([`2b38ee9`](https://github.com/Gharib89/crm/commit/2b38ee95949fe84b95dc9029f663062672eeeda0))

### Documentation

- **adr**: Record self-update refreshes installed skills
  ([#225](https://github.com/Gharib89/crm/pull/225),
  [`902a03a`](https://github.com/Gharib89/crm/commit/902a03a17f2e5825825cfb045a6318767c62ac39))

- **adr**: Record stay-on-Material-9x, ProperDocs when forced
  ([#224](https://github.com/Gharib89/crm/pull/224),
  [`f8bf24f`](https://github.com/Gharib89/crm/commit/f8bf24f35fc385710de429288e7be68e0acbff9b))

### Features

- **profile**: Inline questionary pickers + --client-secret alias
  ([#226](https://github.com/Gharib89/crm/pull/226),
  [`48d3d06`](https://github.com/Gharib89/crm/commit/48d3d066be65857e71cd0d5f1536f0be81aad77f))


## v2.10.0 (2026-06-11)

### Features

- **self-update**: Add crm self-update + passive update notice
  ([#219](https://github.com/Gharib89/crm/pull/219),
  [`9959404`](https://github.com/Gharib89/crm/commit/9959404e6e1dffe6ded6e30529d678d40d3bdffd))


## v2.9.0 (2026-06-10)

### Features

- **workflow**: Assess classic workflows for cloud-flow migration
  ([#199](https://github.com/Gharib89/crm/pull/199),
  [`d6c91fc`](https://github.com/Gharib89/crm/commit/d6c91fca200d6a141f9e03a28e1c5a95fc07d8e4))


## v2.8.1 (2026-06-10)

### Bug Fixes

- **entity**: Rank did_you_mean for numbered field families
  ([#198](https://github.com/Gharib89/crm/pull/198),
  [`903b2c1`](https://github.com/Gharib89/crm/commit/903b2c118f730cde7625ca514a02762bbeaff463))


## v2.8.0 (2026-06-10)

### Documentation

- **scope**: Record environment-admin verbs as out-of-scope
  ([#201](https://github.com/Gharib89/crm/pull/201),
  [`93e1adc`](https://github.com/Gharib89/crm/commit/93e1adc313bee5c0b62228ed487a5346aa24e15f))

### Features

- **view**: Descending sort in view create --order
  ([#217](https://github.com/Gharib89/crm/pull/217),
  [`9b8937f`](https://github.com/Gharib89/crm/commit/9b8937f85d748d3475232c4ad07472e076ada221))


## v2.7.0 (2026-06-10)

### Documentation

- **skill**: Add `crm batch` standalone section to records.md
  ([#189](https://github.com/Gharib89/crm/pull/189),
  [`bc4cd98`](https://github.com/Gharib89/crm/commit/bc4cd985a617ac081d050f20e4ac574e20accff5))

- **skill**: Add edit-existing-view recipe to authoring.md
  ([#188](https://github.com/Gharib89/crm/pull/188),
  [`0d1ea0c`](https://github.com/Gharib89/crm/commit/0d1ea0cf914db06332c9b82d6bd1ede627078f0a))

- **skill**: Add plug-in trace-log debugging recipe to automation.md
  ([`2770f1d`](https://github.com/Gharib89/crm/commit/2770f1d9f4191c665cbb69a3e63ad2433f11c338))

- **skill**: Teach early-bound codegen toolchain + ADR no-wrapper
  ([#194](https://github.com/Gharib89/crm/pull/194),
  [`2664786`](https://github.com/Gharib89/crm/commit/2664786efe01c2fc9e661efd390357132dc014b7))

- **skill**: Teach role component-type + managed-import privilege strip
  ([#190](https://github.com/Gharib89/crm/pull/190),
  [`caa0326`](https://github.com/Gharib89/crm/commit/caa0326b7575eb9c8c76ebfc9a7be1fa863d002b))

- **skill**: Validate-first default + on-prem business-rule deactivate caveat
  ([`b6c91a3`](https://github.com/Gharib89/crm/commit/b6c91a37460f2525b4d154f91ee4451102a5a1d5))

### Features

- **solution**: Managed-lifecycle verbs clone-as-patch, stage-and-upgrade, uninstall
  ([#216](https://github.com/Gharib89/crm/pull/216),
  [`a42fa32`](https://github.com/Gharib89/crm/commit/a42fa32d0afca1578d1c88215a1f63a0540ee2f6))


## v2.6.2 (2026-06-10)

### Bug Fixes

- **batch**: Parse inner error from failing $batch, reject leading-slash op urls
  ([#212](https://github.com/Gharib89/crm/pull/212),
  [`b42f0dd`](https://github.com/Gharib89/crm/commit/b42f0dd797d97e4565c45b783bd679f29a364a85))


## v2.6.1 (2026-06-10)

### Bug Fixes

- Reject OData params in query odata entity-set arg client-side
  ([#185](https://github.com/Gharib89/crm/pull/185),
  [`056c5b2`](https://github.com/Gharib89/crm/commit/056c5b2d580e15c312fbe8a8f7672028a41f76bd))


## v2.6.0 (2026-06-10)

### Features

- **translation**: Add translation export/import verbs
  ([#210](https://github.com/Gharib89/crm/pull/210),
  [`c5355e7`](https://github.com/Gharib89/crm/commit/c5355e717f3315f140ddf2ec545b92dc1a412c33))


## v2.5.0 (2026-06-10)

### Documentation

- **skill**: Add failed-import investigation recipe to solutions reference
  ([#183](https://github.com/Gharib89/crm/pull/183),
  [`c72f4d4`](https://github.com/Gharib89/crm/commit/c72f4d43d94417bf34f5c273813d63493334aa72))

- **skill**: Add records-verb router to command discovery
  ([#184](https://github.com/Gharib89/crm/pull/184),
  [`7153e53`](https://github.com/Gharib89/crm/commit/7153e53558c9e00c86fdf1bbe2bb49d779ec507e))

### Features

- **plugin**: Add step-image registration verbs ([#193](https://github.com/Gharib89/crm/pull/193),
  [`f1560d7`](https://github.com/Gharib89/crm/commit/f1560d7bd79674aadce3452e5745bcc9fd71e46e))


## v2.4.4 (2026-06-10)

### Bug Fixes

- **solution**: Sync ImportSolution fallback so import-result is usable on-prem
  ([#182](https://github.com/Gharib89/crm/pull/182),
  [`6082d77`](https://github.com/Gharib89/crm/commit/6082d77375987af24be2c01d63c21b121a4eee81))


## v2.4.3 (2026-06-10)

### Bug Fixes

- **solution**: Remove-component sends SolutionComponent entity-reference shape
  ([#181](https://github.com/Gharib89/crm/pull/181),
  [`255fcd5`](https://github.com/Gharib89/crm/commit/255fcd56ba6c4c666e01f4dbf41774fa7fa8a667))


## v2.4.2 (2026-06-10)

### Bug Fixes

- **commands**: Wrap _load_payload JSON parse failure as UsageError
  ([#206](https://github.com/Gharib89/crm/pull/206),
  [`8bc4582`](https://github.com/Gharib89/crm/commit/8bc4582d82b4d8ed25a78050c3b5d21b85b3dc04))


## v2.4.1 (2026-06-10)

### Bug Fixes

- **metadata**: Get-optionset 400 — drop invalid $expand=Options
  ([#205](https://github.com/Gharib89/crm/pull/205),
  [`42683e9`](https://github.com/Gharib89/crm/commit/42683e902654b72f421489a9bb7b9b54ff476b52))

### Documentation

- **research**: Backlog filed — issue numbers recorded
  ([`3d597e3`](https://github.com/Gharib89/crm/commit/3d597e3a7b6ceb2785235d54df9ecb500f147c1c))

- **research**: Cleanup confirmation and final criteria check
  ([`336a2a4`](https://github.com/Gharib89/crm/commit/336a2a492328d9121082dbee361534cec13aed13))

- **research**: Coverage matrix (Phase 2 complete)
  ([`177903e`](https://github.com/Gharib89/crm/commit/177903e9942b1ead75d97366c44c2ea32326ee66))

- **research**: CRM developer scenarios report (Phase 4 report)
  ([`ca8a142`](https://github.com/Gharib89/crm/commit/ca8a14253805e595eabcc783dc7cd859670a09cb))

- **research**: Draft enhancement backlog for review
  ([`2bee836`](https://github.com/Gharib89/crm/commit/2bee836f6505268f976ce8fae0cc447c2db4c62d))

- **research**: Harvest scenario candidates from five source families
  ([`acb5566`](https://github.com/Gharib89/crm/commit/acb5566c4811ac3c11575f8c00353db070f4dd0e))

- **research**: Ingest prior art into scenario harvest
  ([`510fa70`](https://github.com/Gharib89/crm/commit/510fa7045daae399b6f70194d79fb8a9b9e465b1))

- **research**: Minimal repros for trial-discovered CLI bugs
  ([`2777245`](https://github.com/Gharib89/crm/commit/2777245d4bcf1af361a852187d356f4e42f9efe7))

- **research**: Scenario catalogue (Phase 1 complete)
  ([`d5738f4`](https://github.com/Gharib89/crm/commit/d5738f4f667cc15d3e6e929219dd129d7edea762))

- **research**: Skill trial log (Phase 3 complete)
  ([`3d18a8c`](https://github.com/Gharib89/crm/commit/3d18a8c0abdea5f273d17f3da3959a7a515a1abf))

- **research**: Trial plan and environment readiness
  ([`e7dc7b7`](https://github.com/Gharib89/crm/commit/e7dc7b7032e7ea5f359daebcae77fa296504c492))


## v2.4.0 (2026-06-10)

### Documentation

- **copilot**: Add custom instructions for Copilot code review
  ([`f50598c`](https://github.com/Gharib89/crm/commit/f50598c7a97a35bd22327df51d37afb97fffab15))

### Features

- **sla**: Add sla activate orchestrating backing workflows with structured compile-error reporting
  ([#168](https://github.com/Gharib89/crm/pull/168),
  [`9c010f1`](https://github.com/Gharib89/crm/commit/9c010f1decf527c6797037dc4e8c035218e85dec))


## v2.3.0 (2026-06-10)

### Documentation

- **plans**: CRM developer scenarios research implementation plan
  ([`694cd59`](https://github.com/Gharib89/crm/commit/694cd5984374453d7c81ccc7ce666c244189dd42))

- **specs**: Add CRM developer scenarios research design
  ([`68f45fc`](https://github.com/Gharib89/crm/commit/68f45fcba24525f3195a353a1e9c90f4ca421cd1))

- **workflow**: Add duplicate-definition detection recipe
  ([#165](https://github.com/Gharib89/crm/pull/165),
  [`ecde5ce`](https://github.com/Gharib89/crm/commit/ecde5ce6132788d2a25a7716fcb4b18f16a64364))

### Features

- **workflow**: Add delete verb resolving activation records to their definition
  ([#164](https://github.com/Gharib89/crm/pull/164),
  [`7f5d6de`](https://github.com/Gharib89/crm/commit/7f5d6de5b894f97ca8cbaee22cba2a0031bd8782))


## v2.2.0 (2026-06-10)

### Documentation

- Add ADR 0003 (Web API only, no SOAP) + workflow record glossary
  ([`1ab94e1`](https://github.com/Gharib89/crm/commit/1ab94e13764f870438a5b06e1ebd4b936fb008ee))

### Features

- **workflow**: Auto-resolve activation-record GUIDs to parent definition
  ([#176](https://github.com/Gharib89/crm/pull/176),
  [`8d966c7`](https://github.com/Gharib89/crm/commit/8d966c7250838b5ca1b0408bc5998ce9637a697e))


## v2.1.2 (2026-06-09)

### Bug Fixes

- **solution**: Validate --against-org detects BPF stage GUID collisions in Workflows XAML
  ([#163](https://github.com/Gharib89/crm/pull/163),
  [`7059231`](https://github.com/Gharib89/crm/commit/70592315eddfe050d80a9f9f2842d0092f7efa4c))

### Documentation

- **out-of-scope**: Reject plugin step clone-from-existing
  ([#169](https://github.com/Gharib89/crm/pull/169),
  [`f734374`](https://github.com/Gharib89/crm/commit/f73437454417a5a59121941d324a09b7d016998c))


## v2.1.1 (2026-06-09)

### Bug Fixes

- **query**: Detect unsupported OData 'in' operator, redirect to In function
  ([#174](https://github.com/Gharib89/crm/pull/174),
  [`7c6b2b3`](https://github.com/Gharib89/crm/commit/7c6b2b3c3eec388e6c6ca02b219b4147871cd9c0))

### Documentation

- **triage**: Record solution-clone as out-of-scope
  ([#166](https://github.com/Gharib89/crm/pull/166),
  [`d3e211d`](https://github.com/Gharib89/crm/commit/d3e211d9840fbecb7c18fbba330dcaf493b6e6da))


## v2.1.0 (2026-06-09)

### Features

- Entity delete emits deactivate-parent hint on workflow activation-record GUID
  ([#173](https://github.com/Gharib89/crm/pull/173),
  [`009732c`](https://github.com/Gharib89/crm/commit/009732c0d5cb0a13504d9f7b52ca5bc3bd84f6b9))

- Entity delete emits deactivate-parent hint on workflow activation-record GUID (#161)
  ([#173](https://github.com/Gharib89/crm/pull/173),
  [`009732c`](https://github.com/Gharib89/crm/commit/009732c0d5cb0a13504d9f7b52ca5bc3bd84f6b9))

### Refactoring

- Gate workflow import on exact code; fix overpromising delete-hint doc
  ([#173](https://github.com/Gharib89/crm/pull/173),
  [`009732c`](https://github.com/Gharib89/crm/commit/009732c0d5cb0a13504d9f7b52ca5bc3bd84f6b9))

- Lazy-import workflow module on entity delete error path
  ([#173](https://github.com/Gharib89/crm/pull/173),
  [`009732c`](https://github.com/Gharib89/crm/commit/009732c0d5cb0a13504d9f7b52ca5bc3bd84f6b9))


## v2.0.2 (2026-06-09)

### Bug Fixes

- Workflow activate/deactivate hint resolves parent draft on activation-record GUID
  ([#160](https://github.com/Gharib89/crm/pull/160),
  [`ada1bb5`](https://github.com/Gharib89/crm/commit/ada1bb506424391dffd16fc4377ebf7b2a7d1255))


## v2.0.1 (2026-06-09)

### Bug Fixes

- Register_step binds sdkmessageprocessingstep lookups with lowercase nav-property names
  ([#159](https://github.com/Gharib89/crm/pull/159),
  [`768231b`](https://github.com/Gharib89/crm/commit/768231be3820b37114dc4efcf9c1b77e0083b83d))


## v2.0.0 (2026-06-09)

### Documentation

- **plan**: Profile & credential UX revamp implementation plan
  ([`ebf862b`](https://github.com/Gharib89/crm/commit/ebf862b44e0aae7c907384630464ee9d1f91a048))

- **spec**: Crm update command + startup update nudge design
  ([`93b4281`](https://github.com/Gharib89/crm/commit/93b428156ad910ff042af13f240fc197198c34b4))

- **spec**: Profile & credential UX revamp design (v2.0.0)
  ([`1beca81`](https://github.com/Gharib89/crm/commit/1beca812d1101dfc27e0896a74ff94bef48c6f59))

### Features

- Profile-first credential UX — replace init/connect, drop .env/env-var creds
  ([#171](https://github.com/Gharib89/crm/pull/171),
  [`fa0df11`](https://github.com/Gharib89/crm/commit/fa0df11393089fa8024b413d80be686da106153a))

### Breaking Changes

- `crm init` and `crm connection connect` (plus the migrated/removed `profiles` / `disconnect` /
  `set-password` / `delete-password` verbs under `connection`) are removed — use `crm profile
  add|use|list|edit|rm|set-password|delete-password`. `.env` autoload and every `D365_*` / `CRM_*`
  credential env var (and the `CRM_AUTH_SCHEME` override) are no longer read. `CRM_HOME` is the only
  retained env knob.


## v1.9.0 (2026-06-09)

### Features

- **skill**: Split SKILL.md into thin router + on-demand reference files
  ([#158](https://github.com/Gharib89/crm/pull/158),
  [`d1be79a`](https://github.com/Gharib89/crm/commit/d1be79a9f0b8ed4290769f82358665dcdf6b7fbc))


## v1.8.0 (2026-06-09)

### Bug Fixes

- **clone**: Consolidate publish_all to single call after all opt-in layers
  ([#157](https://github.com/Gharib89/crm/pull/157),
  [`737f382`](https://github.com/Gharib89/crm/commit/737f382f300f3ba0e7a07558413485efe9428a2f))

### Documentation

- Update stale opt-in layer text to include charts
  ([#157](https://github.com/Gharib89/crm/pull/157),
  [`737f382`](https://github.com/Gharib89/crm/commit/737f382f300f3ba0e7a07558413485efe9428a2f))

### Features

- **metadata**: Add --with-charts to clone-entity ([#157](https://github.com/Gharib89/crm/pull/157),
  [`737f382`](https://github.com/Gharib89/crm/commit/737f382f300f3ba0e7a07558413485efe9428a2f))

- **metadata**: Add --with-charts to clone-entity (#153)
  ([#157](https://github.com/Gharib89/crm/pull/157),
  [`737f382`](https://github.com/Gharib89/crm/commit/737f382f300f3ba0e7a07558413485efe9428a2f))


## v1.7.0 (2026-06-09)

### Documentation

- **plans**: Add export-spec and cli-robustness implementation plan
  ([`473d5a7`](https://github.com/Gharib89/crm/commit/473d5a7ef3f7395ced807f63b7a2912248abb5f7))

### Features

- Add crm form command group (list/clone/export) ([#156](https://github.com/Gharib89/crm/pull/156),
  [`f180386`](https://github.com/Gharib89/crm/commit/f180386fd3ca0cfb76602c1c0fdd2d4b02d026cd))


## v1.6.1 (2026-06-09)

### Bug Fixes

- Export-spec warns on dropped columns; Windows UTF-8 output; metadata-update hint; apply adds
  referenced option sets
  ([`4816f97`](https://github.com/Gharib89/crm/commit/4816f97e26fded9bc8b062771307b7cce7772e30))


## v1.6.0 (2026-06-08)

### Chores

- Add .worktrees/ to .gitignore
  ([`2a01d5d`](https://github.com/Gharib89/crm/commit/2a01d5d7b63d3fad28f9ae76c9d2f018826eb15d))

### Features

- **metadata**: Add clone-entity command ([#143](https://github.com/Gharib89/crm/pull/143),
  [`a20ed6e`](https://github.com/Gharib89/crm/commit/a20ed6ef2283d84254d5592d84c3c76032ba5ce7))


## v1.5.0 (2026-06-08)

### Bug Fixes

- **workflow**: Address Copilot round-1 findings ([#152](https://github.com/Gharib89/crm/pull/152),
  [`a4f9fcd`](https://github.com/Gharib89/crm/commit/a4f9fcdd9ec71549e8fff82b457d298da8599c68))

- **workflow**: Address Copilot round-2 findings ([#152](https://github.com/Gharib89/crm/pull/152),
  [`a4f9fcd`](https://github.com/Gharib89/crm/commit/a4f9fcdd9ec71549e8fff82b457d298da8599c68))

- **workflow**: Address Copilot round-3 findings ([#152](https://github.com/Gharib89/crm/pull/152),
  [`a4f9fcd`](https://github.com/Gharib89/crm/commit/a4f9fcdd9ec71549e8fff82b457d298da8599c68))

### Documentation

- **plan**: Implementation plan for crm workflow clone/export/import
  ([#152](https://github.com/Gharib89/crm/pull/152),
  [`a4f9fcd`](https://github.com/Gharib89/crm/commit/a4f9fcdd9ec71549e8fff82b457d298da8599c68))

- **spec**: Design for crm metadata clone-entity ([#152](https://github.com/Gharib89/crm/pull/152),
  [`a4f9fcd`](https://github.com/Gharib89/crm/commit/a4f9fcdd9ec71549e8fff82b457d298da8599c68))

- **spec**: Design for crm workflow clone/export/import
  ([#152](https://github.com/Gharib89/crm/pull/152),
  [`a4f9fcd`](https://github.com/Gharib89/crm/commit/a4f9fcdd9ec71549e8fff82b457d298da8599c68))

- **spec**: Link clone-entity spec to follow-up #151
  ([#152](https://github.com/Gharib89/crm/pull/152),
  [`a4f9fcd`](https://github.com/Gharib89/crm/commit/a4f9fcdd9ec71549e8fff82b457d298da8599c68))

- **spec**: Sequence #144 before #143; --with-workflows back in scope
  ([#152](https://github.com/Gharib89/crm/pull/152),
  [`a4f9fcd`](https://github.com/Gharib89/crm/commit/a4f9fcdd9ec71549e8fff82b457d298da8599c68))

- **workflow**: Document clone/export/import ([#152](https://github.com/Gharib89/crm/pull/152),
  [`a4f9fcd`](https://github.com/Gharib89/crm/commit/a4f9fcdd9ec71549e8fff82b457d298da8599c68))

### Features

- **workflow**: Add 'workflow clone' command ([#152](https://github.com/Gharib89/crm/pull/152),
  [`a4f9fcd`](https://github.com/Gharib89/crm/commit/a4f9fcdd9ec71549e8fff82b457d298da8599c68))

- **workflow**: Add 'workflow export' and 'workflow import' commands
  ([#152](https://github.com/Gharib89/crm/pull/152),
  [`a4f9fcd`](https://github.com/Gharib89/crm/commit/a4f9fcdd9ec71549e8fff82b457d298da8599c68))

- **workflow**: Add clone, export, and import commands (#144)
  ([#152](https://github.com/Gharib89/crm/pull/152),
  [`a4f9fcd`](https://github.com/Gharib89/crm/commit/a4f9fcdd9ec71549e8fff82b457d298da8599c68))

- **workflow**: Add export_workflow/import_workflow round-trip
  ([#152](https://github.com/Gharib89/crm/pull/152),
  [`a4f9fcd`](https://github.com/Gharib89/crm/commit/a4f9fcdd9ec71549e8fff82b457d298da8599c68))

- **workflow**: Add get_workflow definition retrieval
  ([#152](https://github.com/Gharib89/crm/pull/152),
  [`a4f9fcd`](https://github.com/Gharib89/crm/commit/a4f9fcdd9ec71549e8fff82b457d298da8599c68))

- **workflow**: Add retarget_xaml transform for clone
  ([#152](https://github.com/Gharib89/crm/pull/152),
  [`a4f9fcd`](https://github.com/Gharib89/crm/commit/a4f9fcdd9ec71549e8fff82b457d298da8599c68))

- **workflow**: Clone_workflow_to_entity with tiered category guard
  ([#152](https://github.com/Gharib89/crm/pull/152),
  [`a4f9fcd`](https://github.com/Gharib89/crm/commit/a4f9fcdd9ec71549e8fff82b457d298da8599c68))

### Testing

- **workflow**: Align clone with live-org field requirements
  ([#152](https://github.com/Gharib89/crm/pull/152),
  [`a4f9fcd`](https://github.com/Gharib89/crm/commit/a4f9fcdd9ec71549e8fff82b457d298da8599c68))


## v1.4.0 (2026-06-08)

### Bug Fixes

- **ribbon**: Add dry-run support, fix pyright basic pragma in tests
  ([#150](https://github.com/Gharib89/crm/pull/150),
  [`2f20ed3`](https://github.com/Gharib89/crm/commit/2f20ed3bfa18bd6667d026c0c800f4b7dee02216))

- **ribbon**: Fix remaining pyright errors in test_ribbon.py
  ([#150](https://github.com/Gharib89/crm/pull/150),
  [`2f20ed3`](https://github.com/Gharib89/crm/commit/2f20ed3bfa18bd6667d026c0c800f4b7dee02216))

- **ribbon**: Guard empty slugify, replace assert with if-guard, remove unused code
  ([#150](https://github.com/Gharib89/crm/pull/150),
  [`2f20ed3`](https://github.com/Gharib89/crm/commit/2f20ed3bfa18bd6667d026c0c800f4b7dee02216))

- **ribbon**: Guard None solution before _load_solution_ribbon_diff
  ([#150](https://github.com/Gharib89/crm/pull/150),
  [`2f20ed3`](https://github.com/Gharib89/crm/commit/2f20ed3bfa18bd6667d026c0c800f4b7dee02216))

- **ribbon**: Harden ZIP decode, improve error messages, fix bundler spec
  ([#150](https://github.com/Gharib89/crm/pull/150),
  [`2f20ed3`](https://github.com/Gharib89/crm/commit/2f20ed3bfa18bd6667d026c0c800f4b7dee02216))

### Documentation

- **plan**: Implementation plan for crm ribbon command group
  ([#150](https://github.com/Gharib89/crm/pull/150),
  [`2f20ed3`](https://github.com/Gharib89/crm/commit/2f20ed3bfa18bd6667d026c0c800f4b7dee02216))

- **ribbon**: How-to, README capability, SKILL entry
  ([#150](https://github.com/Gharib89/crm/pull/150),
  [`2f20ed3`](https://github.com/Gharib89/crm/commit/2f20ed3bfa18bd6667d026c0c800f4b7dee02216))

- **spec**: Design for crm ribbon command group ([#150](https://github.com/Gharib89/crm/pull/150),
  [`2f20ed3`](https://github.com/Gharib89/crm/commit/2f20ed3bfa18bd6667d026c0c800f4b7dee02216))

- **spec**: Verify ribbon decode + group ids against live org
  ([#150](https://github.com/Gharib89/crm/pull/150),
  [`2f20ed3`](https://github.com/Gharib89/crm/commit/2f20ed3bfa18bd6667d026c0c800f4b7dee02216))

### Features

- **ribbon**: Add crm ribbon command group (#142) ([#150](https://github.com/Gharib89/crm/pull/150),
  [`2f20ed3`](https://github.com/Gharib89/crm/commit/2f20ed3bfa18bd6667d026c0c800f4b7dee02216))

- **ribbon**: Add_custom_action injects button + command nodes
  ([#150](https://github.com/Gharib89/crm/pull/150),
  [`2f20ed3`](https://github.com/Gharib89/crm/commit/2f20ed3bfa18bd6667d026c0c800f4b7dee02216))

- **ribbon**: Apply_ribbon_change export->validate->import->publish
  ([#150](https://github.com/Gharib89/crm/pull/150),
  [`2f20ed3`](https://github.com/Gharib89/crm/commit/2f20ed3bfa18bd6667d026c0c800f4b7dee02216))

- **ribbon**: Customizations.xml entity + RibbonDiffXml navigation
  ([#150](https://github.com/Gharib89/crm/pull/150),
  [`2f20ed3`](https://github.com/Gharib89/crm/commit/2f20ed3bfa18bd6667d026c0c800f4b7dee02216))

- **ribbon**: Decode RetrieveEntityRibbon CompressedEntityXml zip
  ([#150](https://github.com/Gharib89/crm/pull/150),
  [`2f20ed3`](https://github.com/Gharib89/crm/commit/2f20ed3bfa18bd6667d026c0c800f4b7dee02216))

- **ribbon**: Group mapping + deterministic button id helpers
  ([#150](https://github.com/Gharib89/crm/pull/150),
  [`2f20ed3`](https://github.com/Gharib89/crm/commit/2f20ed3bfa18bd6667d026c0c800f4b7dee02216))

- **ribbon**: Parse custom buttons from RibbonDiffXml
  ([#150](https://github.com/Gharib89/crm/pull/150),
  [`2f20ed3`](https://github.com/Gharib89/crm/commit/2f20ed3bfa18bd6667d026c0c800f4b7dee02216))

- **ribbon**: Remove_custom_action drops action + orphaned command
  ([#150](https://github.com/Gharib89/crm/pull/150),
  [`2f20ed3`](https://github.com/Gharib89/crm/commit/2f20ed3bfa18bd6667d026c0c800f4b7dee02216))

- **ribbon**: Retrieve_entity_ribbon via inline-literal RetrieveEntityRibbon
  ([#150](https://github.com/Gharib89/crm/pull/150),
  [`2f20ed3`](https://github.com/Gharib89/crm/commit/2f20ed3bfa18bd6667d026c0c800f4b7dee02216))

- **ribbon**: Ribbon add-button with webresource pre-flight
  ([#150](https://github.com/Gharib89/crm/pull/150),
  [`2f20ed3`](https://github.com/Gharib89/crm/commit/2f20ed3bfa18bd6667d026c0c800f4b7dee02216))

- **ribbon**: Ribbon export command + group registration
  ([#150](https://github.com/Gharib89/crm/pull/150),
  [`2f20ed3`](https://github.com/Gharib89/crm/commit/2f20ed3bfa18bd6667d026c0c800f4b7dee02216))

- **ribbon**: Ribbon list reads custom buttons from solution
  ([#150](https://github.com/Gharib89/crm/pull/150),
  [`2f20ed3`](https://github.com/Gharib89/crm/commit/2f20ed3bfa18bd6667d026c0c800f4b7dee02216))

- **ribbon**: Ribbon remove with destructive confirm
  ([#150](https://github.com/Gharib89/crm/pull/150),
  [`2f20ed3`](https://github.com/Gharib89/crm/commit/2f20ed3bfa18bd6667d026c0c800f4b7dee02216))


## v1.3.0 (2026-06-08)

### Chores

- **plan**: Add the plan file for issue 140
  ([`a7c26ec`](https://github.com/Gharib89/crm/commit/a7c26ecaab2e8202754f43a42586f05aa1ffeba0))

### Documentation

- **spec**: Design for crm solution validate ([#141](https://github.com/Gharib89/crm/pull/141),
  [`361510a`](https://github.com/Gharib89/crm/commit/361510a41305ef1e7785b53be3fb4b658c7ab05a))

### Features

- **solution**: Add crm solution validate for offline pre-import checks
  ([#141](https://github.com/Gharib89/crm/pull/141),
  [`4b1806a`](https://github.com/Gharib89/crm/commit/4b1806a37182e57cab8174844d3f1dfe3711a3aa))


## v1.2.0 (2026-06-08)

### Features

- **keyring**: Promote keyring to core dependency
  ([`3500745`](https://github.com/Gharib89/crm/commit/3500745df1f3c4f58bc6f7ba128a24936e2a51c0))


## v1.1.1 (2026-06-08)

### Bug Fixes

- **solution**: Omit ImportJobId on on-prem; recover server-assigned id from asyncop
  ([`2870969`](https://github.com/Gharib89/crm/commit/287096939e52f227f6d005afce86d47b8d993d40))

- **solution**: Suppress false Pyright unused-function warning on _import_job_id_rejected
  ([`ec37686`](https://github.com/Gharib89/crm/commit/ec376860d9184cfd5658f057ea79be198954675f))

### Documentation

- **install**: Add uv tool install option for ASR-blocked machines
  ([`bed9523`](https://github.com/Gharib89/crm/commit/bed952374cadfae49ae53abc01575858441cef86))


## v1.1.0 (2026-06-07)

### Documentation

- **connection**: Document 'set-password' for storing profile secrets
  ([#139](https://github.com/Gharib89/crm/pull/139),
  [`1dc7387`](https://github.com/Gharib89/crm/commit/1dc73876c89c839e70807988a0d8331f8cb3219d))

- **plan**: Add set-password (#137) implementation plan
  ([#139](https://github.com/Gharib89/crm/pull/139),
  [`1dc7387`](https://github.com/Gharib89/crm/commit/1dc73876c89c839e70807988a0d8331f8cb3219d))

### Features

- **connection**: Add 'set-password' to store a secret for any profile
  ([#139](https://github.com/Gharib89/crm/pull/139),
  [`1dc7387`](https://github.com/Gharib89/crm/commit/1dc73876c89c839e70807988a0d8331f8cb3219d))

- **connection**: Add 'set-password' to store a secret for any profile (#137)
  ([#139](https://github.com/Gharib89/crm/pull/139),
  [`1dc7387`](https://github.com/Gharib89/crm/commit/1dc73876c89c839e70807988a0d8331f8cb3219d))


## v1.0.0 (2026-06-07)

### Documentation

- **claude**: CHANGELOG is PSR-owned, don't hand-edit
  ([`68b3101`](https://github.com/Gharib89/crm/commit/68b3101f362455dc7fe29c7b8e8792ba5d649c3d))

### Features

- **release**: Graduate to 1.0.0 with configure-once credentials
  ([#130](https://github.com/Gharib89/crm/pull/130),
  [`7be46b0`](https://github.com/Gharib89/crm/commit/7be46b03d5691fb39c5cdb023ad52da110421922))

### Breaking Changes

- **release**: Secrets can now be persisted (opt-in keyring/plaintext); profile resolution restores
  the session active_profile when no --profile is given. Flips allow_zero_version so PSR cuts
  v1.0.0.


## v0.13.1 (2026-06-06)

### Bug Fixes

- **repl**: Keep --session sticky across REPL command lines
  ([#128](https://github.com/Gharib89/crm/pull/128),
  [`a53577b`](https://github.com/Gharib89/crm/commit/a53577bc051405672e31606e32f9df8afc7b1b8d))


## v0.13.0 (2026-06-06)

### Features

- **solution**: Add 'solution dependencies' uninstall-blocker read
  ([#116](https://github.com/Gharib89/crm/pull/116),
  [`27b401f`](https://github.com/Gharib89/crm/commit/27b401f9949ed6bdc0f81b82189203d8051e4540))

## [0.12.0] — 2026-06-07

### Security
- Profile and session names are now validated as single path components at creation/load, preventing path traversal in on-disk profile/session/cache paths. (#126)

### Fixed
- `crm --profile <missing>` now emits the standard `{ok:false, ...}` error envelope (exit 1) instead of a raw `FileNotFoundError` traceback (#109).
- `async`: `list_async_operations` / `list_all_async_operations` now normalize the `owner_id` GUID filter to canonical form (braced/uppercase/urn inputs were sent to Dataverse verbatim). (#120)

### Added
- `metadata export-spec <logical_name> [--with-views] [--with-relationships] [-o FILE]` —
  project a live entity into the `crm apply -f` desired-state spec (round-trip:
  export-spec → apply re-creates the entity). Pure GETs. Without `-o` the spec is
  emitted under the standard JSON envelope; with `-o` the bare YAML is written
  directly to FILE. The projection is always re-appliable: a string column whose
  live format is `Json`/`RichText` (which `apply` cannot create) is exported
  without `format_name` and re-created as `Text`, and a string/decimal column
  whose deep read lacks the mandatory `max_length`/`precision` (sparse reads) is
  skipped rather than emitted unappliable (#92).
- `solution import` result (real and dry-run) now includes a `managed` field
  (`true` = managed solution, `false` = unmanaged, `null` when undeterminable)
  sniffed from `solution.xml` inside the zip. The sniff is best-effort and never
  blocks the import (#91).

## [0.11.0] — 2026-06-06

**Added**
- `crm scaffold table DISPLAY --column 'DISPLAY:KIND[:opts]' ...` — create an
  entity + N columns in a single publish by building a one-entity in-memory spec
  and running it through the `apply` engine. Column shorthand: `KIND` is one of
  `string`, `memo`, `integer`, `bigint`, `decimal`, `double`, `money`, `boolean`,
  `datetime`, `picklist`, `multiselect`, `lookup`, `image`, `file`; each resource
  is created with `if_exists=skip` (re-running is a no-op); honors global
  `--dry-run` and `--stage-only`; requires a `publisher_prefix` on the active
  profile (#90).
- Append-only JSONL audit journal of every mutating command. On success, each
  mutating CLI verb (entity create/update/upsert/delete/associate/disassociate/
  set-lookup/clear-lookup; all metadata create/update/delete-*; solution create/
  create-publisher/set-version/add-component/remove-component/publish/publish-all/
  import/job-cancel; batch; workflow activate/deactivate/run; action invoke;
  webresource create/update; app create/add-components/build-sitemap/set-sitemap;
  view create; data import; plugin register-assembly/register-step/
  unregister-assembly/unregister-step; security assign-role; async cancel; apply)
  appends one JSON line to
  `${CRM_HOME:-~/.crm}/audit/<session>.jsonl`. Each line carries: `ts` (ISO-8601
  UTC), `profile`, `command`, `target`, `solution`, `staged`, `dry_run`, `ok`, and
  `result_id`. Read/query/get/list/export verbs never write to the journal.
  `--dry-run` previews are journaled with `dry_run: true` so they are never
  mistaken for real changes. The request payload is never stored (#89).
- `crm session audit [--tail N] [--session NAME]` prints the current (or a named)
  session's audit journal; honors `--json` (#89).
- Opt-in, persistent, read-only on-disk cache of entity definitions, per connection
  profile, to speed up repeated one-shot agent invocations. Enable with
  `--cache-metadata` (global flag) or `CRM_CACHE_METADATA=1` (truthy: `1`/`true`/`yes`/`on`).
  Force a one-shot refresh with `--refresh-metadata`. When the cache is active,
  `crm metadata entities` emits `meta.cache` = `"hit"` | `"miss"` | `"refreshed"` in
  both `--json` and human output. Cache-mode caveat: with `--cache-metadata` the
  command returns only the 2-field rows (LogicalName / EntitySetName); the full
  5-field listing is unchanged when the flag is absent. `--custom-only` is
  incompatible with `--cache-metadata` (the cache lacks the custom flag) and errors
  (exit 2). `--top` works (client-side slice). Cache files live at
  `<CRM_HOME or ~/.crm>/cache/<profile-name>/entitydefs.json`. The cache stores
  the `{logical, set_name}` list plus the source `url`, `api_version`, and
  `cached_at` timestamp; a url/api_version mismatch is treated as a miss.
  Invalidation: any successful metadata write (entity/attribute/optionset/relationship
  create/update/delete, and publish-all/publish-xml) deletes the profile's cache
  file so a stale cache cannot outlive a schema change; a ~15-minute TTL backstop
  also forces a refresh. Cache misses and read errors degrade gracefully (fall back to
  a live fetch). Read-only schema only — records and secrets are never cached.
  When launched with `--cache-metadata`, the REPL's entity-name completion is
  served from the same on-disk cache. `crm metadata cache-clear` deletes the active
  profile's cache file; emits `{"cleared": true|false}` (#88).
- `crm entity get` and `crm metadata attribute` gain a repeatable `--expect
  ATTR=VALUE` flag — a field-comparison verify primitive. Each pair is split on
  the FIRST `=` (so a VALUE may itself contain `=`); every pair must match
  `str(record[ATTR]) == VALUE` (AND-gate, a missing key never matches). The first
  mismatch (CLI order) exits 1 with `{ok:false, error:"Expectation failed: …",
  meta:{attr, expected, actual}}` (`actual` is the raw value); all match passes
  through unchanged as `ok:true` (exit 0). For `entity get` the check runs against
  the full record before any `--minimal` projection. A malformed `--expect` (no
  `=`, or empty attr) is a usage error (exit 2) raised before any server call.
  Enables a create→publish→verify loop, e.g. `metadata add-attribute … &&
  solution publish-all && metadata attribute <entity> <attr> --expect
  AttributeType=String` (#86).
- `--minimal` on `crm query odata` / `fetchxml` / `saved` / `user` and
  `crm entity get` strips OData annotation keys (any key containing `@`:
  `@odata.etag`, `*@OData.Community.Display.V1.FormattedValue`,
  `*@Microsoft.Dynamics.CRM.lookuplogicalname`) from each record in `--json`
  output, keeping business fields, `_*_value` lookup GUIDs, and the primary id.
  Shallow prune (top-level record keys only; expanded records under `--expand`
  are untouched), and the `value`-list envelope (`@odata.count` / `@odata.nextLink`
  / `@odata.context`) is preserved. No-op in human/table mode. Raw output remains
  the default (non-breaking) — a token-efficient projection for agents (#85).
- `--retry-on-ambiguous` root flag (env: `CRM_RETRY_ON_AMBIGUOUS`) re-enables
  auto-retry of non-idempotent `POST` creates on transport error / `429` / `503`,
  opting back into the duplicate-create risk (#84).
- `crm solution components <name> --save <path>` writes a normalized component
  inventory (a bare JSON list, each entry `{"componenttype": int, "objectid": str,
  "rootcomponentbehavior": int|null}`) to `<path>`, creating parent dirs as needed.
  Emits `{"saved": "<path>", "count": N}`. `--diff <expected.json>` fetches live
  components and compares them against the saved file; exits non-zero (1) on drift.
  Components are keyed on the tuple `(componenttype, objectid, rootcomponentbehavior)`
  after normalisation — `missing` = in expected but not live, `unexpected` = in live
  but not expected. The two flags are mutually exclusive; bare `components <name>` is
  unchanged. The round-trip `--save` then `--diff` against the same org reports no
  drift (#82).
- `crm metadata picklist` and `crm metadata get-optionset` now emit a flattened
  `meta.options` list (`[{value, label}]`) in `--json` mode, so agents need not
  dig through `Label.UserLocalizedLabel.Label`. The raw `data` is unchanged (no
  contract break). Labels resolve via `UserLocalizedLabel` then `LocalizedLabels`.
  Boolean attributes have no `Options` array (`TrueOption` / `FalseOption`
  instead), so `meta.options` is empty for them — read those raw fields directly (#76).
- `crm security` command group: list and assign Dynamics 365 security roles.
  `list-roles` lists all security roles (optionally filtered to a business unit
  via `--business-unit GUID`). `list-user-roles USER_ID` and
  `list-team-roles TEAM_ID` return the roles currently assigned to a system user
  or team (both positional args are GUIDs). `assign-role ROLE_ID` assigns a
  security role to a user (`--to-user GUID`) or a team (`--to-team GUID`) —
  exactly one target flag is required. Assignment is cumulative and not cleanly
  reversible, so the command is gated by an interactive confirmation prompt
  (bypass with `--yes`) and the destructive-op PreToolUse hook. Standard
  admin-header options (`--as-user`, `--as-user-object-id`,
  `--suppress-dup-detection`, `--bypass-plugins`) are available on `assign-role`
  (#83).
- `crm metadata dependencies <target>` is a new read-only command that returns
  `can_delete` (bool) plus a `blockers[]` list for any metadata component. `--kind`
  selects the component type (`entity` / `attribute` / `optionset` / `relationship`;
  default `entity`); attribute targets use dotted notation (`entity.attribute`).
  `--for delete` (default) calls `RetrieveDependenciesForDelete` and lists what
  would block deletion; `--for dependents` calls `RetrieveDependentComponents` and
  lists what currently depends on the target (#81).
- `--check-dependencies` flag (default off) on `metadata delete-entity`,
  `delete-attribute`, `delete-relationship`, and `delete-optionset`: folds
  `can_delete` and `blockers[]` into the result via a pre-delete
  `RetrieveDependenciesForDelete` call. Pair with `--dry-run` for a non-destructive
  dependency preview without issuing the DELETE (#81).

**Changed**
- Extracted the destructive-verb classification (`DESTRUCTIVE`, `ROLE_VERBS`,
  `is_destructive()`) into a new dependency-free `crm/core/destructive.py`. The
  PreToolUse destructive-op gate (`.claude/hooks/destructive_op_gate.py`) keeps
  its standalone stdlib copy so it stays import-free and offline on every Bash
  call; a new `crm/tests/test_destructive_sync.py` asserts the two copies stay
  aligned (#87).
- Non-idempotent `POST` record-creates (and actions) are no longer auto-retried on
  transport error / `429` / `503` by default — a lost response may have already
  committed the record, so a blind re-send risks a duplicate (#84). Idempotent verbs
  (`GET`/`PUT`/`PATCH`/`DELETE`) are unchanged, and `$batch` keeps its own independent
  retry loop. Pass `--retry-on-ambiguous` (or set `CRM_RETRY_ON_AMBIGUOUS`) to restore
  the old behavior when the re-send risk is acceptable.

**Fixed**
- `crm metadata delete-entity`, `delete-attribute`, `delete-relationship`, and
  `delete-optionset` under `--dry-run` now return
  `{"_dry_run": true, "would_delete": true, ...}` instead of falsely reporting
  `{"deleted": true, ...}` (#81).
- `crm metadata picklist` (human/table mode) now resolves option labels via the
  full `UserLocalizedLabel` → `LocalizedLabels` fallback, matching `--json`
  `meta.options`. Previously the table read `UserLocalizedLabel` only, so an
  option whose label is carried solely via `LocalizedLabels` rendered blank (#76).

## [0.10.0] — 2026-06-05

**Added**
- `crm plugin` command group: register and manage Dynamics 365 plug-in assemblies
  and processing steps via the `pluginassemblies` / `plugintypes` /
  `sdkmessageprocessingsteps` Web API entity sets.
  `register-assembly PATH` uploads a `.dll` as a plug-in assembly (base64-encoded
  into `content`); `--update` re-uploads the binary of an existing assembly by name
  without touching its identity metadata. `list-types` lists platform-generated
  plug-in types (`typename`, `friendlyname`, `plugintypeid`), optionally filtered
  by `--assembly NAME`. `register-step` registers an `sdkmessageprocessingstep`
  bound to a message (`--message Create/Update/…`) and a fully qualified type
  (`--plugin-type`); stage (`prevalidation`/`preoperation`/`postoperation`) and
  mode (`sync`/`async`) are configurable — async forces `postoperation` (other
  combinations are rejected). The step name is auto-derived as
  `<typename>: <message> of <entity>` (pass `--name` when the derived string would
  exceed 256 chars). `unregister-assembly ASSEMBLY` cascades — it deletes dependent
  steps first, then the assembly. `unregister-step STEP` deletes a step by name or
  GUID; an ambiguous name errors. `--solution` sends `MSCRM.SolutionUniqueName` on
  the writes. `--dry-run` skips all writes (resolution GETs still fire). `--json`
  mode returns the standard `{ok, data, meta}` envelope (#80).
- `crm app build-sitemap <SITEMAP_NAME>` builds a valid SiteMapXml from
  structured input and creates the sitemap. Three repeatable options describe the
  tree: `--area 'id[:Title]'` (at least one required), `--group 'areaId/groupId[:Title]'`
  (nested under an area), and `--subarea 'areaId/groupId:entity=<logical>[:Title]'`,
  where a SubArea binds a table via the SiteMapXml `Entity=` attribute (Title
  optional — omit it and the platform derives the label from the entity). SubArea
  Ids are auto-allocated from the entity logical name to stay unique across the
  document, and every attribute value is XML-escaped; Area/Group Ids and the
  references between them are validated, so broken references or duplicate Ids
  fail with an error. After building the XML it delegates to the `set-sitemap`
  path so the POST body is byte-identical, then optionally publishes. `--unique-name`
  sets `sitemapnameunique` to auto-associate the sitemap with that app (same as
  `set-sitemap`); `--publish/--no-publish` (default: publish) runs PublishAllXml
  after creation. `crm --dry-run app build-sitemap ...` prints the generated
  SiteMapXml and issues no POST. Complements `set-sitemap`, which uploads a
  pre-built XML file (#79).
- `crm webresource create` / `update` / `get` / `list` manage web resources
  (`webresourceset`). `create` base64-encodes the `--file` bytes into the
  `content` column and infers the `webresourcetype` from the file extension
  (`.html`=1, `.css`=2, `.js`=3, `.xml`=4, `.png`=5, `.jpg`=6, `.gif`=7,
  `.xap`=8, `.xsl`=9, `.ico`=10, `.svg`=11, `.resx`=12 — the real D365
  `webresource_webresourcetype` option set, so CSS=2 and 8 is Silverlight, not
  the other way around); `--type <int>` overrides inference and an unknown
  extension without it is rejected. `--display-name` defaults to the name.
  `update <name>` resolves the resource by name and issues a plain PATCH of only
  the sent fields (content from `--file` and/or `--display-name`; at least one
  required) — not retrieve-merge-write. Both honor `--solution` (sent as
  `MSCRM.SolutionUniqueName`) and publish after the write (`--no-publish` /
  `--stage-only` suppress it). `list --custom-only` keeps unmanaged resources;
  `get <name>` prints a record (#78).
- `crm app create --icon-webresource <name|guid>` sets the app icon to a web
  resource: a GUID is used directly, a name is resolved to its id, and omitting
  the flag keeps the platform default icon (#78).
- `crm data import <ENTITY_SET> <INPUT_FILE>` bulk-imports records via the
  Dataverse `$batch` endpoint — the only on-prem bulk mechanism (`CreateMultiple`
  / `UpsertMultiple` are cloud-only). Supports JSONL and CSV input (format
  inferred from the file suffix; override with `--format`). Two modes:
  `--mode create` (POST, default) and `--mode upsert` (PATCH by GUID via
  `--id-column`). Records are sent in chunks of `--chunk-size` (default 100);
  each chunk is a transactional changeset (atomic, all-or-nothing) by default.
  `--no-transaction` sends each operation as a top-level batch operation instead.
  `--continue-on-error` sends `Prefer: odata.continue-on-error` to skip past
  individual failures — it requires `--no-transaction` (a changeset is itself
  all-or-nothing; combining the two is rejected with a usage error). CSV values
  are coerced best-effort (empty→null, `true`/`false`→bool, integers, floats);
  non-finite tokens (`NaN`/`inf`) and integer-looking strings (`"007"`) are not
  preserved — use JSONL for IDs, postal codes, and lookup binds. Dry-run via the
  global `crm --dry-run data import ...` produces zero writes; the summary carries
  `dry_run: true`. Output: `{imported, failed, chunks, entity_set, mode, dry_run,
  format}`; `failed > 0` surfaces a `meta.warnings` advisory; exit code is 0 on
  partial failure, consistent with `crm batch` (#75).
- `crm connection doctor` (also exposed as the top-level alias `crm doctor`)
  runs a live, ordered connection probe and renders a five-line checklist:
  `dns_tcp`, `tls`, `version` (the configured `api_version`), `auth`, and an
  informational `rate_limit`. Each layer's failure is classified distinctly
  (DNS vs TCP vs TLS vs wrong api_version vs 401/403) with an actionable hint.
  It is a read-only diagnostic — it never negotiates or mutates the profile, and
  the raw GETs run regardless of `--dry-run`. `--json` emits
  `{ok, data:{checks:[{check,ok,detail,hint}]}}`; overall `ok` (and the exit
  code) is the AND of the four diagnostic checks, `rate_limit` never affects it
  (#74).
- `crm solution extract` and `crm solution pack` bridge the CoreTools
  `SolutionPackager.exe` to turn an exported solution zip into a source-controllable
  folder tree and back (`git diff` on the extracted tree _is_ the solution diff).
  These are **offline** local-file transforms: no connection, profile, or backend
  is required. `--package-type` selects `Unmanaged` (default) / `Managed` / `Both`;
  the executable is resolved via `--solutionpackager-path` → `CRM_SOLUTIONPACKAGER`
  env → `PATH`, and an absent binary fails with an actionable error naming the
  `Microsoft.CrmSdk.CoreTools` NuGet package (no bundling or auto-download). The
  subprocess honors `--timeout` and the emitted envelope carries
  `{action, exit_code, folder, zipfile, stdout_tail}`; a non-zero SolutionPackager
  exit fails the command (#73).
- `crm entity create` and `crm entity update` accept an opt-in `--validate` flag
  that field-name-checks the payload before the write. It runs 1-3 read-only
  metadata GETs (resolve entity-set → logical name, the entity's attribute names,
  and the ManyToOne navigation-property names), then flags any payload key absent
  from the union with a `did_you_mean` suggestion. `<nav>@odata.bind` deep-link
  keys validate against the nav-name union, so a bound lookup is not a false
  positive. On a miss the write is blocked with
  `{ok:false, meta:{unknown_fields, did_you_mean}}`. Composable with `--dry-run`
  (the validation GETs run for real even under dry-run). Scope is field-NAME only;
  option-set values are not checked (#72).
- `crm solution add-component` and `crm solution remove-component` add or remove
  an existing component to/from an unmanaged solution via the `AddSolutionComponent`
  / `RemoveSolutionComponent` Web API actions. `--type` accepts a `componenttype`
  integer or a friendly name (`entity`, `attribute`, `relationship`, `optionset`,
  `webresource`, … — names are case- and separator-insensitive; pass a raw int for
  any type not in the map). Both pre-flight `solution_info` and refuse a managed
  target client-side. `add-component` is non-destructive and supports
  `--no-add-required` (`AddRequiredComponents: false`) and `--no-subcomponents`
  (`DoNotIncludeSubcomponents: true`). `remove-component` is gated as a destructive
  operation: it prompts for confirmation (aborting cleanly in a non-TTY context
  unless `--yes`), and the verb-name PreToolUse hook blocks it without `--yes` (#71).
- `crm solution import` now parses the import job's `data` column into a
  solution-level `result` (`success`/`warning`/`failure`) plus a `components`
  list (`{name, type, result, errorcode?, errortext?}` per imported component).
  Any non-success component adds a `meta.warnings` note, so a partial failure
  under an overall-succeeded async op (`status: succeeded`) is no longer masked.
  `crm solution import-result <import_job_id>` re-fetches a completed job and
  runs the same parser to verify a prior import without re-importing. Both accept
  `--formatted` to also attach the Excel-format `RetrieveFormattedImportJobResults`
  report verbatim under `formatted_results` (opt-in, a separate round-trip) (#70).
- `crm metadata delete-attribute <entity> <attribute>` and
  `crm metadata delete-relationship <schema-name>` delete a custom column or a
  custom relationship (1:N or N:N). Both pre-flight against the metadata to refuse
  managed and non-custom targets client-side; `delete-attribute` additionally
  refuses primary (id/name) and sub-attribute (`AttributeOf`-set) columns. Each
  honors `--solution` (sent as `MSCRM.SolutionUniqueName`) and is gated as a
  destructive operation: each prompts for confirmation, aborting cleanly in a
  non-TTY context unless `--yes` is passed, and the verb-name PreToolUse hook
  blocks them without `--yes`. Remaining-dependency conflicts are left to the
  server's 4xx (#69).
- `crm metadata describe <entity>` returns a one-shot, read-only write-readiness
  brief: the entity set name, primary id/name, and every writable attribute with
  its required level. Lookups carry `bind_key` (`<Nav>@odata.bind`, self-derived
  from `ManyToOne` relationship metadata) plus `targets[]` with both the logical
  name and the `EntitySetName` so the bind VALUE is usable; picklist / state /
  status attributes carry inline `{value, label}` options, and a picklist bound to
  a global option set also carries its `global_optionset_id` GUID (which on-prem
  9.1 needs to bind on create). Built from pure GETs, gated so only the attribute
  kinds an entity actually uses cost a round-trip (#68).
- `crm solution import` is now gated as a destructive operation: an overwrite
  import (the default) clobbers unmanaged customizations in the target org, so it
  prompts for confirmation and, in a non-TTY context, aborts cleanly (exit 1;
  under `--json` the body is the standard `{"ok": false, "error": "aborted by
  user"}` envelope, otherwise a human-formatted error) unless `--yes` is passed.
  The PreToolUse destructive-op gate also blocks any `crm solution import` without
  `--yes` (verb-only, so a `--no-overwrite` import is gated too — any import
  mutates the org). Default import semantics are unchanged (#67).
- `crm solution set-version <unique_name>` updates an unmanaged solution's
  `version` / `friendlyname` / `description` in place. At least one field is
  required and `--version` is validated as 4-part dotted numeric before any HTTP;
  managed solutions and patches are rejected client-side (the server returns
  `CannotUpdateSolutionPatch` for a patch). Delegates to the shared record-update
  path, so `If-Match:*` and `--dry-run` are reused with no new HTTP path (#66).
- Non-interactive REPL guard: bare `crm` (no subcommand) now fails fast with
  exit 2 and a usage message pointing at `crm --help` whenever the caller is
  non-interactive — under `--json`, with `CRM_NO_REPL` set (`1`/`true`/`yes`/`on`),
  or when stdin is not a TTY (piped/redirected, as agents and CI invoke it). Under
  `--json` the message is the standard `{ok:false,error}` envelope; otherwise it
  goes to stderr. An interactive human and explicit `crm repl` still launch the
  REPL. A proactive isatty probe so an agent invocation never hangs (#65).
- Structured warnings channel: the JSON envelope now carries a `meta.warnings`
  array — the single place to scan for advisories (staged-but-unpublished,
  created-but-read-back-failed, partial-optionset). `*_lookup_error` read-back
  keys are mirrored into it (and left in `data` for back-compat), and a
  non-transactional optionset update that fails mid-stage surfaces
  `meta.completed_steps` / `meta.failed_stage` on the error envelope so a partial
  mutation is observable. Every other error site is unchanged (#64).

**Changed**
- **Breaking (envelope):** the singular `meta.warning` scalar is replaced by the
  `meta.warnings` array, so multiple advisories no longer clobber each other (#64).

**Fixed**
- `crm metadata update-optionset --dry-run` previously returned `{"updated": true, ...}`,
  incorrectly signalling a completed write. Under dry-run it now returns
  `{"_dry_run": true, "name": ..., "diff": {...}, "actions": [...]}` (#77).
  The `diff` classifies each pending change as `inserts` / `updates` (with
  `old_label` / `new_label` looked up from the live option set) / `deletes` (with
  `old_label`) / `reorder` (`{old, new}` value lists). The live GET fires for real
  to build the diff; no POSTs are issued.

## [0.9.0] — 2026-06-04

**Added**
- `crm describe [GROUP]`: machine-readable command/option/choice discovery. Walks
  the live Click tree (no live D365 connection, no mkdocs-click dependency) and in
  `--json` mode emits `{ok, data:{root_options, commands:[{name, path, help,
  is_group, args, params}]}}`. Each option carries `name, opts, secondary_opts,
  type, required, is_flag, multiple, choices, default, envvar` (`secondary_opts`
  holds the off-form of a flag-pair, e.g. `--no-publish`); `Choice` enums (ownership, the 14
  attribute kinds, `if-exists`, cascade behaviors, …) are surfaced verbatim. Root
  sticky globals (`--json`, `--dry-run`, `--profile`, `--auth-scheme`,
  `--log-level`, `--stage-only`, `--session`, …) are listed under `root_options`.
  The interactive `repl` leaf is excluded. `describe <group>` scopes to one
  subtree, importing just that module (a lazy win over the full walk) (#63).
- Agent-readable docs surface: the docs site now publishes `llms.txt` (curated
  index, per [llmstxt.org](https://llmstxt.org/)) and `llms-full.txt` (every page
  concatenated into one fetch) at the site root, generated at build time by the
  `mkdocs-llmstxt` plugin from the existing `docs/` tree. Any agent with web
  access — not just skill-aware harnesses loading `crm/skills/SKILL.md` — can pull
  the full CLI reference and how-tos from `<site>/llms-full.txt`. Adds a docs-only
  dependency on `mkdocs-llmstxt`.
- `crm apply -f spec.yaml`: declarative desired-state from a single YAML/JSON
  spec. Orchestrates the existing metadata cores in dependency order (publisher →
  solution → entities → option sets → attributes → relationships → views), each
  with `if_exists=skip`, and runs `PublishAllXml` once at the end, so re-applying
  an unchanged spec is a no-op. Emits `{ok, data:{applied, skipped, planned,
  failed}, meta:{staged}}`. Honors `--dry-run` (greenfield specs report
  dependents as planned-create instead of erroring) and `--stage-only` (create
  without publishing). Metadata POSTs are non-transactional, so a failure
  aborts-and-reports, leaving staged-but-unpublished residue. The spec is
  validated up front. Adds a runtime dependency on PyYAML (#60).
- Machine-readable error taxonomy: in `--json` mode the error envelope now carries
  `meta.category` (a closed enum: `not_found`, `auth_failed`, `forbidden`,
  `concurrency_conflict`, `duplicate_detected`, `validation`, `throttled`,
  `server_error`, `transport_error`) and `meta.retryable`, alongside the existing
  `meta.status` / `meta.code`. Classification is status-first, with two D365 error
  codes (`0x80040217` → `not_found`, `0x80040237` → `duplicate_detected`) honored
  regardless of status; `retryable` is true only for the transient classes. The
  backend auto-retries the `transport_error` / `throttled` (429) / `server_error`
  (5xx) classes, so for those `retryable` is a post-exhaustion hint;
  `concurrency_conflict` (412) is not auto-retried — the caller refetches a fresh
  ETag and retries. The status-less transport path now carries a `transport_error`
  signal, and the fragile `MissingPrivilege` message-substring synthesis is
  subsumed (403 → `forbidden`) (#62).
- Canonical `meta.dry_run` signal: in `--json` mode every dry-run invocation now
  carries `meta.dry_run: true` in the envelope. It is keyed off the invocation-level
  `--dry-run` flag (not by sniffing the data for the `_dry_run` sentinel), so
  list-shaped batch previews and poll previews are covered uniformly and forced-real
  existence-probe GETs do not false-positive. Existing `meta` keys (e.g. `staged`)
  are preserved; the in-data `_dry_run` sentinel is retained for back-compat (#61).

**Changed**
- Bundled agent skill (`crm/skills/SKILL.md`) is now fully standalone — it reads
  correctly once `crm skill install` drops it into a harness skill dir, with no
  references to files that don't ship alongside it. Install section shows the
  per-host one-liners (`install.ps1` / `install.sh`) instead of `pip install -e .`;
  removed repo-only pointers (`D365.md`, `crm/tests/TEST.md`, `README.md`,
  `docs/adr/…`, `docs/how-to/apply.md`, the `.claude/hooks` gate) in favor of
  in-CLI discovery (`crm describe`, `crm <group> --help`); broadened the
  frontmatter description to cover both on-prem (NTLM) and Dataverse online (OAuth).
- Docs examples and test fixtures now use a neutral `contoso` org/publisher prefix
  (`contoso_`, host `internalcrm.contoso.local`) instead of an internal org name,
  so the published docs and shipped `SKILL.md` carry no environment-specific names.

## [0.8.0] — 2026-06-04

**Added**
- Installer SHA-256 integrity verification: `install.sh` / `install.ps1` verify the
  downloaded archive against a published `SHA256SUMS` (uploaded per release to
  `<tag>/` and `latest/` in R2) before extracting, and abort on a mismatch or if it
  can't be fetched. `CRM_SHA256` / `$env:CRM_SHA256` pins a hash out-of-band (#46).
- Cloud impersonation by Entra ID object id via the `CallerObjectId` header:
  new `--as-user-object-id <guid>` flag (alongside `--as-user`) and
  `CRM_AS_USER_OBJECT_ID` env default, on every command that already carries
  `--as-user`. Header selection is by which input you supply, independent of
  `auth_scheme`; `--as-user` (`MSCRMCallerID`) and `--as-user-object-id`
  (`CallerObjectId`) are mutually exclusive per request (#54).
- CHANGELOG is now published on the docs site at `/changelog/`, rendered
  from this file via `mkdocs-include-markdown-plugin`.

## 0.7.0 — Fast startup + R2 install

**Performance**
- CLI subcommands and the D365 backend stack now load lazily: `crm --version` and
  direct command invocations no longer import every command module (and their
  requests/NTLM/prompt_toolkit dependencies), cutting cold startup substantially.
  `crm --help` still loads all modules (accepted trade-off).

**Changed**
- PyInstaller builds switched from `--onefile` to `--onedir` (`dist/crm/`),
  eliminating per-launch self-extraction overhead.
- Install is now a one-line script served from a public Cloudflare R2 bucket
  (`irm …/install.ps1 | iex` on Windows, `curl …/install.sh | sh` on Linux),
  replacing the private-repo GitHub release URL that 404'd for users.

**Added**
- `scripts/install.ps1` (Windows) and `scripts/install.sh` (Linux): download the
  prebuilt onedir bundle from R2, install to a user dir, wire up PATH / a symlink,
  and support uninstall.

## 0.6.0 — Spec E: DX Polish

**Refactor**
- Split `crm/cli.py` (2098 lines) into focused modules under `crm/commands/`
  (one Click group per file). Pure refactor — zero behavior change.

**Added**
- `--log-level debug|info|warning|error` + `--log-format text|json-line` on
  the root CLI group (env: `CRM_LOG_LEVEL`, `CRM_LOG_FORMAT`).
- `--verbose` flag (alias for `--log-level debug`).
- `--auth-scheme ntlm|kerberos|negotiate` on the root CLI group
  (env: `CRM_AUTH_SCHEME`). Kerberos/Negotiate via `requests_negotiate_sspi`
  (install with `pip install crm[kerberos]`).
- `crm init` command: `--template` writes `.env.example`; no args runs an
  interactive profile wizard.
- `query count <entity>` — calls `RetrieveTotalRecordCount`.
- `metadata list-actions` — parses `$metadata` and lists OData actions.
- `metadata list-functions` — parses `$metadata` and lists OData functions.
- REPL tab completion for entity-name argument slots, backed by a lazy
  in-memory `MetadataCache`.

**Changed**
- `ConnectionProfile` gains an `auth_scheme` field (default `"ntlm"`,
  backward compatible).
- `crm/utils/repl_skin.py::create_prompt_session` accepts an optional
  `completer` argument.

## [0.5.0] — 2026-05-25

### Added

- `metadata add-attribute` — add columns to existing entities. Supports 14
  attribute kinds: string, memo, integer, bigint, decimal, double, money,
  boolean, datetime, picklist, multiselect, lookup, image, file.
- `metadata create-one-to-many` + `metadata create-many-to-many` — create
  1:N and N:N relationships via the dedicated Dataverse actions.
- Global option set CRUD: `metadata list-optionsets`, `get-optionset`,
  `create-optionset`, `update-optionset`, `delete-optionset`. `update`
  is granular: `--insert-option` / `--update-option` / `--delete-option`
  / `--reorder` flags map to the matching bound actions.
- `metadata delete-entity` — drop a custom table, guarded by interactive
  confirm + `--yes` skip + client-side `IsCustomEntity` + `IsManaged`
  pre-flight check.

All new write verbs accept `--solution <uniquename>` (header
`MSCRM.SolutionUniqueName`) and `--publish/--no-publish` (default ON),
matching `metadata create-entity`. Delete verbs skip publish.

## [0.4.0] — 2026-05-25

This release lands Spec C from the post-code-review roadmap: `$batch`
support, on-prem-correct impersonation via `MSCRMCallerID`, two admin
headers for write paths, an `asyncoperations` browse surface, and
explicit optimistic concurrency via `If-Match`. See
`docs/superpowers/specs/2026-05-24-spec-c-throughput-admin-design.md`
for the full design.

### Added

- `D365Backend.batch(operations, *, transactional=True, continue_on_error=False, timeout=None)` — execute a list of operations via POST `$batch`. Consecutive writes are auto-grouped into one changeset; GETs go as top-level operations.
- `crm batch <file.json>` CLI command with `--no-transaction`, `--continue-on-error`, `--output`, `--timeout` flags.
- Backend typed kwargs on every verb: `caller_id`, `suppress_duplicate_detection`, `bypass_custom_plugin_execution`, `etag`. Env defaults: `CRM_AS_USER`, `CRM_SUPPRESS_DUP`, `CRM_BYPASS_PLUGINS`.
- Per-command CLI flags on every write/action verb: `--as-user <guid>`, `--suppress-dup-detection`, `--bypass-plugins`. `--if-match <etag>` on `entity update` and `entity delete`.
- `crm async list/get/cancel` plus `crm solution job-status / job-cancel` aliases.
- New TypedDicts: `BatchOperation`, `BatchResult`, `AsyncOperationRow`.

### Changed

- HTTP `412` responses now map to `D365Error(code="PreconditionFailed")`.
- HTTP `403` responses whose body references `prvBypassCustomPluginExecution` map to `D365Error(code="MissingPrivilege")`.

### Deferred

- `CreateMultiple` / `UpdateMultiple` / `UpsertMultiple` — Dataverse cloud only; not present on Contoso 9.1.x on-prem.
- `CallerObjectId` impersonation header — requires Microsoft Entra ID; on-prem AD users use `MSCRMCallerID`.
- Server-side `$batch` size limits (typical Dataverse: 100 changesets per batch; 1000 ops per changeset) are not enforced client-side; the server's `MaxBatchSize` / `MaxChangesetSize` error surfaces verbatim.

### Notes for callers

- `POST $batch` is retried only on `429` and `503` (Spec B conservative-POST policy). A retried batch re-sends the assembled body verbatim — idempotency is the caller's responsibility.

## [0.3.0] — 2026-05-24

This release lands Spec B from the post-code-review roadmap: a retry
layer on every HTTP call plus a switch to the asynchronous variants of
`ImportSolution` and `ExportSolution`. See
`docs/superpowers/specs/2026-05-24-spec-b-resilience-design.md` for the
full design.

### Breaking

- **`crm.core.solution.import_solution` return shape changes.** Now
  returns `{import_job_id, async_operation_id, status, progress,
  started_on, completed_on, duration_ms}`. Any caller reading the old
  ImportSolution response keys (`ImportJobKey`, etc.) must switch.
- **`crm.core.solution.export_solution` return shape gains keys.**
  New fields: `async_operation_id`, `export_job_id`, `duration_ms`. The
  existing `output`, `bytes`, `managed`, `solution` keys are preserved.
- **Both functions can now block for up to `CRM_ASYNC_TIMEOUT` seconds
  (default 1800).** The sync versions blocked for up to
  `profile.timeout` seconds per HTTP call (default 120) with no
  client-side polling.

### Added

- `D365Backend.request` now retries on `429`, idempotent `5xx`
  (`502`/`503`/`504` on `GET`/`PUT`/`PATCH`/`DELETE`; `503` only on
  `POST`), and retryable transport errors (`ConnectionError`,
  `Timeout`, `ChunkedEncodingError`). Honors `Retry-After`; falls back
  to capped exponential backoff with full jitter.
- `D365Backend.poll_async_operation(async_operation_id, *, timeout,
  import_job_id, on_progress)` — blocks until an
  `asyncoperations(<id>)` row reaches `statecode=3`. Raises
  `D365Error` on failure (`statuscode=31`), cancellation (`32`), or
  timeout.
- `ConnectionProfile` gains seven new fields: `retry_max`,
  `retry_base_delay`, `retry_max_delay`, `retry_jitter`,
  `async_poll_initial`, `async_poll_max`, `async_timeout`.
- Env overrides: `CRM_RETRY_MAX`, `CRM_RETRY_BASE_DELAY`,
  `CRM_RETRY_MAX_DELAY`, `CRM_RETRY_JITTER`, `CRM_ASYNC_TIMEOUT`,
  `CRM_NO_RETRY`. Env wins over profile.
- New CLI flags on `crm solution export` and `crm solution import`:
  `--timeout N` (override `async_timeout` for this call), `--no-retry`
  (set `CRM_NO_RETRY=1` for this call). `crm solution import` also
  gets `--quiet` / `-q` to suppress per-tick progress lines.
- `x-ms-ratelimit-*` headers are logged to stderr on every retried 429,
  and on every response under `CRM_VERBOSE=1`.

### Changed

- `crm solution import` and `crm solution export` now block until the
  async operation reports completion, emitting per-tick progress to
  stderr (import only; suppress with `--quiet`).

[0.4.0]: https://github.com/Gharib89/crm/releases/tag/v0.4.0
[0.3.0]: https://github.com/Gharib89/crm/releases/tag/v0.3.0

## [0.2.0] — 2026-05-24

This release lands Spec A from the post-code-review roadmap: nine correctness
fixes plus pyright strict (zone-scoped) across `crm/core/*` and
`crm/utils/d365_backend.py`. See
`docs/superpowers/specs/2026-05-24-spec-a-correctness-pyright-design.md` for
the full design.

### Breaking

- **Error envelope `meta.status` and `meta.code` now emit JSON `null`** when
  absent, instead of the literal string `"n/a"`. Scripts that string-match
  `"n/a"` must switch to a null check. (§3.5)

### Added

- `--export-setting <name>` flag on `crm solution export`, repeatable.
  Accepted names: `autonumbering`, `calendar`, `customizations`,
  `email-tracking`, `general`, `isv-config`, `marketing`, `outlook-sync`,
  `relationship-roles`, `sales`. (§3.6)
- `crm/utils/d365_types.py` — `TypedDict` shapes for Web API responses.
- `pyright` (>=1.1.380) as a dev dependency and a CI step in
  `.github/workflows/build.yml`. Strict mode on `crm/core/*` +
  `crm/utils/d365_backend.py`; basic mode (via file-level `# pyright: basic`
  pragma) on `crm/cli.py`, `crm/utils/repl_skin.py`, and `crm/tests/*`.

### Changed

- `metadata create-entity` now reads `EntitySetName` back from the server
  instead of guessing it via English pluralisation. Adds one round-trip per
  create call. On read-back failure the entity is still reported as created,
  with `entity_set_name: null` and a diagnostic `entity_set_lookup_error`
  field. (§3.3)
- REPL keeps a single `D365Backend` per session instead of rebuilding on
  every command. Invalidated by `connection connect` / `connection
  disconnect`. (§3.7)
- `$count` queries parse `text/plain` directly in one HTTP call on the
  happy path. Falls back to `?$count=true` if the body is missing or
  non-numeric. (§3.9)
- `fetchxml_query` passes the FetchXML via `params=` instead of manual URL
  concatenation. No on-wire change. (§3.4)

### Fixed

- `entity create` no longer sends the non-spec `If-None-Match: null` header
  on POST. (§3.1)
- `data export` CSV no longer leaks `_value` lookup columns and `@odata.*`
  annotations into headers — `_ordered_keys` boolean precedence bug. (§3.2)
- `.env` value parser is now pair-aware: `KEY="foo's bar"` resolves to
  `foo's bar`, not `foos bar`. (§3.8)

[0.2.0]: https://github.com/Gharib89/crm/releases/tag/v0.2.0
