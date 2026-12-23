# CHANGELOG

Every entry here is written by the release run on main, which grades the bump
from the squash subject's Conventional-Commit type and cuts one entry per
released version. See
[docs/adr/0003-version-and-changelog-cut-on-merge.md](https://github.com/Gharib89/skills/blob/main/docs/adr/0003-version-and-changelog-cut-on-merge.md).

<!-- version list -->

## v0.55.0 (2026-12-23)

### Features

- **setup-skills**: The Claude reviewer templates run Opus 5.6
  ([#1728](https://github.com/Gharib89/skills/pull/1728),
  [`1639b8c`](https://github.com/Gharib89/skills/commit/1639b8c8f9710d09bf1c07e87c1982152760016e))


## v0.54.0 (2026-12-23)

### Features

- **setup-skills**: The local gate reports a skipped check as skipped and can leave checks to CI
  ([#1724](https://github.com/Gharib89/skills/pull/1724),
  [`18d5767`](https://github.com/Gharib89/skills/commit/18d57675f56116917ba2d2985f8a6cfe3cf30863))


## v0.53.0 (2026-12-22)

### Features

- **ship-run**: A cloud fire skips issues it cannot verify, by a profile Skip label
  ([#1708](https://github.com/Gharib89/skills/pull/1708),
  [`59cc917`](https://github.com/Gharib89/skills/commit/59cc9178fd9b8d6bc5685a47f2ee68bf84455294))


## v0.52.0 (2026-12-22)

### Features

- **ship-run**: Move code-review, setup-matt-pocock-skills and wayfinder to 6634aff
  ([#1684](https://github.com/Gharib89/skills/pull/1684),
  [`a912578`](https://github.com/Gharib89/skills/commit/a912578868c6e8533cc50fb642e56b23e2f51e9e))


## v0.51.0 (2026-12-13)

### Features

- **ship-run**: Move tdd, setup-matt-pocock-skills and wayfinder to 7dd7987
  ([#1645](https://github.com/Gharib89/skills/pull/1645),
  [`ef42a70`](https://github.com/Gharib89/skills/commit/ef42a7040cf916ef27aebe215bc2d0bff901487d))


## v0.50.0 (2026-12-10)

### Features

- **ship-run**: Lead ## Screenshots with the screenshot baselines a PR changed
  ([#1632](https://github.com/Gharib89/skills/pull/1632),
  [`bee1906`](https://github.com/Gharib89/skills/commit/bee190631889c189432ed268be5a1481db6239ae))


## v0.49.0 (2026-12-09)

### Features

- **ship-run**: Accept nested Disposable directories and refuse bad patterns at preflight
  ([#1627](https://github.com/Gharib89/skills/pull/1627),
  [`82760c0`](https://github.com/Gharib89/skills/commit/82760c024e9d1a2ebc78c0fb894b665000a3af5d))


## v0.48.0 (2026-12-09)

### Features

- **ship-run**: Show a Verification's screenshots in the PR body
  ([#1623](https://github.com/Gharib89/skills/pull/1623),
  [`e30d9ac`](https://github.com/Gharib89/skills/commit/e30d9ac46e2af6620ee9b7ce056177f5894621b9))


## v0.47.0 (2026-12-09)

### Features

- **ship-run**: Parallel audits use an isolation recipe or a lock per shared resource
  ([#1622](https://github.com/Gharib89/skills/pull/1622),
  [`a1cc5ae`](https://github.com/Gharib89/skills/commit/a1cc5ae5206edce2b72d483d9bdfc06288c02d0d))


## v0.46.0 (2026-12-09)

### Features

- **setup-skills**: Pin zizmor 1.33.1 and suppress its dangerous-triggers finding on the review
  workflow ([#1621](https://github.com/Gharib89/skills/pull/1621),
  [`050dc14`](https://github.com/Gharib89/skills/commit/050dc14faa52bb51941bd834387abe059555fab7))


## v0.45.0 (2026-12-09)

### Features

- **ship-run**: The audit ledger, a Teardown line on Verification entries, and cleanup that reads
  them ([#1618](https://github.com/Gharib89/skills/pull/1618),
  [`358e98a`](https://github.com/Gharib89/skills/commit/358e98ae852726b637895e31c32082c5fa2a9382))


## v0.44.0 (2026-12-08)

### Features

- **setup-harness**: --local installs a go install tool from its checksummed release on a host
  without Go ([#1606](https://github.com/Gharib89/skills/pull/1606),
  [`6a94826`](https://github.com/Gharib89/skills/commit/6a948265e4a4faba297f29f190cd44d7c3fbb839))


## v0.43.0 (2026-12-08)

### Features

- **ship-run**: Preflight drops a fallback reviewer the running account cannot use
  ([#1591](https://github.com/Gharib89/skills/pull/1591),
  [`b1035de`](https://github.com/Gharib89/skills/commit/b1035de056567650c7d92daf8cf2522be4a63f3f))


## v0.42.1 (2026-12-07)

### Bug Fixes

- **ship-run**: Mechanics run on Windows and macOS Bash 3.2
  ([#1590](https://github.com/Gharib89/skills/pull/1590),
  [`a854813`](https://github.com/Gharib89/skills/commit/a854813d88d11f963cc0623c1d3d90bf9ce23726))


## v0.42.0 (2026-12-06)

### Features

- **setup-harness**: Wire the detected secrets scanner as a staged-changes commit hook
  ([#1568](https://github.com/Gharib89/skills/pull/1568),
  [`33e7b65`](https://github.com/Gharib89/skills/commit/33e7b65d2ea519a2ffded2c6c5e67a3289146bfb))


## v0.41.0 (2026-12-05)

### Features

- **ship-run**: A run admits the super agent's merge-gate ruling where its profile names it
  ([#1564](https://github.com/Gharib89/skills/pull/1564),
  [`9d8f7d0`](https://github.com/Gharib89/skills/commit/9d8f7d0f8380bd7e6833a7529c88c198c6b6236d))


## v0.40.0 (2026-12-05)

### Features

- **ship-run**: A Codex run's record root is writable under the sandbox, and preflight refuses when
  it is not ([#1560](https://github.com/Gharib89/skills/pull/1560),
  [`7b2a61a`](https://github.com/Gharib89/skills/commit/7b2a61a2645b8fca3506d7bd7084af9d90454288))


## v0.39.0 (2026-12-04)

### Features

- **setup-skills**: Consumer repos install ship for Codex and get its merge-form guard hook
  ([#1551](https://github.com/Gharib89/skills/pull/1551),
  [`8f8461f`](https://github.com/Gharib89/skills/commit/8f8461ff1b553d886f90f26fa80f7a02a3dbad17))


## v0.38.0 (2026-12-04)

### Features

- **ship-run**: Move code-review to 58af1d7 and setup-matt-pocock-skills to the same head
  ([#1546](https://github.com/Gharib89/skills/pull/1546),
  [`15a01bd`](https://github.com/Gharib89/skills/commit/15a01bd5e3656549b5bd862ab98afcc69f989835))


## v0.37.0 (2026-12-03)

### Features

- **ship-run**: A review round covers only the commit it reviewed, inside the call cap, under one
  stop grammar ([#1531](https://github.com/Gharib89/skills/pull/1531),
  [`4f1739c`](https://github.com/Gharib89/skills/commit/4f1739ccd265b83eb4f112f306bf673c41a53378))


## v0.36.0 (2026-12-03)

### Features

- **ship-run**: Stop and retry once a subagent call past its time limit
  ([#1517](https://github.com/Gharib89/skills/pull/1517),
  [`785eb4f`](https://github.com/Gharib89/skills/commit/785eb4fa3aed885aa7ee446cba0a85a46de75b68))


## v0.35.0 (2026-12-02)

### Features

- **ship-run**: Preserve unsaved work during cleanup
  ([#1501](https://github.com/Gharib89/skills/pull/1501),
  [`e205fa6`](https://github.com/Gharib89/skills/commit/e205fa638a836944a4b2f352ffa4a176bccfa2eb))


## v0.34.0 (2026-11-29)

### Features

- **super-agent**: A quota check decides each Codex review request, with per-instance quota floors
  ([#1441](https://github.com/Gharib89/skills/pull/1441),
  [`b87d988`](https://github.com/Gharib89/skills/commit/b87d9881688b2c83bd7d6e2fc79eabd1338e6702))


## v0.33.1 (2026-11-26)

### Bug Fixes

- **ship-run**: Refuse a merge call in any form but the bare one
  ([#1426](https://github.com/Gharib89/skills/pull/1426),
  [`190b375`](https://github.com/Gharib89/skills/commit/190b3756a5eea63a837cfa94e3ea3e0fb5294589))


## v0.33.0 (2026-11-24)

### Features

- **ship-run**: Move find-docs to 9169e8b ([#1407](https://github.com/Gharib89/skills/pull/1407),
  [`6510e22`](https://github.com/Gharib89/skills/commit/6510e22c0f295ca74c31c6639fcb947290f1c0b3))


## v0.32.0 (2026-11-24)

### Features

- **ship-run**: Rename the ship skill to ship-run, out from under the built-in /ship
  ([#1371](https://github.com/Gharib89/skills/pull/1371),
  [`9fe9dba`](https://github.com/Gharib89/skills/commit/9fe9dbaaf7f1d25de4983b595a3a1eab173d6346))


## v0.31.0 (2026-11-13)

### Features

- **skills-cli**: Pin the skills CLI to 1.8.1 and move the lock to version 2
  ([#1237](https://github.com/Gharib89/skills/pull/1237),
  [`07c9d46`](https://github.com/Gharib89/skills/commit/07c9d4673d5f53c5bd977e36934f304ef6296c02))


## v0.30.1 (2026-11-13)

### Bug Fixes

- **setup-skills**: Accept harness exits 0 to 3, offer Body-check, Timebox and Paths, trim
  branch-only prose ([#1224](https://github.com/Gharib89/skills/pull/1224),
  [`2540200`](https://github.com/Gharib89/skills/commit/254020014a6d40d665cfdeee428d1c9216b4fcaa))


## v0.30.0 (2026-11-13)

### Features

- **ship**: Merge refuses unsettled checks, a head with no admission record, and a sandbox that does
  not merge ([#1221](https://github.com/Gharib89/skills/pull/1221),
  [`990dde0`](https://github.com/Gharib89/skills/commit/990dde0ac1073f6dac7008a861783783a8ea82c4))


## v0.29.1 (2026-11-12)

### Bug Fixes

- **skills**: Drop two history references, scope the wake rule, align the diff fence rule
  ([#1198](https://github.com/Gharib89/skills/pull/1198),
  [`83ff616`](https://github.com/Gharib89/skills/commit/83ff6161547cf48dbb7432e8a5d4efb3c1a42479))


## v0.29.0 (2026-11-11)

### Features

- **ship**: Move find-docs to 681554c, hyperframes and media-use to 3e04a59
  ([#1159](https://github.com/Gharib89/skills/pull/1159),
  [`0d23bda`](https://github.com/Gharib89/skills/commit/0d23bda846ac5abdcafdbaf51ef5307f93c7403e))


## v0.28.0 (2026-10-30)

### Features

- **setup-harness**: A local-only harness and a no-harness gate name an install for a missing tool
  ([#1065](https://github.com/Gharib89/skills/pull/1065),
  [`fb0f990`](https://github.com/Gharib89/skills/commit/fb0f9903207c2b80a1eb09bac439933ea40d3efb))


## v0.27.0 (2026-10-30)

### Features

- **setup-harness**: A local session gets the gate tools' local install
  ([#1063](https://github.com/Gharib89/skills/pull/1063),
  [`36b7fc1`](https://github.com/Gharib89/skills/commit/36b7fc1df30af474fb8e9a9e53207946562088e2))


## v0.26.0 (2026-10-29)

### Features

- **ship**: Move code-review and codebase-design to a496f55
  ([#1052](https://github.com/Gharib89/skills/pull/1052),
  [`0490956`](https://github.com/Gharib89/skills/commit/0490956482c9d1abf1cfb6f710b707be40039cb8))


## v0.25.3 (2026-10-27)

### Bug Fixes

- **ship**: Open-pr runs the repo's body check before the push
  ([#993](https://github.com/Gharib89/skills/pull/993),
  [`2c04e92`](https://github.com/Gharib89/skills/commit/2c04e92a7c45d4aee8f74f8ce87f888b35aef2b8))


## v0.25.2 (2026-10-18)

### Bug Fixes

- **ship**: Phase 9 names the relative merge.sh invocation
  ([#873](https://github.com/Gharib89/skills/pull/873),
  [`fdbe6e5`](https://github.com/Gharib89/skills/commit/fdbe6e50233e3b7ca7d428f6190dfd1cf4c25028))


## v0.25.1 (2026-10-18)

### Refactoring

- Split every agent-authored file over 5,000 tokens, then gate new ones (#799)
  ([#848](https://github.com/Gharib89/skills/pull/848),
  [`0c5b31b`](https://github.com/Gharib89/skills/commit/0c5b31bb4ab1bdb0e156c422e867c2165f6d74d4))


## v0.25.0 (2026-10-18)

### Features

- **ship**: Checked body edits, run-file Stop grammar and note verb, and adjacent finds filed in the
  run ([#791](https://github.com/Gharib89/skills/pull/791),
  [`26106e2`](https://github.com/Gharib89/skills/commit/26106e2f863ddb96b167d4b491e430cd737172af))


## v0.24.0 (2026-10-15)

### Features

- **setup-skills**: Template and update-skills write the coloured Door line
  ([#688](https://github.com/Gharib89/skills/pull/688),
  [`8237b02`](https://github.com/Gharib89/skills/commit/8237b02c5a1627d9a3806fbef5cbec8c1f92ca94))


## v0.23.0 (2026-10-14)

### Features

- **ship**: Clean-gate evidence covers the PR head
  ([#645](https://github.com/Gharib89/skills/pull/645),
  [`9e1bdb7`](https://github.com/Gharib89/skills/commit/9e1bdb779f973002649eb5020f45615ab9075f66))


## v0.22.0 (2026-10-14)

### Features

- **ship**: Check callers before changing a contract, and justify a new dependency
  ([#640](https://github.com/Gharib89/skills/pull/640),
  [`6c04f11`](https://github.com/Gharib89/skills/commit/6c04f11a517ea4bcd0d09ee412b950d0c3315474))


## v0.21.0 (2026-10-14)

### Features

- **ship**: Move find-docs to 3131245 ([#639](https://github.com/Gharib89/skills/pull/639),
  [`b67df06`](https://github.com/Gharib89/skills/commit/b67df064a12356b4381e93b4b4fe5556e6613808))


## v0.20.0 (2026-10-12)

### Features

- **setup-skills**: The claude reviewer trusts issue text only from authors who can push
  ([#625](https://github.com/Gharib89/skills/pull/625),
  [`0e523d3`](https://github.com/Gharib89/skills/commit/0e523d38cb30944f59d3a4d725b9cd119f0c9fac))


## v0.19.1 (2026-10-12)

### Refactoring

- **setup-skills**: Count the prose budget in words, split setup-skills into references
  ([#618](https://github.com/Gharib89/skills/pull/618),
  [`858c5ad`](https://github.com/Gharib89/skills/commit/858c5ad8d95c79dbe67272097dec4a917078e65d))


## v0.19.0 (2026-10-12)

### Features

- **ship**: Compose codebase-design, which tdd calls
  ([#615](https://github.com/Gharib89/skills/pull/615),
  [`80f9fec`](https://github.com/Gharib89/skills/commit/80f9feca2b70399eab31f134a31da56ab1d9bea0))


## v0.18.0 (2026-10-12)

### Features

- **setup-skills**: Lower-the-bar convention, needs-split shape, frontmatter lint
  ([#610](https://github.com/Gharib89/skills/pull/610),
  [`2450c04`](https://github.com/Gharib89/skills/commit/2450c046db1d57b77387e24b275eeef70d34f906))


## v0.17.0 (2026-10-12)

### Features

- **ship**: Loop the phase-4 self-review up to a profile-set cap
  ([#598](https://github.com/Gharib89/skills/pull/598),
  [`ee54529`](https://github.com/Gharib89/skills/commit/ee545296828d962f6420723a8039ec779a0c4fdc))


## v0.16.3 (2026-10-12)

### Bug Fixes

- Four owned skills stop contradicting what they compose
  ([#594](https://github.com/Gharib89/skills/pull/594),
  [`d19612f`](https://github.com/Gharib89/skills/commit/d19612f98f85e5ea98cb1bac0d3d34be5d94d2b0))


## v0.16.2 (2026-10-11)

### Bug Fixes

- **setup-skills**: File the Schema 1 migration note under Schema 1, cut dead lines
  ([#570](https://github.com/Gharib89/skills/pull/570),
  [`b88a36c`](https://github.com/Gharib89/skills/commit/b88a36c126c98d140579bf4176be85d8258e1f40))


## v0.16.1 (2026-10-10)

### Bug Fixes

- **ship**: A not landed stop owes the fallback when a later round never lands
  ([#552](https://github.com/Gharib89/skills/pull/552),
  [`aa67eff`](https://github.com/Gharib89/skills/commit/aa67eff381ada245a5effc8a370aaf330e8f5831))


## v0.16.0 (2026-10-10)

### Features

- **ship**: A fallback reviewer also stands in for a primary capped with findings
  ([#534](https://github.com/Gharib89/skills/pull/534),
  [`da3acb0`](https://github.com/Gharib89/skills/commit/da3acb05d00fee258e13850b566ba89a5764a1d9))


## v0.15.0 (2026-10-10)

### Features

- **ship**: Move find-docs to 522c4db ([#532](https://github.com/Gharib89/skills/pull/532),
  [`0c7d869`](https://github.com/Gharib89/skills/commit/0c7d869fe95f147ef7e034e8e2937956862e974d))


## v0.14.0 (2026-10-08)

### Bug Fixes

- **setup-skills**: Pin claude-code-action v1.0.244 so opus reaches Opus 5.5
  ([#514](https://github.com/Gharib89/skills/pull/514),
  [`28342e5`](https://github.com/Gharib89/skills/commit/28342e514254fef5ee3b2d97f832e5f02fd2e614))

### Features

- **ship**: Merge on a clean gate in repos that opt in
  ([#501](https://github.com/Gharib89/skills/pull/501),
  [`3d7d8c2`](https://github.com/Gharib89/skills/commit/3d7d8c2d517d558298f6c855dbb8b5a9751dd259))

- **ship**: Move code-review and tdd to f3fc563
  ([#508](https://github.com/Gharib89/skills/pull/508),
  [`16646c2`](https://github.com/Gharib89/skills/commit/16646c25737c6b151cee4433afe2bba838d5a09e))

- **ship**: Read native Codex review as a third on-request reviewer
  ([#513](https://github.com/Gharib89/skills/pull/513),
  [`e7b6598`](https://github.com/Gharib89/skills/commit/e7b65987e2400571eb9fa790e46227b79f323922))

- **ship**: Self-review gates what reviewers keep catching
  ([#494](https://github.com/Gharib89/skills/pull/494),
  [`5ffa640`](https://github.com/Gharib89/skills/commit/5ffa64042668f61e455249374dc6c221c10ae348))

- **ship**: State each rule once and keep unmet criteria verbatim
  ([#515](https://github.com/Gharib89/skills/pull/515),
  [`c923bb4`](https://github.com/Gharib89/skills/commit/c923bb4f493ac13c8883a7328c440e3620ea9f5f))


## v0.13.1 (2026-10-05)

### Bug Fixes

- **setup-skills**: Have the claude reviewer read the standards files its diff routes to
  ([`cf5984e`](https://github.com/Gharib89/skills/commit/cf5984e9736850a16552f042b683ddf3f1c9bc7b))


## v0.13.0 (2026-10-04)

### Features

- **update-skills**: Refresh every source-repo skill the lock records
  ([#475](https://github.com/Gharib89/skills/pull/475),
  [`a4dd316`](https://github.com/Gharib89/skills/commit/a4dd31692f01c34c0d42502a2bf719c798708b53))


## v0.12.2 (2026-10-03)

### Bug Fixes

- **setup-skills**: A later gate write keeps the worse status
  ([#465](https://github.com/Gharib89/skills/pull/465),
  [`8c85f1d`](https://github.com/Gharib89/skills/commit/8c85f1dbc916629539b03d60498f041f8f9793be))


## v0.12.1 (2026-10-03)

### Refactoring

- **setup-skills**: Local gate on Bash 3.2, one bootstrap test, stale gate comments
  ([#463](https://github.com/Gharib89/skills/pull/463),
  [`75a0de3`](https://github.com/Gharib89/skills/commit/75a0de3ed65528dda3630a8c748d5c9367bed81b))


## v0.12.0 (2026-10-02)

### Features

- The lock decides the skill set, and each check and tool message points to the way forward
  ([#443](https://github.com/Gharib89/skills/pull/443),
  [`4af91bb`](https://github.com/Gharib89/skills/commit/4af91bbc5c913ef958d6d591e961133dfc279fbf))


## v0.11.1 (2026-09-30)

### Documentation

- **setup-skills**: Carry the three depth checks in the standards template
  ([#430](https://github.com/Gharib89/skills/pull/430),
  [`5e55dca`](https://github.com/Gharib89/skills/commit/5e55dca39b7d904d797e752a4b9d1d5bfd23152c))


## v0.11.0 (2026-09-29)

### Features

- **ship**: Move tdd and triage to d81f3a1 and retire CONTEXT.md for GLOSSARY.md
  ([#411](https://github.com/Gharib89/skills/pull/411),
  [`4ad593d`](https://github.com/Gharib89/skills/commit/4ad593dbc393d2e5d15046018cb9c8c98c9d2573))


## v0.10.2 (2026-09-29)

### Bug Fixes

- **setup-skills**: Refresh an installed Claude reviewer workflow on a setup section re-run
  ([#409](https://github.com/Gharib89/skills/pull/409),
  [`8d3774f`](https://github.com/Gharib89/skills/commit/8d3774f5ff0a5eb7ed628b5f857f76a53effe6d4))


## v0.10.1 (2026-09-29)

### Bug Fixes

- **setup-skills**: Map check.sh's per-check statuses on exit 2 and 3
  ([#410](https://github.com/Gharib89/skills/pull/410),
  [`226127c`](https://github.com/Gharib89/skills/commit/226127cd6445116c57b4abe7a32c48f4642f2874))


## v0.10.0 (2026-09-29)

### Features

- **setup-skills**: Pin the claude reviewer template's actions and drop checkout credentials
  ([#405](https://github.com/Gharib89/skills/pull/405),
  [`9b40b12`](https://github.com/Gharib89/skills/commit/9b40b12537d8a02cbbd3df9cb213305ca145d0f5))


## v0.9.0 (2026-09-28)

### Features

- **setup-skills**: Local gate and cloud bootstrap over the harness
  ([#384](https://github.com/Gharib89/skills/pull/384),
  [`a0a8f9a`](https://github.com/Gharib89/skills/commit/a0a8f9ae146bfec29e0f84faa3f72f76fb84c303))


## v0.8.2 (2026-09-28)

### Bug Fixes

- **skills**: Keep every skill self-contained, and gate it
  ([#380](https://github.com/Gharib89/skills/pull/380),
  [`76934a4`](https://github.com/Gharib89/skills/commit/76934a4d031a8f63229b3c79ea93df4d762b016e))


**The renumber to 0.x.** Every entry below predates it and keeps the number it was released under. `setup-skills` was never publicly released, so on 2026-09-28 its version moved from 8.1.1 to 0.8.1: the old major is now the minor. The release run writes new entries above this note, counting on from 0.8.1. See [ADR 0005](https://github.com/Gharib89/skills/blob/main/docs/adr/0005-skills-stay-0x-until-public-release.md).

## v8.1.1 (2026-09-26)

### Bug Fixes

- **skills**: Prompt-audit cleanup of ship and setup-skills prose
  ([`9b84fb6`](https://github.com/Gharib89/skills/commit/9b84fb6742875c2fd9dda08f0010b31f200bb5ab))


## v8.1.0 (2026-09-26)

### Features

- **setup-skills**: Ship block as a setup section, whole-file section re-run
  ([#326](https://github.com/Gharib89/skills/pull/326),
  [`874cca1`](https://github.com/Gharib89/skills/commit/874cca19fbe56ffc99be0d6cac1a31c09aa244ac))


## v8.0.0 (2026-09-26)

### Bug Fixes

- **ship**: Move show-me to ca7c808 ([#319](https://github.com/Gharib89/skills/pull/319),
  [`33061b2`](https://github.com/Gharib89/skills/commit/33061b21f99791ae686b005f3055995d174f2537))

### Breaking Changes

- **ship**: Preflight refuses a consumer whose show-me is still at 6ab9013; refresh it at ca7c808.


## v7.1.0 (2026-09-26)

### Features

- **update-skills**: Refresh skills at pinned refs, report upstream drift, summarise in one PR
  ([#318](https://github.com/Gharib89/skills/pull/318),
  [`232fae5`](https://github.com/Gharib89/skills/commit/232fae52afd8369053e6555cc5ce543d5dad83aa))


## v7.0.0 (2026-09-26)

### Features

- **ship**: Pin composed skills and route Ship defects to the source repo
  ([#316](https://github.com/Gharib89/skills/pull/316),
  [`34c2c35`](https://github.com/Gharib89/skills/commit/34c2c35bb8f03e52a9ffbafb25734eea1f1df46e))

### Breaking Changes

- **ship**: Ship's metadata.composes entries are <owner>/<repo>#<sha>:<skill>; a consumer's composed
  skills are refreshed at those pins.


## v6.0.0 (2026-09-25)

### Features

- **ship**: A narrower mechanic rule and a best-effort reviewer loop
  ([#309](https://github.com/Gharib89/skills/pull/309),
  [`38fcbc5`](https://github.com/Gharib89/skills/commit/38fcbc57869018b4602888a3f2be4cf991326189))

### Breaking Changes

- **ship**: Poll-pr drops --free-round, --review-on-push and the never_queued and degraded fields,
  and gains not_reviewed.

- The phase-7 exit vocabulary the Review line and cloud-ship relay changes from converged/degraded
  to reviewed/not reviewed.


## v5.9.0 (2026-09-25)

### Features

- **setup-skills**: Fail the gate on an unresolvable base, and gate the Claude reviewer on the PR
  author ([#305](https://github.com/Gharib89/skills/pull/305),
  [`093a7a6`](https://github.com/Gharib89/skills/commit/093a7a6afc53aca7b63bc7fdffa4f18d5083770d))


## v5.8.0 (2026-09-25)

### Features

- **ship**: A measured 200-line small lane, reviewer probes from preflight, parallel phase 4
  ([#300](https://github.com/Gharib89/skills/pull/300),
  [`38daa3f`](https://github.com/Gharib89/skills/commit/38daa3f04531f861e93e67362f4d26564f23b0f2))


## v5.7.0 (2026-09-25)

### Features

- **setup-skills**: The Claude reviewer prompt names the Bash shapes its allowlist refuses
  ([#296](https://github.com/Gharib89/skills/pull/296),
  [`527ee4c`](https://github.com/Gharib89/skills/commit/527ee4c962de749abdcf89a3b9b53fb3ec0f08ba))


## v5.6.0 (2026-09-25)

### Features

- **ship**: Update-issue-body lands a tracker-issue docs-sync target after the merge
  ([#292](https://github.com/Gharib89/skills/pull/292),
  [`bd47489`](https://github.com/Gharib89/skills/commit/bd47489c43b1d696750b3efdab14efa9d6f9450f))


## v5.5.0 (2026-09-24)

### Features

- **setup-skills**: The Claude reviewer reads a saved diff and the PR head's copy of a changed file
  ([#287](https://github.com/Gharib89/skills/pull/287),
  [`c169357`](https://github.com/Gharib89/skills/commit/c169357164d5a1febd10afaeb830cb4dfc6f9ef6))


## v5.4.0 (2026-09-24)

### Features

- **setup-skills**: The Claude reviewer posts its review with typed -F fields and names its denied
  calls ([#283](https://github.com/Gharib89/skills/pull/283),
  [`d58b728`](https://github.com/Gharib89/skills/commit/d58b7281084e3ecad2476d7eac94e19f5e93c3f5))


## v5.3.0 (2026-09-24)

### Features

- **ship**: An attended run in a cloud sandbox prepares it as an unattended run does
  ([#263](https://github.com/Gharib89/skills/pull/263),
  [`2101eae`](https://github.com/Gharib89/skills/commit/2101eae4be28ca49caa65dc32e47dcc817a734c4))


## v5.2.0 (2026-09-23)

### Features

- **ship**: Poll-pr and request-review take the Reviewer by name
  ([#248](https://github.com/Gharib89/skills/pull/248),
  [`ef35ae6`](https://github.com/Gharib89/skills/commit/ef35ae6b5805d05becf0aebc3abbe4857abbcbba))


## v5.1.2 (2026-09-23)

### Documentation

- **ship**: Agent-facing is the one rule, subagents write their own Report files, derived-copy
  pointer rule ([#245](https://github.com/Gharib89/skills/pull/245),
  [`c3b3e89`](https://github.com/Gharib89/skills/commit/c3b3e8907859cc343442f05aad3dc4783f61b722))


## v5.1.1 (2026-09-23)

### Bug Fixes

- **ship**: Drop dated prompt patterns found by a prompt audit
  ([`c4e475e`](https://github.com/Gharib89/skills/commit/c4e475e2d89af2ad7b81d594990ad695460c3522))


## v5.1.0 (2026-09-21)

### Features

- **ship**: The PR body states the door and the blast radius
  ([#237](https://github.com/Gharib89/skills/pull/237),
  [`5f6a870`](https://github.com/Gharib89/skills/commit/5f6a87093c08e94667b719c5a628d9375cdbeed4))


## v5.0.0 (2026-09-21)

### Features

- **ci**: Cut the version bump and per-skill changelog on merge
  ([#224](https://github.com/Gharib89/skills/pull/224),
  [`612baa8`](https://github.com/Gharib89/skills/commit/612baa85c93acbe697872ca324396722afe14ca2))

- **setup-skills**: Create the Kind, Size and Priority dimension labels and write their section
  ([#228](https://github.com/Gharib89/skills/pull/228),
  [`4913e44`](https://github.com/Gharib89/skills/commit/4913e4487191bcdb66140b2bea968bdde6108739))

- **ship**: --full needs --brief, ci-wait reads No-checks legal, run-file takes --issue
  ([#232](https://github.com/Gharib89/skills/pull/232),
  [`6765e04`](https://github.com/Gharib89/skills/commit/6765e047c40cfe4ebae0e0bb438b7d7f115c0e22))

- **ship**: The PR body becomes the reviewer's short form
  ([#226](https://github.com/Gharib89/skills/pull/226),
  [`1fd3013`](https://github.com/Gharib89/skills/commit/1fd30135b2121bafae1f3a669281f0e877139817))

### Breaking Changes

- **ship**: `poll-pr <pr> --full <id>` without `--brief` now exits 2. The invocation that lifted a
  round's clip is `poll-pr <pr> --brief --full <id>`.
