# CHANGELOG

Every entry here is written by the release run on main, which grades the bump
from the squash subject's Conventional-Commit type and cuts one entry per
released version. See
[docs/adr/0003-version-and-changelog-cut-on-merge.md](https://github.com/Gharib89/skills/blob/main/docs/adr/0003-version-and-changelog-cut-on-merge.md).

<!-- version list -->

## v0.122.0 (2026-12-23)

### Features

- **setup-skills**: The local gate reports a skipped check as skipped and can leave checks to CI
  ([#1724](https://github.com/Gharib89/skills/pull/1724),
  [`18d5767`](https://github.com/Gharib89/skills/commit/18d57675f56116917ba2d2985f8a6cfe3cf30863))


## v0.121.1 (2026-12-23)

### Bug Fixes

- **ship-run**: Start slow live runs after review round 1, keep image checks off the cheap tier
  ([#1723](https://github.com/Gharib89/skills/pull/1723),
  [`8165ce4`](https://github.com/Gharib89/skills/commit/8165ce4c89ae7e6687337a82d780d75f2cbc548c))


## v0.121.0 (2026-12-22)

### Features

- **ship-run**: Ci-wait answers on the first failed leg check
  ([#1711](https://github.com/Gharib89/skills/pull/1711),
  [`ad8e693`](https://github.com/Gharib89/skills/commit/ad8e693ec5c338265315b1d4ce2df74d11c666b9))


## v0.120.0 (2026-12-22)

### Features

- **ship-run**: A cloud fire skips issues it cannot verify, by a profile Skip label
  ([#1708](https://github.com/Gharib89/skills/pull/1708),
  [`59cc917`](https://github.com/Gharib89/skills/commit/59cc9178fd9b8d6bc5685a47f2ee68bf84455294))


## v0.119.0 (2026-12-22)

### Features

- **ship-run**: Prove a JavaScript test with the checkout's node_modules
  ([#1704](https://github.com/Gharib89/skills/pull/1704),
  [`c2dc135`](https://github.com/Gharib89/skills/commit/c2dc135c6867b0d9d319163f4539595453c21105))


## v0.118.2 (2026-12-22)

### Bug Fixes

- **ship-run**: Find a present allow rule when jq writes CRLF
  ([#1701](https://github.com/Gharib89/skills/pull/1701),
  [`abda76a`](https://github.com/Gharib89/skills/commit/abda76a439d7de2f519307862b6d8e799328d193))


## v0.118.1 (2026-12-22)

### Bug Fixes

- **ship-run**: Leave deferred checks to CI instead of running the full suite locally
  ([#1695](https://github.com/Gharib89/skills/pull/1695),
  [`57cec0e`](https://github.com/Gharib89/skills/commit/57cec0e1098b4b72351c24fb60c6ef1301032375))


## v0.118.0 (2026-12-22)

### Features

- **ship-run**: Drop no-op steps and recover the review cap from the Run file
  ([#1683](https://github.com/Gharib89/skills/pull/1683),
  [`34ccb4f`](https://github.com/Gharib89/skills/commit/34ccb4f2ba0b6fc08df61819c48be990216cb439))


## v0.117.0 (2026-12-22)

### Features

- **ship-run**: Move code-review, setup-matt-pocock-skills and wayfinder to 6634aff
  ([#1684](https://github.com/Gharib89/skills/pull/1684),
  [`a912578`](https://github.com/Gharib89/skills/commit/a912578868c6e8533cc50fb642e56b23e2f51e9e))


## v0.116.0 (2026-12-22)

### Features

- **ship-run**: The merge gate groups holds by cause and names a handoff first
  ([#1681](https://github.com/Gharib89/skills/pull/1681),
  [`252d0cf`](https://github.com/Gharib89/skills/commit/252d0cf126c9ac2ea43bcaece02c4edbdd8030e2))


## v0.115.0 (2026-12-22)

### Features

- **ship-run**: Related run file notes go in one call, and displays come from the record
  ([#1675](https://github.com/Gharib89/skills/pull/1675),
  [`80416c9`](https://github.com/Gharib89/skills/commit/80416c9a098023926c61faed1269e0e65be38802))


## v0.114.0 (2026-12-22)

### Features

- **ship-run**: Phase 6 reads the PR once ([#1674](https://github.com/Gharib89/skills/pull/1674),
  [`a482520`](https://github.com/Gharib89/skills/commit/a482520bb9707610bab8e3b08b5f6d503be75fa5))


## v0.113.0 (2026-12-22)

### Features

- **ship-run**: Act on a landed review while CI is pending
  ([#1673](https://github.com/Gharib89/skills/pull/1673),
  [`9040067`](https://github.com/Gharib89/skills/commit/9040067008f0a3de6e2091c09184916d2f84139c))


## v0.112.2 (2026-12-22)

### Bug Fixes

- **ship-run**: The Change outline says child lines are indented
  ([#1671](https://github.com/Gharib89/skills/pull/1671),
  [`e3fcab9`](https://github.com/Gharib89/skills/commit/e3fcab9549893131361d34e2b214e81bb8a2ec1f))


## v0.112.1 (2026-12-22)

### Performance Improvements

- **ship-run**: Poll-pr reads each host collection once per pass
  ([#1670](https://github.com/Gharib89/skills/pull/1670),
  [`f017198`](https://github.com/Gharib89/skills/commit/f0171987340608976e40b3ad4f2deeb1fbd7d912))


## v0.112.0 (2026-12-22)

### Features

- **ship-run**: Update-pr-body reports changed and writes several sections in one edit
  ([#1666](https://github.com/Gharib89/skills/pull/1666),
  [`529f552`](https://github.com/Gharib89/skills/commit/529f5526a2d9cd7e6f528e2d3a8d1e593b21a012))


## v0.111.0 (2026-12-21)

### Features

- **ship-run**: Record a Verification proof the run still owes as owed
  ([#1667](https://github.com/Gharib89/skills/pull/1667),
  [`7212cdd`](https://github.com/Gharib89/skills/commit/7212cdde65f11b15af15e9bc6002c0969f53aa23))


## v0.110.1 (2026-12-13)

### Bug Fixes

- **ship-run**: Outline check counts a basename mention under BSD awk
  ([#1649](https://github.com/Gharib89/skills/pull/1649),
  [`7ce201e`](https://github.com/Gharib89/skills/commit/7ce201e7e552ab0a02d44e7a44301545b8f396d5))


## v0.110.0 (2026-12-13)

### Features

- **ship-run**: Self-review depth checks name a new refusal or recovery path
  ([#1648](https://github.com/Gharib89/skills/pull/1648),
  [`79cbde4`](https://github.com/Gharib89/skills/commit/79cbde493d892d256819dd802b5529b6b3f9ec74))


## v0.109.0 (2026-12-13)

### Features

- **ship-run**: Run-file retract verb withdraws a mistaken note Criteria entry or ran line
  ([#1646](https://github.com/Gharib89/skills/pull/1646),
  [`1cf03bc`](https://github.com/Gharib89/skills/commit/1cf03bc36f905b325a023cba0c168a006b83e901))


## v0.108.0 (2026-12-13)

### Features

- **ship-run**: Move tdd, setup-matt-pocock-skills and wayfinder to 7dd7987
  ([#1645](https://github.com/Gharib89/skills/pull/1645),
  [`ef42a70`](https://github.com/Gharib89/skills/commit/ef42a7040cf916ef27aebe215bc2d0bff901487d))


## v0.107.2 (2026-12-13)

### Bug Fixes

- **ship-run**: Gate record refuses a verdict outside pass, fail, unavailable
  ([#1644](https://github.com/Gharib89/skills/pull/1644),
  [`65629d3`](https://github.com/Gharib89/skills/commit/65629d372b8f966307d410bd3220937fac2e9e64))


## v0.107.1 (2026-12-11)

### Bug Fixes

- **ship-run**: Ship audit-ledger.sh executable, and check every top-level skill script is
  ([#1637](https://github.com/Gharib89/skills/pull/1637),
  [`f1e343a`](https://github.com/Gharib89/skills/commit/f1e343affcaa5928dd5a5f97f4825563abdedaad))


## v0.107.0 (2026-12-10)

### Features

- **ship-run**: Lead ## Screenshots with the screenshot baselines a PR changed
  ([#1632](https://github.com/Gharib89/skills/pull/1632),
  [`bee1906`](https://github.com/Gharib89/skills/commit/bee190631889c189432ed268be5a1481db6239ae))


## v0.106.0 (2026-12-09)

### Features

- **ship-run**: Accept nested Disposable directories and refuse bad patterns at preflight
  ([#1627](https://github.com/Gharib89/skills/pull/1627),
  [`82760c0`](https://github.com/Gharib89/skills/commit/82760c024e9d1a2ebc78c0fb894b665000a3af5d))


## v0.105.0 (2026-12-09)

### Features

- **ship-run**: Show a Verification's screenshots in the PR body
  ([#1623](https://github.com/Gharib89/skills/pull/1623),
  [`e30d9ac`](https://github.com/Gharib89/skills/commit/e30d9ac46e2af6620ee9b7ce056177f5894621b9))


## v0.104.0 (2026-12-09)

### Features

- **ship-run**: Parallel audits use an isolation recipe or a lock per shared resource
  ([#1622](https://github.com/Gharib89/skills/pull/1622),
  [`a1cc5ae`](https://github.com/Gharib89/skills/commit/a1cc5ae5206edce2b72d483d9bdfc06288c02d0d))


## v0.103.0 (2026-12-09)

### Features

- **ship-run**: The audit ledger, a Teardown line on Verification entries, and cleanup that reads
  them ([#1618](https://github.com/Gharib89/skills/pull/1618),
  [`358e98a`](https://github.com/Gharib89/skills/commit/358e98ae852726b637895e31c32082c5fa2a9382))


## v0.102.0 (2026-12-09)

### Features

- **ship-run**: Base-fresh --base measures an audit against the PR's own base
  ([#1616](https://github.com/Gharib89/skills/pull/1616),
  [`71b61f8`](https://github.com/Gharib89/skills/commit/71b61f8082a738a3a0a0104fc89afd45544e0710))


## v0.101.0 (2026-12-08)

### Features

- **ship-run**: A report-only audit for a fork's PR, and an audit section in the verdict
  ([#1615](https://github.com/Gharib89/skills/pull/1615),
  [`f1d02a9`](https://github.com/Gharib89/skills/commit/f1d02a9242664f47994b24d365d75d9eeddd2057))


## v0.100.0 (2026-12-08)

### Features

- **ship-run**: An audit run keeps its base fresh and tells a flaky suite from a break
  ([#1613](https://github.com/Gharib89/skills/pull/1613),
  [`d0b46a4`](https://github.com/Gharib89/skills/commit/d0b46a419d32bc8d78344cbfd079be7be6e25bcb))


## v0.99.1 (2026-12-08)

### Bug Fixes

- **ship-run**: A triage branch for the same issue is never the run's
  ([#1609](https://github.com/Gharib89/skills/pull/1609),
  [`4a73077`](https://github.com/Gharib89/skills/commit/4a73077053fe23d8c551f130582cb46676f0f2d8))


## v0.99.0 (2026-12-08)

### Features

- **ship-run**: /ship-run --audit <pr> takes a contributor PR through the merge
  ([#1611](https://github.com/Gharib89/skills/pull/1611),
  [`ac132a5`](https://github.com/Gharib89/skills/commit/ac132a58b19995e8d81da0dc75c3d7a3a5c5b249))


## v0.98.0 (2026-12-08)

### Features

- **ship-run**: A mutating Reverted-fix line names the recorded mutant patch
  ([#1605](https://github.com/Gharib89/skills/pull/1605),
  [`bdb0540`](https://github.com/Gharib89/skills/commit/bdb0540d6cf3056155271a808d97e367d44e3e0f))


## v0.97.0 (2026-12-08)

### Features

- **ship-run**: Run-file prove accepts a mutant patch when a refactor moves the subject
  ([#1594](https://github.com/Gharib89/skills/pull/1594),
  [`eb9bbb7`](https://github.com/Gharib89/skills/commit/eb9bbb7af01bddc9e0a4c70ca45b6d6cfadfe195))


## v0.96.1 (2026-12-08)

### Bug Fixes

- **ship-run**: Base-fresh always advises merging the base in
  ([#1592](https://github.com/Gharib89/skills/pull/1592),
  [`a8839d7`](https://github.com/Gharib89/skills/commit/a8839d790425c575fd977cf89055a6401313b955))


## v0.96.0 (2026-12-08)

### Features

- **ship-run**: Preflight drops a fallback reviewer the running account cannot use
  ([#1591](https://github.com/Gharib89/skills/pull/1591),
  [`b1035de`](https://github.com/Gharib89/skills/commit/b1035de056567650c7d92daf8cf2522be4a63f3f))


## v0.95.1 (2026-12-07)

### Bug Fixes

- **ship-run**: Mechanics run on Windows and macOS Bash 3.2
  ([#1590](https://github.com/Gharib89/skills/pull/1590),
  [`a854813`](https://github.com/Gharib89/skills/commit/a854813d88d11f963cc0623c1d3d90bf9ce23726))


## v0.95.0 (2026-12-05)

### Features

- **ship-run**: A run admits the super agent's merge-gate ruling where its profile names it
  ([#1564](https://github.com/Gharib89/skills/pull/1564),
  [`9d8f7d0`](https://github.com/Gharib89/skills/commit/9d8f7d0f8380bd7e6833a7529c88c198c6b6236d))


## v0.94.1 (2026-12-05)

### Bug Fixes

- **ship-run**: A run-file call after a compaction waits for the Run file and reference re-reads
  ([#1563](https://github.com/Gharib89/skills/pull/1563),
  [`97a2ea0`](https://github.com/Gharib89/skills/commit/97a2ea0b25683c6576ff8cd404ff770de5e38e25))


## v0.94.0 (2026-12-05)

### Features

- **ship-run**: A Codex run's record root is writable under the sandbox, and preflight refuses when
  it is not ([#1560](https://github.com/Gharib89/skills/pull/1560),
  [`7b2a61a`](https://github.com/Gharib89/skills/commit/7b2a61a2645b8fca3506d7bd7084af9d90454288))


## v0.93.3 (2026-12-05)

### Bug Fixes

- **ship-run**: A Codex run waits on its subagents with wait_agent inside the turn
  ([#1561](https://github.com/Gharib89/skills/pull/1561),
  [`d020645`](https://github.com/Gharib89/skills/commit/d020645c251a5eeb2f689ac4df64a1e20fd88bb9))


## v0.93.2 (2026-12-05)

### Bug Fixes

- **ship-run**: Azure DevOps comment creates read back after a failed post instead of reporting it
  lost ([#1556](https://github.com/Gharib89/skills/pull/1556),
  [`eceaea3`](https://github.com/Gharib89/skills/commit/eceaea3b4c022b6c33d2461fd044400fa3331714))


## v0.93.1 (2026-12-05)

### Chores

- **standards**: A gate ties each mktemp under skills/ to its trap, and the shell standards state
  the Git floor ([#1557](https://github.com/Gharib89/skills/pull/1557),
  [`e964763`](https://github.com/Gharib89/skills/commit/e964763ea037bd91a32b09e590b5e3744e54b58c))


## v0.93.0 (2026-12-05)

### Features

- **ship-run**: The review loop re-reads the PR body after each push and reads the host head through
  poll-pr --sha ([#1558](https://github.com/Gharib89/skills/pull/1558),
  [`7f9ceb6`](https://github.com/Gharib89/skills/commit/7f9ceb66f7756056945e5d8d4e43d55bc1ef2a09))


## v0.92.2 (2026-12-05)

### Chores

- **live-run**: Ship-live-run proves Claude Code and Codex reach the same gates
  ([#1554](https://github.com/Gharib89/skills/pull/1554),
  [`e04de77`](https://github.com/Gharib89/skills/commit/e04de77805e096b7a63a27d91b7953ecc833962c))


## v0.92.1 (2026-12-04)

### Bug Fixes

- **ship-run**: Preflight's skill repair line links .agents/skills and installs for both agents
  ([#1555](https://github.com/Gharib89/skills/pull/1555),
  [`0779ce7`](https://github.com/Gharib89/skills/commit/0779ce79f2567bb7f4d2f5e5dd1dc521bb64e6fe))


## v0.92.0 (2026-12-04)

### Features

- **setup-skills**: Consumer repos install ship for Codex and get its merge-form guard hook
  ([#1551](https://github.com/Gharib89/skills/pull/1551),
  [`8f8461f`](https://github.com/Gharib89/skills/commit/8f8461ff1b553d886f90f26fa80f7a02a3dbad17))


## v0.91.0 (2026-12-04)

### Features

- **ship-run**: A resumed run re-enters through /ship-run <n> --resume
  ([#1547](https://github.com/Gharib89/skills/pull/1547),
  [`eecb03f`](https://github.com/Gharib89/skills/commit/eecb03f9725b07f968c5c451282b0ac6fdeafd35))


## v0.90.0 (2026-12-04)

### Features

- **ship-run**: Move code-review to 58af1d7 and setup-matt-pocock-skills to the same head
  ([#1546](https://github.com/Gharib89/skills/pull/1546),
  [`15a01bd`](https://github.com/Gharib89/skills/commit/15a01bd5e3656549b5bd862ab98afcc69f989835))


## v0.89.0 (2026-12-04)

### Features

- **ship-run**: A Codex run stops at the merge gate and checks its sandbox first
  ([#1544](https://github.com/Gharib89/skills/pull/1544),
  [`9cc9d7f`](https://github.com/Gharib89/skills/commit/9cc9d7f4f80aeb85f4aa007c3fb2fb2f51d47f9c))


## v0.88.0 (2026-12-04)

### Features

- **ship-run**: Ship-run prose names tools by role, enforced by the runtime map test
  ([#1543](https://github.com/Gharib89/skills/pull/1543),
  [`9570080`](https://github.com/Gharib89/skills/commit/9570080e2eb6d83f08751b009c20edd0c47c99d2))


## v0.87.0 (2026-12-04)

### Features

- **ship-run**: Ship-run installs for Codex and its merge-form guard runs there
  ([#1542](https://github.com/Gharib89/skills/pull/1542),
  [`1a913d0`](https://github.com/Gharib89/skills/commit/1a913d0e495cdfc1fd28dc3fee2f2000eb3b8276))


## v0.86.0 (2026-12-04)

### Features

- **ship-run**: Merge refusals carry their remedy, and the always-read prose keeps one copy per rule
  ([#1539](https://github.com/Gharib89/skills/pull/1539),
  [`03f2761`](https://github.com/Gharib89/skills/commit/03f2761bc7cdd5d32b5f6a9090240c6cf1e90130))


## v0.85.0 (2026-12-03)

### Features

- **ship-run**: Runtime map and runtime detection in ship-run's scripts
  ([#1535](https://github.com/Gharib89/skills/pull/1535),
  [`644fe56`](https://github.com/Gharib89/skills/commit/644fe56554ca6e9c28a552ac2f50356ccea2d713))


## v0.84.0 (2026-12-03)

### Features

- **ship-run**: A review round covers only the commit it reviewed, inside the call cap, under one
  stop grammar ([#1531](https://github.com/Gharib89/skills/pull/1531),
  [`4f1739c`](https://github.com/Gharib89/skills/commit/4f1739ccd265b83eb4f112f306bf673c41a53378))


## v0.83.0 (2026-12-03)

### Features

- **ship-run**: One clean-gate predicate decides every merge
  ([#1521](https://github.com/Gharib89/skills/pull/1521),
  [`f153ecf`](https://github.com/Gharib89/skills/commit/f153ecfcd2f12755f1b082ac25432c5dc3461c25))


## v0.82.0 (2026-12-03)

### Features

- **ship-run**: Stop and retry once a subagent call past its time limit
  ([#1517](https://github.com/Gharib89/skills/pull/1517),
  [`785eb4f`](https://github.com/Gharib89/skills/commit/785eb4fa3aed885aa7ee446cba0a85a46de75b68))


## v0.81.2 (2026-12-03)

### Bug Fixes

- **ship-run**: Grade PR threads and claims by author, not a pasted marker
  ([#1516](https://github.com/Gharib89/skills/pull/1516),
  [`64b5abf`](https://github.com/Gharib89/skills/commit/64b5abfc3c817d75185f536c7144f664f195054d))


## v0.81.1 (2026-12-03)

### Documentation

- **ship-run**: Run a test subset through the parallel runner, and correct the runner's CPU claim
  ([#1515](https://github.com/Gharib89/skills/pull/1515),
  [`b672cb9`](https://github.com/Gharib89/skills/commit/b672cb91c643a285a0d7211cc685d88b19b1e340))


## v0.81.0 (2026-12-02)

### Features

- **ship-run**: First prose cut, and each phase flip names the reference to re-read
  ([#1512](https://github.com/Gharib89/skills/pull/1512),
  [`10385bb`](https://github.com/Gharib89/skills/commit/10385bb354e03a181ab6a938a88718e716b34ae9))


## v0.80.0 (2026-12-02)

### Features

- **ship-run**: Preserve unsaved work during cleanup
  ([#1501](https://github.com/Gharib89/skills/pull/1501),
  [`e205fa6`](https://github.com/Gharib89/skills/commit/e205fa638a836944a4b2f352ffa4a176bccfa2eb))


## v0.79.0 (2026-12-02)

### Features

- **ship-run**: Ci-wait saves its answer, the unattended hand-back carries the gate summary, and
  writers refuse stray trigger phrases ([#1502](https://github.com/Gharib89/skills/pull/1502),
  [`fbdd78c`](https://github.com/Gharib89/skills/commit/fbdd78cc37bf1b29022829decb68c78e831f86bc))


## v0.78.2 (2026-12-02)

### Bug Fixes

- **ship-run**: Azure DevOps PR writes go through a file and report their HTTP status
  ([#1498](https://github.com/Gharib89/skills/pull/1498),
  [`e64765b`](https://github.com/Gharib89/skills/commit/e64765ba7a0c2dfae250327641d3587bbc7c83cb))


## v0.78.1 (2026-12-02)

### Documentation

- **ship-run**: Read a failing file from the full rung's last lines and rerun only it
  ([#1495](https://github.com/Gharib89/skills/pull/1495),
  [`abdbe27`](https://github.com/Gharib89/skills/commit/abdbe275ae018b05f2b394683787d396c291ddf2))


## v0.78.0 (2026-12-01)

### Features

- **ship-run**: Read every section through one helper, refuse a git without merge-tree --write-tree
  ([#1491](https://github.com/Gharib89/skills/pull/1491),
  [`d327517`](https://github.com/Gharib89/skills/commit/d32751707bbb301877f43d3390fe1a81300e4d90))


## v0.77.0 (2026-11-29)

### Features

- **super-agent**: A quota check decides each Codex review request, with per-instance quota floors
  ([#1441](https://github.com/Gharib89/skills/pull/1441),
  [`b87d988`](https://github.com/Gharib89/skills/commit/b87d9881688b2c83bd7d6e2fc79eabd1338e6702))


## v0.76.0 (2026-11-28)

### Features

- **super-agent**: A thread waiting on its own background work counts as running, timed by
  --wait-window ([#1440](https://github.com/Gharib89/skills/pull/1440),
  [`9cfa336`](https://github.com/Gharib89/skills/commit/9cfa336826be2224c377b5bf50bfdff325da467f))


## v0.75.4 (2026-11-27)

### Bug Fixes

- **ship-run**: Preflight reads a merged closing PR and a bare claim as stale state
  ([#1429](https://github.com/Gharib89/skills/pull/1429),
  [`56632c4`](https://github.com/Gharib89/skills/commit/56632c47136241d0536c6387aaa720ffe414537d))


## v0.75.3 (2026-11-26)

### Bug Fixes

- **ship-run**: Refuse a merge call in any form but the bare one
  ([#1426](https://github.com/Gharib89/skills/pull/1426),
  [`190b375`](https://github.com/Gharib89/skills/commit/190b3756a5eea63a837cfa94e3ea3e0fb5294589))


## v0.75.2 (2026-11-24)

### Bug Fixes

- **ship-run**: A read cut at its limit is never graded as answered
  ([#1411](https://github.com/Gharib89/skills/pull/1411),
  [`e64ef9b`](https://github.com/Gharib89/skills/commit/e64ef9b5a060ce07154847f809fc16c79b3ab6b0))


## v0.75.1 (2026-11-24)

### Bug Fixes

- **ship-run**: Context-discipline names the cleanup none branch
  ([#1410](https://github.com/Gharib89/skills/pull/1410),
  [`46a6137`](https://github.com/Gharib89/skills/commit/46a6137cfca73b67210344003f6e38e54c733eb1))


## v0.75.0 (2026-11-24)

### Features

- **ship-run**: Move find-docs to 9169e8b ([#1407](https://github.com/Gharib89/skills/pull/1407),
  [`6510e22`](https://github.com/Gharib89/skills/commit/6510e22c0f295ca74c31c6639fcb947290f1c0b3))


## v0.74.1 (2026-11-24)

### Bug Fixes

- **ship-run**: The Azure DevOps CI read keeps a policy and a status of one name apart
  ([#1404](https://github.com/Gharib89/skills/pull/1404),
  [`3b228ce`](https://github.com/Gharib89/skills/commit/3b228ce8616b6e8c4741b42ced53183f3ad073bf))


## v0.74.0 (2026-11-24)

### Features

- **ship-run**: A waiver admission records a delegated ruler's ruling, so a super-agent waiver can
  merge ([#1403](https://github.com/Gharib89/skills/pull/1403),
  [`eaedced`](https://github.com/Gharib89/skills/commit/eaedced7276896991fa6d3d5f6c417143a556c26))


## v0.73.0 (2026-11-24)

### Features

- **ship-run**: Preflight refuses invalid reviewer fields, and ci-wait ends at its cap
  ([#1401](https://github.com/Gharib89/skills/pull/1401),
  [`d2c147a`](https://github.com/Gharib89/skills/commit/d2c147ae9a43ff15384d489e1e9b15cc2bf348d0))


## v0.72.1 (2026-11-24)

### Bug Fixes

- **ship-run**: One clean gate evaluator for clean, summary and admit
  ([#1373](https://github.com/Gharib89/skills/pull/1373),
  [`8f11a73`](https://github.com/Gharib89/skills/commit/8f11a732942848f2ef0de07b2072ac678c5ee6f9))


## v0.72.0 (2026-11-24)

### Features

- **ship-run**: Rename the ship skill to ship-run, out from under the built-in /ship
  ([#1371](https://github.com/Gharib89/skills/pull/1371),
  [`9fe9dba`](https://github.com/Gharib89/skills/commit/9fe9dbaaf7f1d25de4983b595a3a1eab173d6346))


## v0.71.3 (2026-11-24)

### Refactoring

- **ship**: Remove the dead gating case, duplicate parser assertions and the identical body write
  ([#1365](https://github.com/Gharib89/skills/pull/1365),
  [`25b4163`](https://github.com/Gharib89/skills/commit/25b41633d9d39586b4f7a83c12869d4aced3f139))


## v0.71.2 (2026-11-24)

### Bug Fixes

- **ship**: Hand-back removes the agent label before it releases the claim
  ([#1360](https://github.com/Gharib89/skills/pull/1360),
  [`7469cb8`](https://github.com/Gharib89/skills/commit/7469cb8373f552920e5c791977dfc1c11192649c))


## v0.71.1 (2026-11-23)

### Bug Fixes

- **ship**: The GitHub CI read keeps every check and refuses a malformed row
  ([#1362](https://github.com/Gharib89/skills/pull/1362),
  [`6e1c063`](https://github.com/Gharib89/skills/commit/6e1c06396e8fb7f0d9a36b4f37e5b70b451015e2))


## v0.71.0 (2026-11-23)

### Features

- **ship**: Cleanup removes only the run's own worktree and branch
  ([#1349](https://github.com/Gharib89/skills/pull/1349),
  [`8d88edc`](https://github.com/Gharib89/skills/commit/8d88edc7965af758e3c168add14e8693eebea212))


## v0.70.2 (2026-11-23)

### Bug Fixes

- **ship**: Merge checks the gated head against the freshly fetched PR target
  ([#1350](https://github.com/Gharib89/skills/pull/1350),
  [`45b779a`](https://github.com/Gharib89/skills/commit/45b779addd4691c5f06133e8e52d6b82bbd026d1))


## v0.70.1 (2026-11-23)

### Bug Fixes

- **ship**: The clean gate holds a PR that changes the ship profile
  ([#1351](https://github.com/Gharib89/skills/pull/1351),
  [`8bd1ec1`](https://github.com/Gharib89/skills/commit/8bd1ec1656f3bd990785b703f19522451debb0bc))


## v0.70.0 (2026-11-23)

### Features

- **ship**: Preflight stops pruning worktrees
  ([#1348](https://github.com/Gharib89/skills/pull/1348),
  [`38f015d`](https://github.com/Gharib89/skills/commit/38f015de7a8b91e61d56118061eed3fc739bd110))


## v0.69.2 (2026-11-21)

### Bug Fixes

- **ship**: Isolate adopts only the branch shape cleanup removes
  ([#1326](https://github.com/Gharib89/skills/pull/1326),
  [`6c89713`](https://github.com/Gharib89/skills/commit/6c89713712764472b53cdc4885f64ebede76c42f))


## v0.69.1 (2026-11-19)

### Bug Fixes

- **ship**: Cleanup finds the run's worktree by its branch, not its folder name
  ([#1308](https://github.com/Gharib89/skills/pull/1308),
  [`6e1f273`](https://github.com/Gharib89/skills/commit/6e1f27389ca1cd7e30694aae702e1a5cdbd46d50))


## v0.69.0 (2026-11-19)

### Features

- **ship**: Preflight stays silent about a personal skill copy identical to the project copy
  ([#1305](https://github.com/Gharib89/skills/pull/1305),
  [`9bad43e`](https://github.com/Gharib89/skills/commit/9bad43e431e692898252a8597c2d857533c1e6c1))


## v0.68.0 (2026-11-18)

### Features

- **ship**: A script checks the Carry: files against the main checkout at the phase 5 gate
  ([#1275](https://github.com/Gharib89/skills/pull/1275),
  [`04d36dd`](https://github.com/Gharib89/skills/commit/04d36dde6fb793955120ea4b440de450495854ae))


## v0.67.0 (2026-11-16)

### Features

- **ship**: SKILL.md carries the run contract the launch brief repeats
  ([#1269](https://github.com/Gharib89/skills/pull/1269),
  [`79168d3`](https://github.com/Gharib89/skills/commit/79168d39009b43c0b55c0809372f50790d332f5f))


## v0.66.3 (2026-11-16)

### Refactoring

- **ship**: Point at script refusals instead of restating them, and cap the always-read prose at
  16,000 words ([#1264](https://github.com/Gharib89/skills/pull/1264),
  [`714398d`](https://github.com/Gharib89/skills/commit/714398d04917166d71d36ffe4f3e386567f1c0ca))


## v0.66.2 (2026-11-16)

### Refactoring

- **ship**: Move one-branch sections out of the always-read set and lower the prose cap to 17,000
  ([#1263](https://github.com/Gharib89/skills/pull/1263),
  [`7abaf82`](https://github.com/Gharib89/skills/commit/7abaf8212c500e7c87ea6ef4d5ec31f4732515da))


## v0.66.1 (2026-11-16)

### Refactoring

- **ship**: Give each phase rule one home in the always-read set and lower the prose cap to 17,500
  ([#1262](https://github.com/Gharib89/skills/pull/1262),
  [`87606f1`](https://github.com/Gharib89/skills/commit/87606f1d22ca7a91b74b364e2639ff855594a59f))


## v0.66.0 (2026-11-16)

### Features

- **ship**: Rework asks if a PR is still wanted, triage re-grades nits, rounds report their growth,
  titles state the outcome ([#1261](https://github.com/Gharib89/skills/pull/1261),
  [`27bc563`](https://github.com/Gharib89/skills/commit/27bc563c5cfad8a2847cbff630d1d28fdeaad648))


## v0.65.0 (2026-11-16)

### Features

- **ship**: Every comment a ship run posts ends with a visible ship line
  ([#1259](https://github.com/Gharib89/skills/pull/1259),
  [`3c0b123`](https://github.com/Gharib89/skills/commit/3c0b12312115a5a7ed163d2d4826308f086d20bf))


## v0.64.0 (2026-11-16)

### Features

- **ship,super-agent**: Close 7 owes a local review after a capped, docs-only or not-landed round
  ([#1257](https://github.com/Gharib89/skills/pull/1257),
  [`70de341`](https://github.com/Gharib89/skills/commit/70de3412c658fb54b9e706f249aa1264ff6e76cc))


## v0.63.0 (2026-11-15)

### Features

- **ship**: The agent runs the PR create as its own Bash call
  ([#1247](https://github.com/Gharib89/skills/pull/1247),
  [`f9e9cac`](https://github.com/Gharib89/skills/commit/f9e9cac4a81448f74cb210ce577a71726d0fd18e))


## v0.62.0 (2026-11-15)

### Features

- **ship**: Isolate adopts the host-launched worktree on the issue's branch
  ([#1244](https://github.com/Gharib89/skills/pull/1244),
  [`169f151`](https://github.com/Gharib89/skills/commit/169f151b28e7911dcc2eeee42cc53a7fcf3f6f7d))


## v0.61.0 (2026-11-13)

### Features

- **skills-cli**: Pin the skills CLI to 1.8.1 and move the lock to version 2
  ([#1237](https://github.com/Gharib89/skills/pull/1237),
  [`07c9d46`](https://github.com/Gharib89/skills/commit/07c9d4673d5f53c5bd977e36934f304ef6296c02))


## v0.60.2 (2026-11-13)

### Refactoring

- **ship**: Cut the always-read reference load and cap its sum
  ([#1233](https://github.com/Gharib89/skills/pull/1233),
  [`b31c9ef`](https://github.com/Gharib89/skills/commit/b31c9efcf19eafec436f30f50fd028753a96f547))


## v0.60.1 (2026-11-13)

### Bug Fixes

- **ship**: ExitWorktree in the merge gate, name the issue-not-found stop, align existing PR
  ([#1232](https://github.com/Gharib89/skills/pull/1232),
  [`ec1d860`](https://github.com/Gharib89/skills/commit/ec1d8603e3243c569a8ea4f9f881455b833545b8))


## v0.60.0 (2026-11-13)

### Features

- **ship**: Merge refuses unsettled checks, a head with no admission record, and a sandbox that does
  not merge ([#1221](https://github.com/Gharib89/skills/pull/1221),
  [`990dde0`](https://github.com/Gharib89/skills/commit/990dde0ac1073f6dac7008a861783783a8ea82c4))


## v0.59.0 (2026-11-13)

### Features

- **ship**: Warn when a personal skill copy shadows a composed skill
  ([#1219](https://github.com/Gharib89/skills/pull/1219),
  [`5f3ea96`](https://github.com/Gharib89/skills/commit/5f3ea9656e7ecf44003e13ab7bc2ec60f9abe8f6))


## v0.58.3 (2026-11-12)

### Bug Fixes

- **ship**: Selection skips an issue with open sub-issues
  ([#1201](https://github.com/Gharib89/skills/pull/1201),
  [`4018285`](https://github.com/Gharib89/skills/commit/40182850a5f7897a964863db81d7e91b48e75873))


## v0.58.2 (2026-11-12)

### Chores

- **scripts**: Contract-check 14 reads shell fences, .sh and path call forms and <json> slots
  ([#1184](https://github.com/Gharib89/skills/pull/1184),
  [`d781e3c`](https://github.com/Gharib89/skills/commit/d781e3c6b62635f3b5e980065d5f5e41cbecb342))


## v0.58.1 (2026-11-12)

### Chores

- **scripts**: Lint a failed read taken as a verdict and an unpaged list read
  ([#1183](https://github.com/Gharib89/skills/pull/1183),
  [`e6b9295`](https://github.com/Gharib89/skills/commit/e6b9295f677dff4cdd6009ea57000bbc6e3578fc))


## v0.58.0 (2026-11-11)

### Features

- **ship**: Move find-docs to 681554c, hyperframes and media-use to 3e04a59
  ([#1159](https://github.com/Gharib89/skills/pull/1159),
  [`0d23bda`](https://github.com/Gharib89/skills/commit/0d23bda846ac5abdcafdbaf51ef5307f93c7403e))


## v0.57.0 (2026-11-09)

### Features

- **ship**: Update-pr-body --drop-records rewrites a wrapped section once more
  ([#1130](https://github.com/Gharib89/skills/pull/1130),
  [`abe43df`](https://github.com/Gharib89/skills/commit/abe43df67566109693fac2ebda8e2f9678103229))


## v0.56.0 (2026-11-09)

### Features

- **ship**: Collapse long PR body sections in details blocks on GitHub
  ([#1127](https://github.com/Gharib89/skills/pull/1127),
  [`229de1e`](https://github.com/Gharib89/skills/commit/229de1efa25a46d28572f92cfd0f53c1f1639ebb))


## v0.55.0 (2026-11-06)

### Features

- **ship**: Merge gate reports the host's own protections, read-only
  ([#1108](https://github.com/Gharib89/skills/pull/1108),
  [`d7f542a`](https://github.com/Gharib89/skills/commit/d7f542abfbd01de281fddbd5a67def4133a05583))


## v0.54.3 (2026-11-06)

### Bug Fixes

- **ship**: Quote profile-schema as a string in SKILL.md metadata
  ([#1107](https://github.com/Gharib89/skills/pull/1107),
  [`e920ba2`](https://github.com/Gharib89/skills/commit/e920ba23029484b0ebaa584c38c27561ceedc090))


## v0.54.2 (2026-10-30)

### Bug Fixes

- **ship**: Cleanup finds a <type>/<slug>-<n> branch with no worktree
  ([#1066](https://github.com/Gharib89/skills/pull/1066),
  [`171ec3d`](https://github.com/Gharib89/skills/commit/171ec3dc94d9afad1d5036316951e571dc291535))


## v0.54.1 (2026-10-30)

### Bug Fixes

- **ship**: A wrong reply is corrected by a new one, never edited by hand
  ([#1064](https://github.com/Gharib89/skills/pull/1064),
  [`1a60742`](https://github.com/Gharib89/skills/commit/1a60742df527dc0b25949fd1a1d30558e1029d9a))


## v0.54.0 (2026-10-29)

### Features

- **ship**: Move code-review and codebase-design to a496f55
  ([#1052](https://github.com/Gharib89/skills/pull/1052),
  [`0490956`](https://github.com/Gharib89/skills/commit/0490956482c9d1abf1cfb6f710b707be40039cb8))


## v0.53.0 (2026-10-29)

### Features

- **ship**: A host stop stamped at the self-review's capped head lifts its hold
  ([#1051](https://github.com/Gharib89/skills/pull/1051),
  [`8e02b00`](https://github.com/Gharib89/skills/commit/8e02b006b25e9c51abffc8a2221d0adb7d287fa7))


## v0.52.0 (2026-10-29)

### Features

- **ship**: A docs-only loop end read by the local review clears the cap hold
  ([#1049](https://github.com/Gharib89/skills/pull/1049),
  [`96deef4`](https://github.com/Gharib89/skills/commit/96deef44756a5a744e1687a6a7b50828d06186fe))


## v0.51.3 (2026-10-27)

### Bug Fixes

- **ship**: The worktree guard and the Report-file name read as the harness behaves
  ([#1020](https://github.com/Gharib89/skills/pull/1020),
  [`bafc3b7`](https://github.com/Gharib89/skills/commit/bafc3b7fd55b6724f0836948267e4b254b313c77))


## v0.51.2 (2026-10-27)

### Bug Fixes

- **ship**: Revert-red and run-file skip refusals name the route out
  ([#995](https://github.com/Gharib89/skills/pull/995),
  [`fe21ab2`](https://github.com/Gharib89/skills/commit/fe21ab206de985a45437148b81e7a4ad6a6cc0cb))


## v0.51.1 (2026-10-27)

### Bug Fixes

- **ship**: Open-pr runs the repo's body check before the push
  ([#993](https://github.com/Gharib89/skills/pull/993),
  [`2c04e92`](https://github.com/Gharib89/skills/commit/2c04e92a7c45d4aee8f74f8ce87f888b35aef2b8))


## v0.51.0 (2026-10-25)

### Features

- **ship**: Run-file records plain-bullet criteria and holds the gate on an orphan not-met line
  ([#959](https://github.com/Gharib89/skills/pull/959),
  [`594783a`](https://github.com/Gharib89/skills/commit/594783af50f86d6d1409962ebd00a4b666e098b2))


## v0.50.2 (2026-10-23)

### Bug Fixes

- **ship**: Poll-pr counts the reviewer-run ceiling from the request
  ([#953](https://github.com/Gharib89/skills/pull/953),
  [`c0d358b`](https://github.com/Gharib89/skills/commit/c0d358b84b4afdd644ed3818d5e2d67211b55eba))


## v0.50.1 (2026-10-22)

### Bug Fixes

- **ship**: A round that never lands ends as not landed; the hold names the range to read
  ([#943](https://github.com/Gharib89/skills/pull/943),
  [`1294f36`](https://github.com/Gharib89/skills/commit/1294f36e03a7fb5d8092a7ea09bfd12581fa8c17))


## v0.50.0 (2026-10-22)

### Features

- **ship**: Run file holds missing criteria, stamps ran head, orders skips, proves per fix
  ([#941](https://github.com/Gharib89/skills/pull/941),
  [`48932d4`](https://github.com/Gharib89/skills/commit/48932d409a1c426a644f486bc925eade98a142ab))


## v0.49.0 (2026-10-20)

### Features

- **ship**: Refuse close 5 on unsettled criteria and add gate summary for the merge-gate lines
  ([#895](https://github.com/Gharib89/skills/pull/895),
  [`2153b02`](https://github.com/Gharib89/skills/commit/2153b029367988ef8f1e5c039ad43c124631eb0f))


## v0.48.0 (2026-10-19)

### Features

- **ship**: Past-cap review line, single slug number, next with none open
  ([#884](https://github.com/Gharib89/skills/pull/884),
  [`663da02`](https://github.com/Gharib89/skills/commit/663da026ac9d7259d0f49d1719f48676f40ca6e5))


## v0.47.4 (2026-10-18)

### Bug Fixes

- **ship**: Phase 9 names the relative merge.sh invocation
  ([#873](https://github.com/Gharib89/skills/pull/873),
  [`fdbe6e5`](https://github.com/Gharib89/skills/commit/fdbe6e50233e3b7ca7d428f6190dfd1cf4c25028))


## v0.47.3 (2026-10-18)

### Bug Fixes

- **ship**: Run-file note numbers a line under Criteria as the next entry
  ([#866](https://github.com/Gharib89/skills/pull/866),
  [`45e366b`](https://github.com/Gharib89/skills/commit/45e366b4e3412cb84a206b6ac5a7b1249ba63b79))


## v0.47.2 (2026-10-18)

### Refactoring

- Split every agent-authored file over 5,000 tokens, then gate new ones (#799)
  ([#848](https://github.com/Gharib89/skills/pull/848),
  [`0c5b31b`](https://github.com/Gharib89/skills/commit/0c5b31bb4ab1bdb0e156c422e867c2165f6d74d4))


## v0.47.1 (2026-10-18)

### Bug Fixes

- **ship**: Run-file note refuses a Criterion line out of the gate's form
  ([#859](https://github.com/Gharib89/skills/pull/859),
  [`78b3658`](https://github.com/Gharib89/skills/commit/78b365883565c09a92d06e8a71caf7c43b173df7))


## v0.47.0 (2026-10-18)

### Features

- **ship**: Checked body edits, run-file Stop grammar and note verb, and adjacent finds filed in the
  run ([#791](https://github.com/Gharib89/skills/pull/791),
  [`26106e2`](https://github.com/Gharib89/skills/commit/26106e2f863ddb96b167d4b491e430cd737172af))


## v0.46.0 (2026-10-17)

### Features

- **ship**: Unmet checkbox criteria hold the clean gate, and a re-raised declined finding caps its
  reviewer ([#790](https://github.com/Gharib89/skills/pull/790),
  [`0db4985`](https://github.com/Gharib89/skills/commit/0db4985e961d50fd0e4c9fe4cb58dba4d82f5ba2))


## v0.45.4 (2026-10-17)

### Bug Fixes

- **ship**: Answer check-pr-body --help and state prove's verbatim-word rule in run-file --help
  ([#769](https://github.com/Gharib89/skills/pull/769),
  [`1f4f441`](https://github.com/Gharib89/skills/commit/1f4f441babe7f838f002e0cf8054c0db6c833df8))


## v0.45.3 (2026-10-17)

### Bug Fixes

- Stop pipefail gates failing open on an early-exiting grep -q
  ([#761](https://github.com/Gharib89/skills/pull/761),
  [`e6c6a11`](https://github.com/Gharib89/skills/commit/e6c6a114e893c554cda1bbb8fd677df47bc91b16))


## v0.45.2 (2026-10-17)

### Bug Fixes

- **ship**: Read Codex's marker-led clean receipt as a clean round
  ([#754](https://github.com/Gharib89/skills/pull/754),
  [`cd9ab23`](https://github.com/Gharib89/skills/commit/cd9ab2388803170774c1414fde581a92ad43eecf))


## v0.45.1 (2026-10-15)

### Bug Fixes

- **ship**: Revert-red keeps runner-command words jq reads as options
  ([#715](https://github.com/Gharib89/skills/pull/715),
  [`91754cf`](https://github.com/Gharib89/skills/commit/91754cf4965380b2132856d7f04ba0a6ce7ef1bd))


## v0.45.0 (2026-10-15)

### Features

- **ship**: Run-file prove and revert-red take a runner command after --
  ([#710](https://github.com/Gharib89/skills/pull/710),
  [`385c216`](https://github.com/Gharib89/skills/commit/385c216109a0958da9e22a354b2c41de5bc2fa54))


## v0.44.0 (2026-10-15)

### Features

- **ship**: Poll-pr --brief names why a landed round closed done: false
  ([#691](https://github.com/Gharib89/skills/pull/691),
  [`1b6fc6d`](https://github.com/Gharib89/skills/commit/1b6fc6d4126cf3cdd337ab25af46b3ae1c688cd9))


## v0.43.0 (2026-10-15)

### Features

- **ship**: Close 7 takes a not-invoked stop for a fallback whose primary reviewed
  ([#689](https://github.com/Gharib89/skills/pull/689),
  [`b64d2da`](https://github.com/Gharib89/skills/commit/b64d2da07f74a8f3ca980b99fe851ac53d5158fd))


## v0.42.0 (2026-10-15)

### Features

- **ship**: PR body keeps its structure and a coloured Door line; summary keeps its content; finds
  fold, file or note ([#681](https://github.com/Gharib89/skills/pull/681),
  [`c7c8ff2`](https://github.com/Gharib89/skills/commit/c7c8ff28a54b7479c63e476bf1c6b96b90757bb0))


## v0.41.0 (2026-10-15)

### Features

- **ship**: Phase-4 evidence, fixed numbers and run choreography become judgment
  ([#679](https://github.com/Gharib89/skills/pull/679),
  [`6d33765`](https://github.com/Gharib89/skills/commit/6d337656d23bfb144acb8e9ab5555005784336b6))


## v0.40.0 (2026-10-15)

### Features

- **ship**: Mechanics cover gating calls only; direct calls, Ship notes, and a defect never holds
  the gate ([#675](https://github.com/Gharib89/skills/pull/675),
  [`9aaf1be`](https://github.com/Gharib89/skills/commit/9aaf1be800a576b118246e2882b6a899a014ab9d))


## v0.39.1 (2026-10-15)

### Bug Fixes

- **ship**: Ship_args stops its --body-file scan at --
  ([#650](https://github.com/Gharib89/skills/pull/650),
  [`946adcb`](https://github.com/Gharib89/skills/commit/946adcbefcaa6be2b25d10c771af0dc81aca8fbd))


## v0.39.0 (2026-10-15)

### Features

- **ship**: Open-pr refuses a body lacking a template heading
  ([#648](https://github.com/Gharib89/skills/pull/648),
  [`98a4531`](https://github.com/Gharib89/skills/commit/98a453110b33e8c0728c1144ccac926942784e20))


## v0.38.0 (2026-10-14)

### Features

- **ship**: Clean-gate evidence covers the PR head
  ([#645](https://github.com/Gharib89/skills/pull/645),
  [`9e1bdb7`](https://github.com/Gharib89/skills/commit/9e1bdb779f973002649eb5020f45615ab9075f66))


## v0.37.0 (2026-10-14)

### Features

- **ship**: Exclusive claims, confirmed label reads, atomic Run file init
  ([#644](https://github.com/Gharib89/skills/pull/644),
  [`61b6166`](https://github.com/Gharib89/skills/commit/61b6166639604bc8ea0787fc1a6e2ae81ac2f7d1))


## v0.36.0 (2026-10-14)

### Features

- **ship**: Bind merge to the gated head and delete only the PR's branch
  ([#642](https://github.com/Gharib89/skills/pull/642),
  [`b79a318`](https://github.com/Gharib89/skills/commit/b79a318b8edfde7896e1679b9bb6ea2981aa277b))


## v0.35.0 (2026-10-14)

### Features

- **ship**: Check callers before changing a contract, and justify a new dependency
  ([#640](https://github.com/Gharib89/skills/pull/640),
  [`6c04f11`](https://github.com/Gharib89/skills/commit/6c04f11a517ea4bcd0d09ee412b950d0c3315474))


## v0.34.0 (2026-10-14)

### Features

- **ship**: Move find-docs to 3131245 ([#639](https://github.com/Gharib89/skills/pull/639),
  [`b67df06`](https://github.com/Gharib89/skills/commit/b67df064a12356b4381e93b4b4fe5556e6613808))


## v0.33.0 (2026-10-13)

### Features

- **ship**: Close 3 records a late Verification result on a closed phase 3
  ([#629](https://github.com/Gharib89/skills/pull/629),
  [`5d7eb9e`](https://github.com/Gharib89/skills/commit/5d7eb9ee37a4025eb3fa72f682c4b4600010d6fd))


## v0.32.0 (2026-10-13)

### Features

- **ship**: A rework run skips threads whose latest comment is Ship's own
  ([#628](https://github.com/Gharib89/skills/pull/628),
  [`f2bae05`](https://github.com/Gharib89/skills/commit/f2bae05e9a8446fe32e55e8d084e28df7af1ee9d))


## v0.31.1 (2026-10-12)

### Bug Fixes

- **ship**: Close 3 records a Verification the PR adds to the profile
  ([#624](https://github.com/Gharib89/skills/pull/624),
  [`493503d`](https://github.com/Gharib89/skills/commit/493503db654d65df1de92768d492293054ebdc3a))


## v0.31.0 (2026-10-12)

### Features

- **ship**: Authoritative PR comments since the head push count as rework feedback
  ([#623](https://github.com/Gharib89/skills/pull/623),
  [`04b6d24`](https://github.com/Gharib89/skills/commit/04b6d244eec413c62881a17707a15a6406982b5b))


## v0.30.0 (2026-10-12)

### Features

- **ship**: Rework a merge-gate PR from its open threads and invocation text
  ([#622](https://github.com/Gharib89/skills/pull/622),
  [`c7c6fa7`](https://github.com/Gharib89/skills/commit/c7c6fa7605fce1047463724691a8851f0cc454d9))


## v0.29.0 (2026-10-12)

### Features

- **ship**: Read-issue marks comment writers; only they supersede the body
  ([#617](https://github.com/Gharib89/skills/pull/617),
  [`608b6ad`](https://github.com/Gharib89/skills/commit/608b6adf5272c12b368dac2d433fdddd1d3ca931))


## v0.28.0 (2026-10-12)

### Features

- **ship**: Compose codebase-design, which tdd calls
  ([#615](https://github.com/Gharib89/skills/pull/615),
  [`80f9fec`](https://github.com/Gharib89/skills/commit/80f9feca2b70399eab31f134a31da56ab1d9bea0))


## v0.27.0 (2026-10-12)

### Features

- **setup-skills**: Lower-the-bar convention, needs-split shape, frontmatter lint
  ([#610](https://github.com/Gharib89/skills/pull/610),
  [`2450c04`](https://github.com/Gharib89/skills/commit/2450c046db1d57b77387e24b275eeef70d34f906))


## v0.26.0 (2026-10-12)

### Features

- **ship**: Keep the Run file under the XDG state dir, outside every checkout
  ([#602](https://github.com/Gharib89/skills/pull/602),
  [`86a91b7`](https://github.com/Gharib89/skills/commit/86a91b72a98acc0efbca6692d6d71ec160459d40))


## v0.25.1 (2026-10-12)

### Bug Fixes

- **ship**: Name the phase-7 local review's Report file
  ([#599](https://github.com/Gharib89/skills/pull/599),
  [`0d96d44`](https://github.com/Gharib89/skills/commit/0d96d448cc80120d960130ccd3900fb83ecb7972))


## v0.25.0 (2026-10-12)

### Features

- **ship**: Loop the phase-4 self-review up to a profile-set cap
  ([#598](https://github.com/Gharib89/skills/pull/598),
  [`ee54529`](https://github.com/Gharib89/skills/commit/ee545296828d962f6420723a8039ec779a0c4fdc))


## v0.24.3 (2026-10-12)

### Bug Fixes

- Four owned skills stop contradicting what they compose
  ([#594](https://github.com/Gharib89/skills/pull/594),
  [`d19612f`](https://github.com/Gharib89/skills/commit/d19612f98f85e5ea98cb1bac0d3d34be5d94d2b0))


## v0.24.2 (2026-10-11)

### Bug Fixes

- **ship**: Review-loop.md names the brief thread row's fields
  ([#592](https://github.com/Gharib89/skills/pull/592),
  [`6fa6a6c`](https://github.com/Gharib89/skills/commit/6fa6a6cef343739e3890d07a7dcbc9a08aaadf71))


## v0.24.1 (2026-10-11)

### Bug Fixes

- **ship**: Gate clean admits a path-filtered leg No-checks legal: allows
  ([#591](https://github.com/Gharib89/skills/pull/591),
  [`497d467`](https://github.com/Gharib89/skills/commit/497d46734b6aeb7dfd0c09572428d5a434c1fe6f))


## v0.24.0 (2026-10-11)

### Features

- **ship**: Attended runs enter isolate's worktree under .claude/worktrees
  ([#585](https://github.com/Gharib89/skills/pull/585),
  [`853a11e`](https://github.com/Gharib89/skills/commit/853a11e5fea8d592c13b506f36f86eb942e5d163))


## v0.23.0 (2026-10-11)

### Features

- **ship**: Run-file init refuses a Verification heading with a result word as a later field
  ([#577](https://github.com/Gharib89/skills/pull/577),
  [`e115a06`](https://github.com/Gharib89/skills/commit/e115a06f2d1077244b24aa04630675ca384e45aa))


## v0.22.3 (2026-10-11)

### Bug Fixes

- **ship**: Skip 3 settles pending verifications as n/a
  ([#573](https://github.com/Gharib89/skills/pull/573),
  [`7f77605`](https://github.com/Gharib89/skills/commit/7f77605d59e08a80b43f50be5942d4108a3b9580))


## v0.22.2 (2026-10-11)

### Bug Fixes

- **ship**: Name the not-landed round in phase 7, drop repo-local ADR numbers, cut dead lines
  ([#572](https://github.com/Gharib89/skills/pull/572),
  [`0f925b9`](https://github.com/Gharib89/skills/commit/0f925b9869253d937905ff9aa0b1b4f6003f313a))


## v0.22.1 (2026-10-10)

### Bug Fixes

- **ship**: A not landed stop owes the fallback when a later round never lands
  ([#552](https://github.com/Gharib89/skills/pull/552),
  [`aa67eff`](https://github.com/Gharib89/skills/commit/aa67eff381ada245a5effc8a370aaf330e8f5831))


## v0.22.0 (2026-10-10)

### Features

- **ship**: An --inline tier of the small lane that merges on a clean gate
  ([#550](https://github.com/Gharib89/skills/pull/550),
  [`95656ce`](https://github.com/Gharib89/skills/commit/95656ceb1d42ebdf4b3611f96ff775e770668ae0))


## v0.21.2 (2026-10-10)

### Bug Fixes

- **ship**: Create all ten phase tasks at init so the human sees what is left
  ([#549](https://github.com/Gharib89/skills/pull/549),
  [`736ca51`](https://github.com/Gharib89/skills/commit/736ca51dc971db70f1c93d25741212c5ddbe3586))


## v0.21.1 (2026-10-10)

### Bug Fixes

- **ship**: Remove an Azure DevOps tag through invoke wit/$batch, so a PAT-only session can (#540)
  ([#543](https://github.com/Gharib89/skills/pull/543),
  [`96a28db`](https://github.com/Gharib89/skills/commit/96a28dbc3febdd1b1eb6e7f965ab0d20ade3ac2f))


## v0.21.0 (2026-10-10)

### Features

- **ship**: A fallback reviewer also stands in for a primary capped with findings
  ([#534](https://github.com/Gharib89/skills/pull/534),
  [`da3acb0`](https://github.com/Gharib89/skills/commit/da3acb05d00fee258e13850b566ba89a5764a1d9))


## v0.20.0 (2026-10-10)

### Features

- **ship**: Move find-docs to 522c4db ([#532](https://github.com/Gharib89/skills/pull/532),
  [`0c7d869`](https://github.com/Gharib89/skills/commit/0c7d869fe95f147ef7e034e8e2937956862e974d))


## v0.19.0 (2026-10-08)

### Bug Fixes

- **ship**: Read the reviewer's workflow runs unfiltered so a live run is seen
  ([#522](https://github.com/Gharib89/skills/pull/522),
  [`a16a3f2`](https://github.com/Gharib89/skills/commit/a16a3f26027c491208243f699092d17950f1a9b9))

- **ship**: Run-file guards answer tooling when grep itself fails (#495)
  ([#498](https://github.com/Gharib89/skills/pull/498),
  [`d9e1561`](https://github.com/Gharib89/skills/commit/d9e1561a20de8f9d120f196ec31c6c4aa84d7107))

### Features

- **ship**: End host review rounds on a docs-only fix and prove round fixes once
  ([#525](https://github.com/Gharib89/skills/pull/525),
  [`a07bbe6`](https://github.com/Gharib89/skills/commit/a07bbe6bea7b6e6dfd61d0e511ac20248dee07f5))

- **ship**: Grade a reviewer run still live at the ceiling still-running, not infra-error
  ([#497](https://github.com/Gharib89/skills/pull/497),
  [`620c6d5`](https://github.com/Gharib89/skills/commit/620c6d5962e913620a9d4df54b965707cc612683))

- **ship**: Merge on a clean gate in repos that opt in
  ([#501](https://github.com/Gharib89/skills/pull/501),
  [`3d7d8c2`](https://github.com/Gharib89/skills/commit/3d7d8c2d517d558298f6c855dbb8b5a9751dd259))

- **ship**: Move code-review and tdd to f3fc563
  ([#508](https://github.com/Gharib89/skills/pull/508),
  [`16646c2`](https://github.com/Gharib89/skills/commit/16646c25737c6b151cee4433afe2bba838d5a09e))

- **ship**: Read native Codex review as a third on-request reviewer
  ([#513](https://github.com/Gharib89/skills/pull/513),
  [`e7b6598`](https://github.com/Gharib89/skills/commit/e7b65987e2400571eb9fa790e46227b79f323922))

- **ship**: State each rule once and keep unmet criteria verbatim
  ([#515](https://github.com/Gharib89/skills/pull/515),
  [`c923bb4`](https://github.com/Gharib89/skills/commit/c923bb4f493ac13c8883a7328c440e3620ea9f5f))

- **ship**: Write the red and probe evidence lines from the mechanics that ran them
  ([#521](https://github.com/Gharib89/skills/pull/521),
  [`86ba015`](https://github.com/Gharib89/skills/commit/86ba015e963032bd921ccf56a5e1ac93909f9f50))


## v0.18.0 (2026-10-06)

### Features

- **ship**: Self-review gates what reviewers keep catching
  ([#494](https://github.com/Gharib89/skills/pull/494),
  [`5ffa640`](https://github.com/Gharib89/skills/commit/5ffa64042668f61e455249374dc6c221c10ae348))


## v0.17.0 (2026-10-06)

### Features

- **ship**: A durable run record, capped waits and answers from what the profile names
  ([#491](https://github.com/Gharib89/skills/pull/491),
  [`58c0da4`](https://github.com/Gharib89/skills/commit/58c0da48c47220a26296b2da6f122a96346723a3))


## v0.16.6 (2026-10-05)

### Bug Fixes

- **ship**: Gate the retro's mechanical review findings
  ([#482](https://github.com/Gharib89/skills/pull/482),
  [`0c689e8`](https://github.com/Gharib89/skills/commit/0c689e8e731cc86b56bc2c28035c0e609183563a))


## v0.16.5 (2026-10-05)

### Bug Fixes

- **ship**: Count a criterion's throwaway probe PR as verification scaffolding
  ([#481](https://github.com/Gharib89/skills/pull/481),
  [`7f36cf8`](https://github.com/Gharib89/skills/commit/7f36cf8975b244dfd1194f7b319d83a0a1fcaf91))


## v0.16.4 (2026-10-03)

### Bug Fixes

- **ship**: The merge gate closes phase 9 in both lanes
  ([#466](https://github.com/Gharib89/skills/pull/466),
  [`054e04a`](https://github.com/Gharib89/skills/commit/054e04a9e4ee52f45aabd382c04661ddcd962146))


## v0.16.3 (2026-10-03)

### Bug Fixes

- **ship**: Read-pr carries the PR's draft flag on both hosts
  ([#460](https://github.com/Gharib89/skills/pull/460),
  [`9a57b5c`](https://github.com/Gharib89/skills/commit/9a57b5c2d50f0ec34d4a57aa0f58713d3fe6d40f))


## v0.16.2 (2026-10-03)

### Bug Fixes

- **ship**: One argument check and login rule; ADO removes a non-last tag
  ([#457](https://github.com/Gharib89/skills/pull/457),
  [`551b658`](https://github.com/Gharib89/skills/commit/551b65883a800b9025fc291bc1c5013ae39fcca8))


## v0.16.1 (2026-10-03)

### Bug Fixes

- **ship**: Count only the target reviewer's request events in request-review
  ([#455](https://github.com/Gharib89/skills/pull/455),
  [`4cc742e`](https://github.com/Gharib89/skills/commit/4cc742e56438093df629ad0d745c16de773ef1c5))


## v0.16.0 (2026-10-02)

### Features

- **ship**: Section surgery keeps <details> records intact
  ([#450](https://github.com/Gharib89/skills/pull/450),
  [`ff1b53a`](https://github.com/Gharib89/skills/commit/ff1b53a60749387a90836230484359d91e0db6e9))


## v0.15.2 (2026-10-02)

### Documentation

- Name the lock as the skill inventory, group the glossary, and hold hard-wrapped prose to 80
  columns ([#447](https://github.com/Gharib89/skills/pull/447),
  [`97cd290`](https://github.com/Gharib89/skills/commit/97cd290a2908d0b96d1b39b7766bbb667ebf11af))


## v0.15.1 (2026-10-02)

### Bug Fixes

- **ship**: Request-review reads a round in flight as landed
  ([#446](https://github.com/Gharib89/skills/pull/446),
  [`a2146b0`](https://github.com/Gharib89/skills/commit/a2146b09bdee6386e53af3307d1dadf423793c45))


## v0.15.0 (2026-10-02)

### Features

- The lock decides the skill set, and each check and tool message points to the way forward
  ([#443](https://github.com/Gharib89/skills/pull/443),
  [`4af91bb`](https://github.com/Gharib89/skills/commit/4af91bbc5c913ef958d6d591e961133dfc279fbf))


## v0.14.2 (2026-09-30)

### Bug Fixes

- **ship**: Nested adapter calls survive RETURN traps; encoded PR lookup; token off argv; installer
  -f; capped base-fresh log ([#428](https://github.com/Gharib89/skills/pull/428),
  [`7266a14`](https://github.com/Gharib89/skills/commit/7266a14449df72012123eb22b543ced26f596ff4))


## v0.14.1 (2026-09-30)

### Bug Fixes

- **ship**: Let the test suite shorten ci-wait's no-checks grace
  ([#421](https://github.com/Gharib89/skills/pull/421),
  [`2589a67`](https://github.com/Gharib89/skills/commit/2589a67edfe628d0554c5986f13f0aa2b03590af))


## v0.14.0 (2026-09-30)

### Features

- **ship**: Run the suite in parallel and show every refusal
  ([#417](https://github.com/Gharib89/skills/pull/417),
  [`f0510d0`](https://github.com/Gharib89/skills/commit/f0510d0927f3cb7fa0788cb1ca428cf97f6dabed))


## v0.13.0 (2026-09-29)

### Features

- **ship**: Move tdd and triage to d81f3a1 and retire CONTEXT.md for GLOSSARY.md
  ([#411](https://github.com/Gharib89/skills/pull/411),
  [`4ad593d`](https://github.com/Gharib89/skills/commit/4ad593dbc393d2e5d15046018cb9c8c98c9d2573))


## v0.12.0 (2026-09-29)

### Features

- **ship**: Ci-wait and poll-pr grade the latest check run on the expected head
  ([#397](https://github.com/Gharib89/skills/pull/397),
  [`8f4c95d`](https://github.com/Gharib89/skills/commit/8f4c95d8f8188909172ae4774379b27317754329))


## v0.11.6 (2026-09-29)

### Bug Fixes

- **ship**: Run-file open refuses a phase over an earlier one never flipped
  ([#392](https://github.com/Gharib89/skills/pull/392),
  [`4d9c292`](https://github.com/Gharib89/skills/commit/4d9c292d22749b4e445cb23344e11b506d855bbe))


## v0.11.5 (2026-09-28)

### Bug Fixes

- **skills**: Keep every skill self-contained, and gate it
  ([#380](https://github.com/Gharib89/skills/pull/380),
  [`76934a4`](https://github.com/Gharib89/skills/commit/76934a4d031a8f63229b3c79ea93df4d762b016e))


**The renumber to 0.x.** Every entry below predates it and keeps the number it was released under. `ship` was never publicly released, so on 2026-09-28 its version moved from 11.1.4 to 0.11.4: the old major is now the minor. The release run writes new entries above this note, counting on from 0.11.4. See [ADR 0005](https://github.com/Gharib89/skills/blob/main/docs/adr/0005-skills-stay-0x-until-public-release.md).

## v11.1.4 (2026-09-26)

### Bug Fixes

- **skills**: Prompt-audit cleanup of ship and setup-skills prose
  ([`9b84fb6`](https://github.com/Gharib89/skills/commit/9b84fb6742875c2fd9dda08f0010b31f200bb5ab))


## v11.1.3 (2026-09-26)

### Bug Fixes

- **ship**: Merge the base in once the branch is pushed, not rebase
  ([#332](https://github.com/Gharib89/skills/pull/332),
  [`5a3ecc4`](https://github.com/Gharib89/skills/commit/5a3ecc44be5d8a65fb71a753ab2616e33a450c62))


## v11.1.2 (2026-09-26)

### Bug Fixes

- **ship**: A multi-line thread lead ends in the truncation marker
  ([#330](https://github.com/Gharib89/skills/pull/330),
  [`90f2ad5`](https://github.com/Gharib89/skills/commit/90f2ad593da4bc8126e405e34b4941ea03719402))


## v11.1.1 (2026-09-26)

### Bug Fixes

- **ship**: Poll-pr --brief --full lifts a clipped thread lead
  ([#329](https://github.com/Gharib89/skills/pull/329),
  [`5e05ffc`](https://github.com/Gharib89/skills/commit/5e05ffcb565b863cffd97629147acbd85aedcd04))


## v11.1.0 (2026-09-26)

### Features

- **update-skills**: Dated branch, loop-safe installs, retired terms, readable PR body
  ([#325](https://github.com/Gharib89/skills/pull/325),
  [`ab84817`](https://github.com/Gharib89/skills/commit/ab84817eeee5d3ba3dec5c12c4f6f9eb27d66a30))


## v11.0.1 (2026-09-26)

### Bug Fixes

- **ship**: Preflight prunes only a PR's own leftover worktree
  ([#324](https://github.com/Gharib89/skills/pull/324),
  [`6a6ba9b`](https://github.com/Gharib89/skills/commit/6a6ba9b545fb52e7e4b628a246fe6dd995f5d237))


## v11.0.0 (2026-09-26)

### Bug Fixes

- **ship**: Move show-me to ca7c808 ([#319](https://github.com/Gharib89/skills/pull/319),
  [`33061b2`](https://github.com/Gharib89/skills/commit/33061b21f99791ae686b005f3055995d174f2537))

### Breaking Changes

- **ship**: Preflight refuses a consumer whose show-me is still at 6ab9013; refresh it at ca7c808.


## v10.0.0 (2026-09-26)

### Features

- **ship**: Pin composed skills and route Ship defects to the source repo
  ([#316](https://github.com/Gharib89/skills/pull/316),
  [`34c2c35`](https://github.com/Gharib89/skills/commit/34c2c35bb8f03e52a9ffbafb25734eea1f1df46e))

### Breaking Changes

- **ship**: Ship's metadata.composes entries are <owner>/<repo>#<sha>:<skill>; a consumer's composed
  skills are refreshed at those pins.


## v9.0.1 (2026-09-25)

### Refactoring

- **ship**: A prose deletion pass and the deletes-at-least-as-much rule
  ([#311](https://github.com/Gharib89/skills/pull/311),
  [`1794420`](https://github.com/Gharib89/skills/commit/1794420591f3d8cc41efd36d891771f5c51f7a65))


## v9.0.0 (2026-09-25)

### Features

- **ship**: A narrower mechanic rule and a best-effort reviewer loop
  ([#309](https://github.com/Gharib89/skills/pull/309),
  [`38fcbc5`](https://github.com/Gharib89/skills/commit/38fcbc57869018b4602888a3f2be4cf991326189))

### Breaking Changes

- **ship**: Poll-pr drops --free-round, --review-on-push and the never_queued and degraded fields,
  and gains not_reviewed.

- The phase-7 exit vocabulary the Review line and cloud-ship relay changes from converged/degraded
  to reviewed/not reviewed.


## v8.9.0 (2026-09-25)

### Features

- **ship**: A measured 200-line small lane, reviewer probes from preflight, parallel phase 4
  ([#300](https://github.com/Gharib89/skills/pull/300),
  [`38daa3f`](https://github.com/Gharib89/skills/commit/38daa3f04531f861e93e67362f4d26564f23b0f2))


## v8.8.0 (2026-09-25)

### Features

- **ship**: The Review line reports a Claude round's denied-call count
  ([#294](https://github.com/Gharib89/skills/pull/294),
  [`e5246b9`](https://github.com/Gharib89/skills/commit/e5246b91245f2f10f8ac5d42d7abe381bab2a2cd))


## v8.7.0 (2026-09-25)

### Features

- **ship**: Update-issue-body lands a tracker-issue docs-sync target after the merge
  ([#292](https://github.com/Gharib89/skills/pull/292),
  [`bd47489`](https://github.com/Gharib89/skills/commit/bd47489c43b1d696750b3efdab14efa9d6f9450f))


## v8.6.1 (2026-09-25)

### Bug Fixes

- **ship**: Trim the trailing space in host/ado.sh, and gate trailing whitespace
  ([#290](https://github.com/Gharib89/skills/pull/290),
  [`ea07543`](https://github.com/Gharib89/skills/commit/ea075437bb9e8941500c3d1eb59a838f8a9b27ee))


## v8.6.0 (2026-09-24)

### Features

- **ship**: The free-round poll closes on never_queued when the host queued no round
  ([#285](https://github.com/Gharib89/skills/pull/285),
  [`e0f8813`](https://github.com/Gharib89/skills/commit/e0f8813e4882d18ccc13826b4067423d8463a1bc))


## v8.5.3 (2026-09-24)

### Refactoring

- **ship**: The Azure DevOps adapter stops sending substantive
  ([#276](https://github.com/Gharib89/skills/pull/276),
  [`cd993fb`](https://github.com/Gharib89/skills/commit/cd993fbf93dfda05cb79b46797b217edb0616b84))


## v8.5.2 (2026-09-24)

### Documentation

- **ship**: The host contract names every per-host answer
  ([#274](https://github.com/Gharib89/skills/pull/274),
  [`d3247a2`](https://github.com/Gharib89/skills/commit/d3247a298ce489d0ce81ecdd551ed9dfee3d5cd1))


## v8.5.1 (2026-09-24)

### Bug Fixes

- **ship**: Poll-pr grades review rows above the Host seam
  ([#273](https://github.com/Gharib89/skills/pull/273),
  [`7d6791f`](https://github.com/Gharib89/skills/commit/7d6791f0c22823e8074ba6270f8451b561d134c8))


## v8.5.0 (2026-09-24)

### Features

- **ship**: An attended run in a cloud sandbox prepares it as an unattended run does
  ([#263](https://github.com/Gharib89/skills/pull/263),
  [`2101eae`](https://github.com/Gharib89/skills/commit/2101eae4be28ca49caa65dc32e47dcc817a734c4))


## v8.4.4 (2026-09-24)

### Bug Fixes

- **ship**: Read, reply to and resolve review threads in the cloud sandbox through the proxy's REST
  routes ([#261](https://github.com/Gharib89/skills/pull/261),
  [`7aaf64f`](https://github.com/Gharib89/skills/commit/7aaf64f2711fa8299a699f2eaff57cc7e6a67be2))


## v8.4.3 (2026-09-23)

### Bug Fixes

- **ship**: Admit a PR-comment quota notice under poll-pr's since rule
  ([#258](https://github.com/Gharib89/skills/pull/258),
  [`5e9bbbc`](https://github.com/Gharib89/skills/commit/5e9bbbc4d2417b72c1f3821cf00306a3487c1c52))


## v8.4.2 (2026-09-23)

### Bug Fixes

- **ship**: Read the composed show-me rather than invoking it
  ([#253](https://github.com/Gharib89/skills/pull/253),
  [`9f4c5ae`](https://github.com/Gharib89/skills/commit/9f4c5aef7db80237d8bc6706f08641a4454b68ed))


## v8.4.1 (2026-09-23)

### Bug Fixes

- **ship**: Read a Copilot review request back under the name GitHub records it as
  ([#250](https://github.com/Gharib89/skills/pull/250),
  [`35ec22b`](https://github.com/Gharib89/skills/commit/35ec22bd4063ba056c987e84139a86de295f5e32))


## v8.4.0 (2026-09-23)

### Features

- **ship**: Poll-pr and request-review take the Reviewer by name
  ([#248](https://github.com/Gharib89/skills/pull/248),
  [`ef35ae6`](https://github.com/Gharib89/skills/commit/ef35ae6b5805d05becf0aebc3abbe4857abbcbba))


## v8.3.1 (2026-09-23)

### Bug Fixes

- **ship**: A reviewer's quota refusal closes the poll and ends its loop at degraded: blocked
  ([#251](https://github.com/Gharib89/skills/pull/251),
  [`62c29e9`](https://github.com/Gharib89/skills/commit/62c29e90d098ac0e82716d53f0f45ed073db88df))


## v8.3.0 (2026-09-23)

### Features

- **ship**: A Host fake at the host seam, and the pass-through mechanics get behavioural tests
  ([#246](https://github.com/Gharib89/skills/pull/246),
  [`89cba9d`](https://github.com/Gharib89/skills/commit/89cba9dbcd97e064d16297927bc7fecfec09a676))


## v8.2.1 (2026-09-23)

### Documentation

- **ship**: Agent-facing is the one rule, subagents write their own Report files, derived-copy
  pointer rule ([#245](https://github.com/Gharib89/skills/pull/245),
  [`c3b3e89`](https://github.com/Gharib89/skills/commit/c3b3e8907859cc343442f05aad3dc4783f61b722))


## v8.2.0 (2026-09-23)

### Features

- **ship**: Comment-issue posts a comment on an existing issue on both hosts
  ([#243](https://github.com/Gharib89/skills/pull/243),
  [`e0d439f`](https://github.com/Gharib89/skills/commit/e0d439f3e73b38b5e27e6210ded4762174faac4f))


## v8.1.1 (2026-09-23)

### Bug Fixes

- **ship**: Drop dated prompt patterns found by a prompt audit
  ([`c4e475e`](https://github.com/Gharib89/skills/commit/c4e475e2d89af2ad7b81d594990ad695460c3522))


## v8.1.0 (2026-09-21)

### Features

- **ship**: The PR body states the door and the blast radius
  ([#237](https://github.com/Gharib89/skills/pull/237),
  [`5f6a870`](https://github.com/Gharib89/skills/commit/5f6a87093c08e94667b719c5a628d9375cdbeed4))


## v8.0.0 (2026-09-21)

### Bug Fixes

- **ship**: Re-stamp a skipped phase's reason and bound the role lookup
  ([#230](https://github.com/Gharib89/skills/pull/230),
  [`d25170f`](https://github.com/Gharib89/skills/commit/d25170f861ad56bb96bfe6e574fd6924cf52645c))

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
