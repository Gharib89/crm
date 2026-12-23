"""Read what one work package of a convert ledger has to push as web resources (ADR 0034).

`convert` writes the patched text of each web resource and the generated OData adapter under
its ``--out`` folder and records their names, types and hashes in the ledger. This module turns
one package into the files `crm webresource push --ledger` upserts, and lists the patched forms
and ribbon diffs, which that verb does not deploy. It reads the ledger only: the file contents
are read and hashed at push time.
"""

from __future__ import annotations

from dataclasses import dataclass, replace
from pathlib import Path
from typing import Any, cast

from crm.core.inventory import InventoryError
from crm.core.inventory_applied import read_ledger
from crm.core.webresource import PushFile

_SCRIPT = 3
"""The webresourcetype of the generated adapter, a JavaScript module."""
_NOT_WEB_RESOURCES = ("form", "ribbon_diff")
"""The patched kinds a package may need that are not web resources."""


@dataclass(frozen=True)
class LedgerPackage:
    files: tuple[PushFile, ...]
    """The adapter first, so no script is updated ahead of the module it calls."""
    not_deployed: tuple[dict[str, str], ...]
    """The package's patched forms and ribbon diffs, and an adapter with no recorded name."""


def read_ledger_package(ledger_path: Path, package: str) -> LedgerPackage:
    """Read the patched components of *package* from the ledger at *ledger_path*.

    A component patched by several rules has one entry per rule and one patched file.

    Raises:
        InventoryError: the ledger is unreadable, malformed or made before it recorded web
            resource types, or it holds no entry for *package*.
    """
    ledger = read_ledger(ledger_path)
    root = ledger_path.parent.resolve()

    def malformed(what: str) -> InventoryError:
        return InventoryError(f"{ledger_path}: {what}")

    def mapping(owner: dict[str, Any], field: str) -> dict[str, Any]:
        value = owner.get(field, {})
        if not isinstance(value, dict):
            raise malformed(f"{field} must be an object")
        return cast(dict[str, Any], value)

    def text(owner: dict[str, Any], field: str) -> str:
        value = owner.get(field)
        if not isinstance(value, str) or not value:
            raise malformed(f"{field} must be a non-empty string, got {value!r}")
        try:
            value.encode()
        except UnicodeEncodeError as exc:
            raise malformed(f"{field} {value!r} is not valid Unicode text: {exc}") from exc
        return value

    def locate(rel: str) -> Path:
        if "\0" in rel:
            raise malformed(f"{rel!r} names no file in the ledger's folder: it holds a NUL")
        try:
            path = (root / rel).resolve()
        except OSError as exc:
            raise malformed(f"{rel!r} names no file in the ledger's folder: {exc}") from exc
        if not path.is_relative_to(root):
            raise malformed(f"{rel!r} is outside the ledger's folder")
        return path

    entries = [
        e for e in cast(list[dict[str, Any]], ledger["entries"]) if e.get("package") == package
    ]
    if not entries:
        raise malformed(f"no entry for the work package {package!r}")
    files: dict[str, PushFile] = {}
    not_deployed: list[dict[str, str]] = []
    adapter_name: str | None = None
    adapters = mapping(ledger, "adapters")
    if package in adapters:
        adapter = mapping(adapters, package)
        rel, sha = text(adapter, "file"), text(adapter, "sha256")
        if "web_resource" in adapter:
            adapter_name = text(adapter, "web_resource")
            files[adapter_name] = PushFile(rel, adapter_name, locate(rel), _SCRIPT, sha)
        else:
            not_deployed.append(
                {
                    "kind": "odata_adapter",
                    "key": package,
                    "file": rel,
                    "reason": "the ledger records no web resource name for it: re-run"
                    " `crm inventory convert` with --adapter-resource",
                }
            )
    needing: set[str] = set()
    for entry in entries:
        kind = text(entry, "kind")
        if text(entry, "status") != "patched" or kind not in ("web_resource", *_NOT_WEB_RESOURCES):
            continue
        paths = mapping(entry, "files")
        rel = text(paths, "patched")
        if kind != "web_resource":
            key = entry.get("key")
            if not isinstance(key, str):
                raise malformed(f"key of a {kind} entry must be a string, got {key!r}")
            item = {"kind": kind, "key": key, "file": rel}
            if item not in not_deployed:
                not_deployed.append(item)
            continue
        if "name" not in entry or "web_resource_type" not in entry:
            raise malformed(
                f"the entry of {entry.get('key')!r} records no web resource name and type:"
                " re-run `crm inventory convert` with this crm"
            )
        name, wtype = text(entry, "name"), entry["web_resource_type"]
        if type(wtype) is not int:
            raise malformed(f"web_resource_type of {name} must be an integer, got {wtype!r}")
        if "adapter" in paths:
            needing.add(name)
        file = PushFile(rel, name, locate(rel), wtype, text(entry, "patched_sha256"))
        if files.setdefault(name, file) != file:
            raise malformed(f"two different files for the web resource {name}")
    if needing and package not in adapters:
        raise malformed(f"adapters lists none for {package}, which {min(needing)} calls")
    pushed = (replace(f, needs=adapter_name) if f.name in needing else f for f in files.values())
    return LedgerPackage(tuple(pushed), tuple(not_deployed))
