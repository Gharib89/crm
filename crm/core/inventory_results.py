"""Write the verification results file `inventory_verify` judges (ADR 0032).

`init_results` starts the file for a packages output, every requirement ``not_tested``;
`record_result` puts one outcome in it with a hashed copy of its evidence. Neither runs a
check, judges a result or touches an org.
"""

from __future__ import annotations

import hashlib
import json
import re
from collections.abc import Mapping, Sequence
from pathlib import Path
from typing import Any, cast

from crm.core.inventory import InventoryError, require_outside
from crm.core.inventory_applied import read_ledger
from crm.core.inventory_convert import LEDGER_NAME
from crm.core.inventory_packages import PackagesOutput, read_packages
from crm.core.inventory_verify import SCHEMA_VERSION, parse_results, read_results
from crm.core.state_home import atomic_write

EVIDENCE_FOLDER = "evidence"
"""Where the evidence copies go, beside the results file."""


def _patched(packages: PackagesOutput, convert_out: Path) -> set[str]:
    """The graph nodes a patch of *convert_out* changes: components, and their repository files."""
    path = convert_out / LEDGER_NAME
    ledger = read_ledger(path)
    made_from, inventory = ledger.get("inventory"), packages.index.get("inventory")
    manifests = [
        cast(dict[str, Any], i).get("manifest_sha256") if isinstance(i, dict) else None
        for i in (made_from, inventory)
    ]
    if manifests[0] is None or manifests[0] != manifests[1]:
        raise InventoryError(
            "the convert output was made from another inventory than the packages output"
            " (its manifest_sha256 differs)"
        )
    nodes: set[str] = set()
    for entry in cast(list[dict[str, Any]], ledger["entries"]):
        if entry.get("status") != "patched":
            continue
        kind, key, repo_path = entry.get("kind"), entry.get("key"), entry.get("repo_path")
        if not (isinstance(kind, str) and isinstance(key, str)):
            raise InventoryError(f"{path}: malformed entry {entry!r}")
        nodes.add(f"{kind}:{key}")
        if repo_path is not None:
            nodes |= {f"file:{repo_path}", f"project:{repo_path}"}
    return nodes


def _dependencies(packages: PackagesOutput) -> dict[str, set[str]]:
    """Each graph node's direct dependencies, over every package's edges."""
    out: dict[str, set[str]] = {}
    for pid, document in packages.documents.items():
        edges = document.get("edges")
        for edge in cast(list[Any], edges) if isinstance(edges, list) else [None]:
            ends = cast(dict[str, Any], edge) if isinstance(edge, dict) else {}
            source, target = ends.get("from"), ends.get("to")
            if not isinstance(source, str) or not isinstance(target, str | None):
                raise InventoryError(f"{pid}.json: malformed edges")
            if target is not None:
                out.setdefault(source, set()).add(target)
    return out


def _reaches(member: str, dependencies: Mapping[str, set[str]], patched: set[str]) -> bool:
    """Whether *member* or anything it depends on is patched.

    An effective ribbon has no edge to the ribbon diffs it is built from, its entity's and the
    application's (the empty key), so those are added here.
    """
    seen: set[str] = set()
    todo = [member]
    while todo:
        node = todo.pop()
        if node in patched:
            return True
        if node in seen:
            continue
        seen.add(node)
        todo += dependencies.get(node, ())
        if node.startswith("ribbon:"):
            todo += [f"ribbon_diff:{node.removeprefix('ribbon:')}", "ribbon_diff:"]
    return False


def _dump(data: Mapping[str, Any]) -> bytes:
    """The results file's bytes, field order kept.

    Raises:
        InventoryError: a text holds a lone surrogate, which UTF-8 cannot store.
    """
    try:
        return (json.dumps(data, ensure_ascii=False, indent=2) + "\n").encode("utf-8")
    except UnicodeEncodeError as exc:
        raise InventoryError(f"a text of the result is not valid Unicode: {exc}") from exc


def init_results(packages_dir: Path, out: Path, convert_out: Path | None = None) -> dict[str, Any]:
    """Write *out* with one ``not_tested`` row per requirement of *packages_dir*.

    With *convert_out* each row says in ``touched_by_patch`` whether a conversion patch
    changes the requirement's member or something it depends on. That is a hint for what to
    test first, never a result.

    Returns:
        The packages digest and the package, requirement, touched and untouched counts.

    Raises:
        InventoryError: *out* exists or is inside an input, an input is unreadable, or
            *convert_out* was made from another inventory.
    """
    if out.exists():
        raise InventoryError(f"--out {out} already exists; name a new file")
    require_outside(out, packages_dir)
    packages = read_packages(packages_dir)
    rows: list[dict[str, Any]] = [
        {"package": pid, "requirement": q.id, "outcome": "not_tested", "evidence": []}
        for pid, reqs in packages.requirements.items()
        for q in reqs
    ]
    touched: int | None = None
    if convert_out is not None:
        require_outside(out, convert_out)
        patched, dependencies = _patched(packages, convert_out), _dependencies(packages)
        members = [q.member for reqs in packages.requirements.values() for q in reqs]
        for row, member in zip(rows, members, strict=True):
            row["touched_by_patch"] = _reaches(member, dependencies, patched)
        touched = sum(row["touched_by_patch"] for row in rows)
    data = {"schema_version": SCHEMA_VERSION, "packages_sha256": packages.sha256, "results": rows}
    atomic_write(out, _dump(data))
    return {
        "packages_sha256": packages.sha256,
        "packages": len(packages.requirements),
        "requirements": len(rows),
        "touched": touched,
        "untouched": None if touched is None else len(rows) - touched,
    }


def record_result(
    packages_dir: Path,
    results_file: Path,
    requirement: str,
    outcome: str,
    evidence: Sequence[Path],
    details: Mapping[str, Any],
    *,
    negative_control: bool = False,
) -> dict[str, Any]:
    """Put one outcome in *results_file*, in place of the requirement's earlier ones.

    Each *evidence* file is copied into `EVIDENCE_FOLDER` beside the results file under a name
    led by its hash, so two artifacts of one name never overwrite each other; characters the
    results format or a file system refuses become ``_``. *details* are the format's optional
    fields. A check replaces checks and a negative control replaces controls, never each other.
    Fields this version does not know, and the row's ``touched_by_patch``, are kept. Nothing is
    written until every input has been checked.

    Returns:
        The row, with the requirement's kind and member and the outcomes it ``replaced``.

    Raises:
        InventoryError: a pass has no evidence, the requirement is unknown, an input is
            unreadable or malformed, or the evidence folder is a link out of the folder.
    """
    if outcome == "pass" and not evidence:
        raise InventoryError("a pass needs evidence: give at least one --evidence file")
    packages = read_packages(packages_dir)
    known = {q.id: (pid, q) for pid, reqs in packages.requirements.items() for q in reqs}
    if requirement not in known:
        raise InventoryError(
            f"requirement {requirement!r} is not in the packages output {packages_dir}"
        )
    package, stated = known[requirement]
    data, recorded = read_results(results_file, packages)
    copies: dict[str, tuple[str, bytes]] = {}
    for source in evidence:
        body = source.read_bytes()
        sha = hashlib.sha256(body).hexdigest()
        name = re.sub(r"[^\w.\- ]", "_", source.name)
        copies[f"{EVIDENCE_FOLDER}/{sha[:12]}-{name}"] = (sha, body)
    row: dict[str, Any] = {
        "package": package,
        "requirement": requirement,
        "outcome": outcome,
        "evidence": [{"path": path, "sha256": sha} for path, (sha, _) in copies.items()],
        **details,
    }
    if negative_control:
        row["negative_control"] = True
    earlier = [
        i
        for i, r in enumerate(recorded.results)
        if (r.package, r.requirement, r.negative_control)
        == (package, requirement, negative_control)
    ]
    rows = cast(list[dict[str, Any]], data["results"])
    for i in earlier:
        if "touched_by_patch" in rows[i]:
            row["touched_by_patch"] = rows[i]["touched_by_patch"]
    kept = [r for i, r in enumerate(rows) if i not in earlier]
    kept.insert(earlier[0] if earlier else len(kept), row)
    data["results"] = kept
    parse_results(data)
    content = _dump(data)
    folder = results_file.parent
    if copies and not (folder / EVIDENCE_FOLDER).resolve().is_relative_to(folder.resolve()):
        raise InventoryError(f"{folder / EVIDENCE_FOLDER} links outside the results file's folder")
    for path, (_, body) in copies.items():
        atomic_write(folder / path, body)
    atomic_write(results_file.resolve(), content)
    return {
        **row,
        "kind": stated.kind,
        "member": stated.member,
        "negative_control": negative_control,
        "replaced": [recorded.results[i].outcome for i in earlier],
        "results": str(results_file),
    }
