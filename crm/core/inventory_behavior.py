"""Run an original script and its edited version side by side and compare their effects (ADR 0039).

`compare_behavior` writes a folder that holds everything the run needs: the Node harness
(`inventory_behavior_harness`), both versions of each script and ``cases.json``. With Node on the
machine it runs the harness, which writes ``behavior.json`` and one evidence file per script;
without it the folder and the command are the whole result, and the same command on another
machine writes the same files. The harness does the comparing, so both ways give one answer.

An OData edit changes the requests by design, so comparing them needs the target inventory's names
(`inventory_behavior_odata`) and the generated adapter; without a target such a script is listed as
not covered.
"""

from __future__ import annotations

import json
import re
import shlex
import shutil
import subprocess
import sys
from collections import Counter
from collections.abc import Sequence
from dataclasses import dataclass
from itertools import accumulate
from pathlib import Path
from typing import TYPE_CHECKING, Any, cast

from crm.core.code_parse import parse
from crm.core.code_text import SCRIPT
from crm.core.inventory import (
    MANIFEST_NAME,
    InventoryError,
    normalize_text,
    read_inventory,
    require_made_from,
    require_new_folder,
    require_outside,
    sha256_hex,
)
from crm.core.inventory_applied import ledger_file, read_ledger
from crm.core.inventory_behavior_faults import plant
from crm.core.inventory_behavior_harness import HARNESS
from crm.core.inventory_behavior_odata import target_model
from crm.core.inventory_convert import LEDGER_NAME
from crm.core.inventory_odata import ADAPTER_GLOBAL, ADAPTER_NAME, Target, unspelled, whole_adapter

if TYPE_CHECKING:
    from tree_sitter import Node

SCHEMA_VERSION = 1
"""The format version of ``cases.json``, ``behavior.json`` and each evidence file."""
STATES = ("equal", "different", "not_exercised")
"""What a function reads; ``equal`` needs at least one recorded effect."""
NOTE = (
    "equal proves no change in behaviour for the inputs that were tried, not that a conversion"
    " is complete: a leftover Xrm.Page site reads equal. `crm inventory assess` finds those."
    " A value left in a script's own variables is not compared."
)
_SIDES = ("original", "edited")
_V2_ENDPOINT = re.compile(rb"OrganizationData\.svc", re.IGNORECASE)


@dataclass(frozen=True)
class Pair:
    """The two versions of one script, as normalized text (no BOM, LF)."""

    name: str
    original: bytes
    edited: bytes
    not_covered: str | None = None
    adapter: str | None = None
    """The generated adapter's text, for a script that calls it."""
    made_up: bool = False
    """Whether *adapter* was made for this run, and is not one `convert` wrote."""


def effect_text(effect: object) -> str:
    """One side of a first difference on one line: a recorded effect, a word, or nothing."""
    if isinstance(effect, dict):
        found = cast(dict[str, Any], effect)
        args = json.dumps(found["args"], ensure_ascii=False)
        return f"{found['kind']} {found['what']} {args}"
    return str(effect) if effect is not None else "no further effect"


@dataclass(frozen=True)
class BehaviorReport:
    command: str
    node: str | None
    """The Node executable that ran the harness, None when the machine has none."""
    scripts: tuple[dict[str, Any], ...]

    @property
    def counts(self) -> dict[str, int]:
        found = Counter(f["state"] for s in self.scripts for f in s["functions"])
        return {state: found[state] for state in STATES}

    @property
    def ok(self) -> bool:
        return self.counts["different"] == 0

    @property
    def faults(self) -> dict[str, Any] | None:
        """The planted faults of every script together, None when none were asked for."""
        found = [cast(dict[str, Any], s["faults"]) for s in self.scripts if s["faults"]]
        if not found:
            return None
        planted, caught, left = (
            sum(f[k] for f in found) for k in ("planted", "caught", "not_tried")
        )
        share = round(caught / planted, 3) if planted else None
        return {"planted": planted, "caught": caught, "share": share, "not_tried": left}

    def warning(self) -> str | None:
        """What to say on stderr when part of the run, or all of it, compared nothing."""
        if self.node is None:
            return (
                "Node.js is not on PATH, so nothing was compared. The harness is written;"
                f" run it on a machine with Node: {self.command}"
            )
        if self.counts["equal"] + self.counts["different"] == 0:
            return "no function had an effect to compare: this run proves nothing"
        if stopped := sum(s["status"] == "not_run" for s in self.scripts):
            return f"{stopped} of {len(self.scripts)} scripts did not run: see each one's reason"
        return None

    def table(self) -> tuple[list[list[str]], dict[str, str]]:
        """Return one terminal row per function and per missed fault, and the full text of each
        first difference and missed fault by where it is.
        """
        rows: list[list[str]] = []
        differences: dict[str, str] = {}
        for script in self.scripts:
            name = cast(str, script["name"])
            if sum(s["name"] == name for s in self.scripts) > 1:
                name += f" ({script['edited_sha256'][:8]})"
            shares = cast(dict[str, float | None], script["share_run"] or {})
            share = shares.get("original")
            ran = "" if share is None else f"{share:.0%}"
            if not script["functions"]:
                rows.append([script["status"], name, "", ran, script.get("reason") or ""])
            for f in script["functions"]:
                notes = [f.get("reason") or f.get("stopped") or ""]
                if diff := f.get("first_difference"):
                    sides = [f"{side}: {effect_text(diff[side])}" for side in _SIDES]
                    parts = [f["reason"], *sides] if f.get("reason") else sides
                    differences[f"{name} {f['name']}"] = "; ".join(parts)
                    notes = ["see the first difference below"]
                if stubbed := f.get("stubbed"):
                    notes.append("stubbed: " + ", ".join(stubbed))
                rows.append([f["state"], name, f["name"], ran, "; ".join(filter(None, notes))])
            for added in script["only_in_edited"]:
                rows.append(["only_in_edited", name, added, ran, "nothing to compare it with"])
            if faults := script["faults"]:
                told = f"{faults['caught']} of {faults['planted']} planted faults caught"
                notes = [told, faults.get("reason") or ""]
                if faults["not_tried"]:
                    notes.append(f"{faults['not_tried']} not tried")
                rows.append(["faults", name, "", ran, "; ".join(filter(None, notes))])
                for m in faults["missed"]:
                    where = f"line {m['line']}, {m['kind']}"
                    rows.append(["missed_fault", name, "", ran, where])
                    differences[f"{name} {where} {m['code']}"] = f"now {m['fault']}: {m['why']}"
        return rows, differences

    def summary(self) -> dict[str, Any]:
        return {
            "ran": self.node is not None,
            "command": self.command,
            "note": NOTE,
            "counts": self.counts,
            "faults": self.faults,
            "scripts": list(self.scripts),
        }


def _read(path: Path) -> bytes:
    try:
        return path.read_bytes()
    except OSError as exc:
        raise InventoryError(f"cannot read {path}: {exc.strerror or exc}") from exc


def _odata_edit(original: bytes, edited: bytes, target: Target | None) -> str | None:
    """Why the pair's OData edit cannot be compared, or None when it can or there is none.

    Either convert routed a call through the adapter, or a hand edit changed how often the
    script names the v2 endpoint. An adapter call that both versions hold is answered with the
    target's names too, so a target without them compares nothing.
    """
    adapter = ADAPTER_GLOBAL.encode()
    calls = edited.count(adapter)
    if calls != original.count(adapter) or (calls and target is not None):
        why = "an OData edit: a call goes through the generated adapter"
    elif len(_V2_ENDPOINT.findall(edited)) != len(_V2_ENDPOINT.findall(original)):
        why = "an OData edit: the number of OData v2 endpoint uses changed"
    else:
        return None
    if target is None:
        return f"{why}, and comparing it needs --target-inventory"
    if target.unnamed or not target.entities:
        return f"{why}, and the target inventory records no entity set names: extract it again"
    return None


def read_file_pair(original: Path, edited: Path, target: Target | None = None) -> list[Pair]:
    """The one pair of a hand edit, named by the original's path.

    A script that calls the adapter gets the one beside either file, as `convert` lays it out
    beside a patched one, else one made for every table of *target*.

    Raises:
        InventoryError: a file cannot be read.
    """
    a, b = normalize_text(_read(original)), normalize_text(_read(edited))
    adapter, made_up, why = None, False, _odata_edit(a, b, target)
    if why is None and target is not None and ADAPTER_GLOBAL.encode() in a + b:
        paths = {f.parent.resolve() / ADAPTER_NAME for f in (original, edited)}
        found = {_read(p).decode("utf-8", "replace") for p in paths if p.is_file()}
        if len(found) > 1:
            why = f"the two {ADAPTER_NAME} files beside the two versions differ"
        elif found:
            (adapter,) = found
        else:
            why, adapter, made_up = unspelled(a + b, target), whole_adapter(target), True
    return [Pair(str(original), a, b, why, adapter, made_up)]


def _ledger_adapter(ledger_path: Path, ledger: dict[str, Any], package: object) -> str:
    """The text of *package*'s adapter, checked against the hash the ledger records."""
    adapters = ledger.get("adapters")
    known = cast(dict[str, Any], adapters) if isinstance(adapters, dict) else {}
    entry = known.get(package) if isinstance(package, str) else None
    found = cast(dict[str, Any], entry) if isinstance(entry, dict) else {}
    rel = found.get("file")
    if not isinstance(rel, str):
        raise InventoryError(f"{ledger_path}: it records no adapter for the package {package!r}")
    path = ledger_file(ledger_path, rel)
    text = _read(path)
    if sha256_hex(text) != found.get("sha256"):
        raise InventoryError(f"{path} does not match the sha256 the ledger records")
    return text.decode("utf-8", "replace")


def read_convert_pairs(
    inventory: Path, convert_out: Path, target: Target | None = None
) -> list[Pair]:
    r"""Each web resource *convert_out* patched, beside its text in *inventory*.

    A component patched in several work packages appears once per distinct patched text.
    `convert` normalized a patched file before it wrote it, so it is hashed as it stands:
    normalizing the ``\r\n`` a ``\r\r\n`` source leaves would change the text again.

    Raises:
        InventoryError: an input is unreadable, the ledger was made from another inventory, or
            a file no longer matches the hash the ledger records.
    """
    records = {r.key: r for r in read_inventory(inventory).records if r.kind == "web_resource"}
    ledger_path = convert_out / LEDGER_NAME
    ledger = read_ledger(ledger_path)
    manifest = sha256_hex((inventory / MANIFEST_NAME).read_bytes())
    require_made_from("convert output", ledger.get("inventory"), manifest, "convert")
    pairs: dict[tuple[str, str], Pair] = {}
    for entry in cast(list[dict[str, Any]], ledger["entries"]):
        if entry.get("kind") != "web_resource" or entry.get("status") != "patched":
            continue
        key, files = entry.get("key"), entry.get("files")
        rel = cast(dict[str, Any], files).get("patched") if isinstance(files, dict) else None
        record = records.get(key) if isinstance(key, str) else None
        if record is None or not record.artifacts or not isinstance(rel, str):
            raise InventoryError(f"{ledger_path}: malformed entry for the web resource {key!r}")
        source = inventory / record.artifacts[0].path
        patched = ledger_file(ledger_path, rel)
        original, edited = normalize_text(_read(source)), _read(patched)
        for path, text, name in (
            (source, original, "original_sha256"),
            (patched, edited, "patched_sha256"),
        ):
            if sha256_hex(text) != entry.get(name):
                raise InventoryError(f"{path} does not match the {name} the ledger records")
        page = record.fields.get("web_resource_type") != SCRIPT
        why = "an HTML page, not a script" if page else _odata_edit(original, edited, target)
        adapter = None
        if why is None and target is not None and ADAPTER_GLOBAL.encode() in edited:
            adapter = _ledger_adapter(ledger_path, ledger, entry.get("package"))
        name = str(record.fields.get("name") or record.key)
        pairs.setdefault(
            (record.key, sha256_hex(edited)), Pair(name, original, edited, why, adapter)
        )
    return list(pairs.values())


def _is_statement(node: Node) -> bool:
    return (node.type.endswith("_statement") and node.type != "empty_statement") or node.type in (
        "lexical_declaration",
        "variable_declaration",
    )


def _bound(pattern: Node | None) -> list[str]:
    """The names a declaration binds: one identifier, or each one in a destructuring pattern."""
    if pattern is None:
        return []
    if pattern.type in ("identifier", "shorthand_property_identifier_pattern"):
        return [pattern.text.decode()] if pattern.text else []
    if pattern.type in ("assignment_pattern", "object_assignment_pattern"):
        return _bound(pattern.child_by_field_name("left"))
    if pattern.type == "pair_pattern":
        return _bound(pattern.child_by_field_name("value"))
    return [name for child in pattern.named_children for name in _bound(child)]


def _widths(text: bytes) -> list[int]:
    """The UTF-16 offset of each byte offset of *text*, and of its end."""
    return list(
        accumulate((0 if b & 0xC0 == 0x80 else 2 if b >= 0xF0 else 1 for b in text), initial=0)
    )


def _side(text: bytes) -> dict[str, Any]:
    """What the harness needs of one version: its statements and its top-level lexical names.

    Statement positions are UTF-16 offsets, which V8 counts coverage in. A block is not a
    statement of its own. A top-level ``let``, ``const`` or ``class`` is no property of the
    global object, so the harness cannot find it there.
    """
    root = parse("javascript", text)
    width = _widths(text)
    starts: list[int] = []
    stack = [root]
    while stack:
        node = stack.pop()
        if _is_statement(node):
            starts.append(width[node.start_byte])
        stack.extend(node.children)
    lexical: list[str] = []
    for node in root.named_children:
        parts = [node] if node.type == "class_declaration" else []
        if node.type == "lexical_declaration":
            parts = [n for n in node.named_children if n.type == "variable_declarator"]
        for part in parts:
            lexical += _bound(part.child_by_field_name("name"))
    return {"sha256": sha256_hex(text), "statements": sorted(starts), "lexical": lexical}


def _case(out: Path, n: int, pair: Pair, faults: bool) -> dict[str, Any]:
    """Write one pair's scripts and return its case. The numbered folder keeps names apart."""
    why = pair.not_covered
    if why is None:
        try:
            pair.original.decode("utf-8")
            pair.edited.decode("utf-8")
        except UnicodeDecodeError:
            why = "not UTF-8 text"
    case: dict[str, Any] = {"name": pair.name, "not_covered": why}
    for label, text in (("original", pair.original), ("edited", pair.edited)):
        if why is not None:
            case[label] = {"sha256": sha256_hex(text)}
            continue
        rel = f"scripts/{n:03}/{label}.js"
        (out / rel).parent.mkdir(parents=True, exist_ok=True)
        (out / rel).write_bytes(text)
        case[label] = {"file": rel, **_side(text)}
    if why is None and pair.adapter is not None:
        case["adapter_made_up"] = pair.made_up
        case["adapter"] = f"scripts/{n:03}/{ADAPTER_NAME}"
        (out / case["adapter"]).write_text(pair.adapter, encoding="utf-8", newline="")
    if why is None and faults:
        case["faults"] = plant(pair.edited, _widths(pair.edited))
    slug = re.sub(r"[^A-Za-z0-9.-]+", "_", Path(pair.name).name)[-60:]
    case["evidence"] = f"evidence/{n:03}-{slug}.json"
    return case


def compare_behavior(
    pairs: Sequence[Pair],
    out: Path,
    sources: Sequence[Path],
    target: Target | None = None,
    *,
    faults: bool = False,
) -> BehaviorReport:
    """Write the harness and *pairs* under *out*, run it when Node is there, and read its report.

    *sources* are the input folders, which *out* may not sit in. *target* gives the names that an
    OData edit is compared by; read the pairs with the same one. *faults* also plants wrong
    edits in each edited script, in the harness's memory only, and counts the ones it catches.

    Raises:
        InventoryError: *out* is not empty or is inside a source, there is no pair, or the
            harness failed.
    """
    for source in sources:
        require_outside(out, source)
    require_new_folder(out)
    if not pairs:
        raise InventoryError("the convert output patches no web resource: nothing to compare")
    out.mkdir(parents=True, exist_ok=True)
    cases = [_case(out, n, pair, faults) for n, pair in enumerate(pairs, 1)]
    body: dict[str, Any] = {"schema_version": SCHEMA_VERSION, "note": NOTE, "scripts": cases}
    if target is not None:
        body["target"] = "target.json"
        (out / "target.json").write_text(json.dumps(target_model(target)), encoding="utf-8")
    (out / "cases.json").write_text(json.dumps(body, indent=1) + "\n", encoding="utf-8")
    harness = out / "harness.cjs"
    harness.write_text(HARNESS, encoding="utf-8", newline="")
    argv = ["node", str(harness)]
    command = subprocess.list2cmdline(argv) if sys.platform == "win32" else shlex.join(argv)
    node = shutil.which("node")
    if node is None:
        return BehaviorReport(command, None, tuple(_unrun(c) for c in cases))
    try:
        done = subprocess.run(
            [node, str(harness)],
            check=False,
            capture_output=True,
            encoding="utf-8",
            errors="replace",
        )
        written = out / "behavior.json"
        if done.returncode not in (0, 1) or not written.is_file():
            raise InventoryError(f"the harness failed: {command}: {done.stderr.strip()[:1000]}")
        report: Any = json.loads(written.read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        raise InventoryError(f"the harness failed: {command}: {exc}") from exc
    return BehaviorReport(command, node, tuple(cast(dict[str, Any], report)["scripts"]))


def _unrun(case: dict[str, Any]) -> dict[str, Any]:
    """A script's row in a run without Node: no function is named, so none reads ``equal``."""
    why = case["not_covered"]
    return {
        "name": case["name"],
        "original_sha256": case["original"]["sha256"],
        "edited_sha256": case["edited"]["sha256"],
        "status": "not_covered" if why else "not_run",
        "reason": why or "Node.js is not on PATH",
        "functions": [],
        "only_in_edited": [],
        "share_run": None,
        "evidence": None,
        "faults": None,
    }
