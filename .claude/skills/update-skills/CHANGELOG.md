# CHANGELOG

Every entry here is written by the release run on main, which grades the bump
from the squash subject's Conventional-Commit type and cuts one entry per
released version. See
[docs/adr/0003-version-and-changelog-cut-on-merge.md](https://github.com/Gharib89/skills/blob/main/docs/adr/0003-version-and-changelog-cut-on-merge.md).

<!-- version list -->

## v0.19.0 (2026-12-22)

### Features

- **update-skills**: Leave pinned and deleted skills out of the plan, and survive arguments
  ([#1694](https://github.com/Gharib89/skills/pull/1694),
  [`4093dfa`](https://github.com/Gharib89/skills/commit/4093dfacd84178c3c0d4a2f84c368dc852e4a0b0))


## v0.18.0 (2026-12-05)

### Features

- **ship-run**: A Codex run's record root is writable under the sandbox, and preflight refuses when
  it is not ([#1560](https://github.com/Gharib89/skills/pull/1560),
  [`7b2a61a`](https://github.com/Gharib89/skills/commit/7b2a61a2645b8fca3506d7bd7084af9d90454288))


## v0.17.0 (2026-12-04)

### Features

- **setup-skills**: Consumer repos install ship for Codex and get its merge-form guard hook
  ([#1551](https://github.com/Gharib89/skills/pull/1551),
  [`8f8461f`](https://github.com/Gharib89/skills/commit/8f8461ff1b553d886f90f26fa80f7a02a3dbad17))


## v0.16.0 (2026-12-02)

### Features

- **ship-run**: Preserve unsaved work during cleanup
  ([#1501](https://github.com/Gharib89/skills/pull/1501),
  [`e205fa6`](https://github.com/Gharib89/skills/commit/e205fa638a836944a4b2f352ffa4a176bccfa2eb))


## v0.15.1 (2026-11-30)

### Bug Fixes

- **update-skills**: Grade a moved setup-project pin as breaking
  ([#1477](https://github.com/Gharib89/skills/pull/1477),
  [`6ddd39d`](https://github.com/Gharib89/skills/commit/6ddd39d1df4d4adbe74295d55fad1c84efc022b7))


## v0.15.0 (2026-11-28)

### Features

- **update-skills**: Heads takes --skip-source, and a Ship run on the drift issue skips
  heygen-com/hyperframes ([#1435](https://github.com/Gharib89/skills/pull/1435),
  [`71c0497`](https://github.com/Gharib89/skills/commit/71c049725c36b1777bd7e2843ff39764fc9862b9))


## v0.14.0 (2026-11-24)

### Features

- **ship-run**: Rename the ship skill to ship-run, out from under the built-in /ship
  ([#1371](https://github.com/Gharib89/skills/pull/1371),
  [`9fe9dba`](https://github.com/Gharib89/skills/commit/9fe9dbaaf7f1d25de4983b595a3a1eab173d6346))


## v0.13.0 (2026-11-23)

### Features

- **ship**: Cleanup removes only the run's own worktree and branch
  ([#1349](https://github.com/Gharib89/skills/pull/1349),
  [`8d88edc`](https://github.com/Gharib89/skills/commit/8d88edc7965af758e3c168add14e8693eebea212))


## v0.12.0 (2026-11-15)

### Features

- **ship**: The agent runs the PR create as its own Bash call
  ([#1247](https://github.com/Gharib89/skills/pull/1247),
  [`f9e9cac`](https://github.com/Gharib89/skills/commit/f9e9cac4a81448f74cb210ce577a71726d0fd18e))


## v0.11.0 (2026-11-13)

### Features

- **skills-cli**: Pin the skills CLI to 1.8.1 and move the lock to version 2
  ([#1237](https://github.com/Gharib89/skills/pull/1237),
  [`07c9d46`](https://github.com/Gharib89/skills/commit/07c9d4673d5f53c5bd977e36934f304ef6296c02))


## v0.10.4 (2026-11-13)

### Bug Fixes

- **update-skills**: Fix isolation, consumer-repo and Ship-run prose, move source-repo steps to a
  reference ([#1226](https://github.com/Gharib89/skills/pull/1226),
  [`7459fec`](https://github.com/Gharib89/skills/commit/7459fec6825160c6c3cfdf0928bee585d5b25972))


## v0.10.3 (2026-11-12)

### Bug Fixes

- **skills**: Drop two history references, scope the wake rule, align the diff fence rule
  ([#1198](https://github.com/Gharib89/skills/pull/1198),
  [`83ff616`](https://github.com/Gharib89/skills/commit/83ff6161547cf48dbb7432e8a5d4efb3c1a42479))


## v0.10.2 (2026-10-30)

### Bug Fixes

- **update-skills**: A behavioural Shape for re-run edits, and a cleanup line that removes the
  refresh ([#1059](https://github.com/Gharib89/skills/pull/1059),
  [`81a5b88`](https://github.com/Gharib89/skills/commit/81a5b88a6dcb6c4c5a7e89666fbaa291fbf269fe))


## v0.10.1 (2026-10-20)

### Performance Improvements

- **gate**: Defer every check.sh full check to CI's check-full
  ([#909](https://github.com/Gharib89/skills/pull/909),
  [`fd2ced4`](https://github.com/Gharib89/skills/commit/fd2ced42422f7de7e41b51d08d3653acf690fe49))


## v0.10.0 (2026-10-15)

### Features

- **setup-skills**: Template and update-skills write the coloured Door line
  ([#688](https://github.com/Gharib89/skills/pull/688),
  [`8237b02`](https://github.com/Gharib89/skills/commit/8237b02c5a1627d9a3806fbef5cbec8c1f92ca94))


## v0.9.0 (2026-10-14)

### Features

- **ship**: Bind merge to the gated head and delete only the PR's branch
  ([#642](https://github.com/Gharib89/skills/pull/642),
  [`b79a318`](https://github.com/Gharib89/skills/commit/b79a318b8edfde7896e1679b9bb6ea2981aa277b))


## v0.8.0 (2026-10-12)

### Features

- **update-skills**: Plan.sh drops the one-time 0.x renumber crossing
  ([#595](https://github.com/Gharib89/skills/pull/595),
  [`70dd4a5`](https://github.com/Gharib89/skills/commit/70dd4a5bb91a1d2408eff85cc7f52ab0fd2a92c8))


## v0.7.3 (2026-10-12)

### Bug Fixes

- Four owned skills stop contradicting what they compose
  ([#594](https://github.com/Gharib89/skills/pull/594),
  [`d19612f`](https://github.com/Gharib89/skills/commit/d19612f98f85e5ea98cb1bac0d3d34be5d94d2b0))


## v0.7.2 (2026-10-11)

### Bug Fixes

- Collapse derived copies in PR diffs; trim cloud-ship, drive-session, grill-with-artifact and
  update-skills ([#569](https://github.com/Gharib89/skills/pull/569),
  [`fc7f7c9`](https://github.com/Gharib89/skills/commit/fc7f7c90803fe8199ac1c0fff94258562d384ccb))


## v0.7.1 (2026-10-10)

### Bug Fixes

- **update-skills**: An others row moves its printed pins in owned skills
  ([#541](https://github.com/Gharib89/skills/pull/541),
  [`26a4fc8`](https://github.com/Gharib89/skills/commit/26a4fc8f865469e8d46c1ab7da570845da758ff6))


## v0.7.0 (2026-10-10)

### Features

- **update-skills**: Daily upstream drift check files the drift issue and mentions the owner
  ([#536](https://github.com/Gharib89/skills/pull/536),
  [`911f84b`](https://github.com/Gharib89/skills/commit/911f84b05b9393baf45e111d6fe02aed7a44efe5))


## v0.6.1 (2026-10-05)

### Bug Fixes

- **ship**: Gate the retro's mechanical review findings
  ([#482](https://github.com/Gharib89/skills/pull/482),
  [`0c689e8`](https://github.com/Gharib89/skills/commit/0c689e8e731cc86b56bc2c28035c0e609183563a))


## v0.6.0 (2026-10-04)

### Features

- **update-skills**: Refresh every source-repo skill the lock records
  ([#475](https://github.com/Gharib89/skills/pull/475),
  [`a4dd316`](https://github.com/Gharib89/skills/commit/a4dd31692f01c34c0d42502a2bf719c798708b53))


## v0.5.3 (2026-10-04)

### Bug Fixes

- **update-skills**: Expect worktree exists alone before the push
  ([#474](https://github.com/Gharib89/skills/pull/474),
  [`8a7eba3`](https://github.com/Gharib89/skills/commit/8a7eba367e94766d27b2409cca0499e7335e0688))


## v0.5.2 (2026-10-04)

### Bug Fixes

- **update-skills**: Read upstream subjects by ancestry, not date
  ([#473](https://github.com/Gharib89/skills/pull/473),
  [`7a2b340`](https://github.com/Gharib89/skills/commit/7a2b34063b545f3696daf2802ede4a0d8f58d6c2))


## v0.5.1 (2026-10-02)

### Documentation

- Name the lock as the skill inventory, group the glossary, and hold hard-wrapped prose to 80
  columns ([#447](https://github.com/Gharib89/skills/pull/447),
  [`97cd290`](https://github.com/Gharib89/skills/commit/97cd290a2908d0b96d1b39b7766bbb667ebf11af))


## v0.5.0 (2026-09-30)

### Features

- **update-skills**: Follow setup-skills in-session instead of handing off
  ([#433](https://github.com/Gharib89/skills/pull/433),
  [`b98fed6`](https://github.com/Gharib89/skills/commit/b98fed61c2115036bf3a76e72bb92ce8b7bbc590))


## v0.4.1 (2026-09-30)

### Bug Fixes

- **ship**: Nested adapter calls survive RETURN traps; encoded PR lookup; token off argv; installer
  -f; capped base-fresh log ([#428](https://github.com/Gharib89/skills/pull/428),
  [`7266a14`](https://github.com/Gharib89/skills/commit/7266a14449df72012123eb22b543ced26f596ff4))


## v0.4.0 (2026-09-30)

### Features

- **ship**: Run the suite in parallel and show every refusal
  ([#417](https://github.com/Gharib89/skills/pull/417),
  [`f0510d0`](https://github.com/Gharib89/skills/commit/f0510d0927f3cb7fa0788cb1ca428cf97f6dabed))


## v0.3.0 (2026-09-29)

### Features

- **ship**: Move tdd and triage to d81f3a1 and retire CONTEXT.md for GLOSSARY.md
  ([#411](https://github.com/Gharib89/skills/pull/411),
  [`4ad593d`](https://github.com/Gharib89/skills/commit/4ad593dbc393d2e5d15046018cb9c8c98c9d2573))


## v0.2.0 (2026-09-28)

### Features

- **setup-skills**: Local gate and cloud bootstrap over the harness
  ([#384](https://github.com/Gharib89/skills/pull/384),
  [`a0a8f9a`](https://github.com/Gharib89/skills/commit/a0a8f9ae146bfec29e0f84faa3f72f76fb84c303))


## v0.1.1 (2026-09-28)

### Bug Fixes

- **skills**: Keep every skill self-contained, and gate it
  ([#380](https://github.com/Gharib89/skills/pull/380),
  [`76934a4`](https://github.com/Gharib89/skills/commit/76934a4d031a8f63229b3c79ea93df4d762b016e))


**The renumber to 0.x.** Every entry below predates it and keeps the number it was released under. `update-skills` was never publicly released, so on 2026-09-28 its version moved from 1.2.0 to 0.1.0: the old major is now the minor. The release run writes new entries above this note, counting on from 0.1.0. See [ADR 0005](https://github.com/Gharib89/skills/blob/main/docs/adr/0005-skills-stay-0x-until-public-release.md).

## v1.2.0 (2026-09-26)

### Features

- **setup-skills**: Ship block as a setup section, whole-file section re-run
  ([#326](https://github.com/Gharib89/skills/pull/326),
  [`874cca1`](https://github.com/Gharib89/skills/commit/874cca19fbe56ffc99be0d6cac1a31c09aa244ac))


## v1.1.0 (2026-09-26)

### Features

- **update-skills**: Dated branch, loop-safe installs, retired terms, readable PR body
  ([#325](https://github.com/Gharib89/skills/pull/325),
  [`ab84817`](https://github.com/Gharib89/skills/commit/ab84817eeee5d3ba3dec5c12c4f6f9eb27d66a30))
