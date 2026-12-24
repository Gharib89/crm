"""Coverage registry + Click-tree walker for the e2e gate.

`crm.cli.cli` is a `_LazyJsonAwareGroup`: `group.commands` is EMPTY until a
subcommand is loaded. A naive `.commands` recursion returns 0 leaves and the
gate would pass vacuously. The walker therefore drives the lazy loader via
`list_commands`/`get_command` with a real `click.Context`.
"""

# pyright: basic
from __future__ import annotations

import click

from crm.cli import cli

COVERED: set[str] = set()


def covers(*paths: str):
    """Stamp a test with the command path(s) it exercises. Accepts multiple so
    one lifecycle test can own several verbs (create/get/update/delete).
    """
    if not paths:
        raise ValueError("@covers requires at least one command path")

    def deco(fn):
        COVERED.update(paths)
        fn._covers = (*getattr(fn, "_covers", ()), *paths)
        return fn

    return deco


LOCAL_GROUPS = frozenset(
    {"profile", "session", "skill", "self-update", "repl", "scaffold", "completion", "examples"}
)
"""Top-level groups that touch no Web API, unit-tested elsewhere."""

LOCAL_VERBS = frozenset(
    {
        "data compare",
        "inventory diff",
        "inventory map-source",
        "inventory packages",
        "inventory verify",
        "inventory assess",
        "inventory convert",
        "inventory briefs",
        "inventory check-applied",
        "inventory compare-behavior",
        "inventory check-edit",
        "inventory readiness",
        "inventory results init",
        "inventory results record",
    }
)
"""Verbs that touch no Web API inside a group whose other verbs do, unit-tested elsewhere.

`inventory diff` compares two inventory folders on disk, `inventory map-source` reads
one and a repo, `inventory packages` reads one and its source map, `inventory verify`
reads a packages folder and a results file, `inventory assess` reads one and the
packaged rules, `inventory briefs` groups a convert output's review entries,
`inventory check-applied` reads a convert output and a repo,
`inventory compare-behavior` runs a convert output's scripts in a local Node,
`inventory check-edit` reads a script, its review briefs and a target inventory,
`inventory readiness` reads a findings file, and `inventory results init` and
`inventory results record` write a results file for a packages folder.
"""

E2E_SKIP: dict[str, str] = {}
"""D365-touching verbs that genuinely cannot be auto-e2e'd yet.

The gate forces a reason to be written down here whenever a verb is added to this map.

`workflow clone` / `import` / `delete` used to live here on the premise that the
platform rejects upserting a workflow definition via the Web API ("... created outside
the Microsoft Dynamics 365 Web application", 0x80045040). #534 disproved that: the wall
is XAML-provenance-sensitive, not target-sensitive. The platform rejects only foreign
hand-authored XAML and accepts genuine designer XAML, on both targets, so clone and
import reuse a real workflow's designer XAML and have live coverage in test_workflow.py.

`workflow activate` / `deactivate` are @covers-stamped (test_workflow.py), so they are
not in this map, but they remain data-gated: the test toggles a pre-existing draft and
skips on a bare org. They are deliberately not self-seeded: activating a throwaway clone
leaks an undeletable type=2 activation copy on on-prem v9.1 (it survives deactivate and
orphans on parent-delete, 0x80045004), so a seed-and-delete cycle cannot leave the org
clean. They run whenever a suitable draft exists (e.g. the ADR 0012 / #503 seeded
workflow). See test_workflow_activate_deactivate.
"""


def walk_commands(
    group: click.Command | None = None,
    ctx: click.Context | None = None,
    prefix: tuple[str, ...] = (),
):
    """Yield full leaf command paths ('metadata add-attribute', ...)."""
    if group is None:
        group = cli
    if ctx is None:
        ctx = click.Context(group, info_name="crm")
    if not isinstance(group, click.Group):
        yield " ".join(prefix)
        return
    for name in group.list_commands(ctx):
        sub = group.get_command(ctx, name)
        if sub is None:
            continue
        path = (*prefix, name)
        if isinstance(sub, click.Group):
            yield from walk_commands(sub, click.Context(sub, info_name=name, parent=ctx), path)
        else:
            yield " ".join(path)
