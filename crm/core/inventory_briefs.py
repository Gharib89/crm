"""Group a convert ledger's manual-review entries into review briefs: read only (ADR 0034).

A **review brief** holds one shape's sites with what a person or an agent needs to decide the
fix: the whole function, who calls it, what registers it, the target's names it uses and the
verification requirements that cover it. An entry that only repeats another is listed under the
one it repeats. An entry with no statement (a whole file, XML, page markup, a project file) goes
into its component's brief. Every text shown is the one an edit starts from: the patched file where
convert wrote one, else the extracted artifact, each checked against its recorded hash.

The same shape does not mean the same fix, so a brief states facts and gives no score. Briefs hold
the source org's code; they are written only under ``--out``.
"""

from __future__ import annotations

import json
import re
from collections.abc import Iterable
from dataclasses import dataclass
from functools import cached_property
from pathlib import Path
from typing import TYPE_CHECKING, Any, cast

from crm.core.code_parse import parse
from crm.core.code_text import HTML, SCRIPT
from crm.core.inventory import (
    MANIFEST_NAME,
    Inventory,
    InventoryError,
    Record,
    normalize_text,
    read_inventory,
    require_made_from,
    require_new_folder,
    require_outside,
    sha256_hex,
)
from crm.core.inventory_applied import ledger_file, read_ledger
from crm.core.inventory_assess import read_verified
from crm.core.inventory_convert import LEDGER_NAME
from crm.core.inventory_form_handlers import form_handler_names, form_handler_tags
from crm.core.inventory_html import inline_code
from crm.core.inventory_names import Names
from crm.core.inventory_odata import LOOKUPS, target_of
from crm.core.inventory_packages import PackagesOutput, Requirement, read_packages
from crm.core.inventory_review import is_statement, shape, statement_at
from crm.core.inventory_ribbon import read_ribbon_diff, ribbon_function_names
from crm.core.inventory_transforms import definitions, function_around, named_owner, walk

if TYPE_CHECKING:
    from tree_sitter import Node

SCHEMA_VERSION = 1
"""The format version of ``index.json`` and of each brief."""
INDEX_NAME = "index.json"
NOTE = (
    "The same shape does not mean the same fix: decide each site on its own function, callers and"
    " registrations. Callers are found by name in the inventory's scripts and pages, so a call"
    " built at run time is not listed."
)
OLD_LEDGER = (
    "the ledger was written by an older crm that named no shapes and no causes, so each entry is"
    " in its component's brief: re-run `crm inventory convert` to group them by shape"
)
Row = dict[str, Any]
_V2_SET = re.compile(r"\b(\w+)Set\b")
_WORD = re.compile(r"\w+")
_SELECT = re.compile(r"\b(\w+)Set(?:\([^)]*\))?\?(?:[^?]*&)?\$select=([\w,/ ]+)")
"""An OData v2 table and the columns its own ``$select`` names. v2 nests no ``$select``."""
_EXPAND = re.compile(r"\$expand=([\w,/ ]+)")
_SHAPE = re.compile(r"shape-[0-9a-f]{12}")
_OPTIONAL = ("id", "shape", "function", "library", "caused_by", "snippet")
"""The fields of a ledger entry that are a string or absent."""
_GLOBALS = r"(?:(?:window|parent|top|self)\s*\.\s*)*"
"""The page objects a global function can be read from, one or a chain of them."""


def _utf8(data: bytes | None) -> str:
    return (data or b"").decode("utf-8", "replace")


def _lines(node: Node) -> Row:
    return {"start_line": node.start_point.row + 1, "end_line": node.end_point.row + 1}


@dataclass(frozen=True)
class _File:
    """The text an edit of one component starts from. *data* is None when it could not be read."""

    location: Row
    data: bytes | None


class _Code:
    """One script or page parsed, with its named functions."""

    def __init__(self, text: bytes, page: bool) -> None:
        self.text = text
        self.root = parse("javascript", inline_code(text) if page else text)
        self.nodes = walk(self.root)
        found = definitions(self.nodes)
        self.functions = {_utf8(name): [fn for fn, _ in defs] for name, defs in found.items()}
        self.naming = {ident.id for defs in found.values() for _, ident in defs}
        self.names = {fn.id: name for name, defs in found.items() for fn, _ in defs}

    def whole(self, fn: Node) -> Node:
        """*fn* with the assignment, declaration or object key that names it."""
        up = fn.parent
        if up is not None and up.type == "assignment_expression":
            up = up.parent
            return up if up is not None and up.type == "expression_statement" else fn
        if up is not None and up.type == "variable_declarator":
            up = up.parent
            return up if up is not None and up.named_child_count == 1 else fn
        return up if up is not None and up.type == "pair" else fn

    def source(self, node: Node) -> str:
        return _utf8(self.text[node.start_byte : node.end_byte])

    def owner(self, node: Node) -> str | None:
        name, _ = named_owner(node, self.names)
        return _utf8(name) if name is not None else None

    def function(self, name: str | None, line: int | None, at: Node | None) -> Node | None:
        """The definition of *name* that covers *line*, else its last one. For a site with no
        *name*, the function *at* is, else the named one around it, else the innermost one.
        """
        found = self.functions.get(name, []) if name else []
        if line is not None:
            covers = [f for f in found if f.start_point.row < line <= f.end_point.row + 1]
            found = covers[-1:] or found
        if found:
            return found[-1]
        if at is None or name is not None:
            return None
        named: Node | None = at
        while named is not None and named.id not in self.names:
            named = named.parent
        return named or function_around(at)

    def statement(
        self, line: int, key: str | None, name: str | None, snippet: str | None
    ) -> Node | None:
        """The statement on *line* whose shape is *key*, else the innermost one there. Of several,
        as on a minified line, the one in the function *name* that reads as *snippet* does.
        """
        inner = statement_at(self.root, line)
        if key is None:
            return inner
        homes = [self.whole(f) for f in self.functions.get(name or "", ())]
        start = snippet.removesuffix("...") if snippet else ""

        def rank(n: Node) -> tuple[bool, bool, int]:
            home = any(h.start_byte <= n.start_byte and n.end_byte <= h.end_byte for h in homes)
            if name is None:
                home = self.owner(n) is None
            return not home, not self.source(n).startswith(start), n.end_byte - n.start_byte

        around = [n for n in self.nodes if n.start_point.row < line <= n.end_point.row + 1]
        same = [n for n in around if is_statement(n) and shape(n) == key]
        return min(same, key=rank, default=inner)

    def describe(self, fn: Node, name: str | None) -> Row:
        single = fn.child_by_field_name("parameter")
        params = fn.child_by_field_name("parameters")
        parts = [single] if single is not None else params.named_children if params else []
        node = self.whole(fn)
        return {
            "name": name,
            "parameters": [_utf8(p.text) for p in parts if p.type != "comment"],
            **_lines(node),
            "text": self.source(node),
        }


@dataclass(frozen=True)
class _Script:
    """A script or HTML web resource, as an edit starts from it."""

    record: Record
    name: str
    text: bytes
    original: bytes
    page: bool

    @cached_property
    def code(self) -> _Code:
        return _Code(self.text, self.page)

    @cached_property
    def before(self) -> _Code:
        return _Code(self.original, self.page)


def _call_in_text(name: str) -> re.Pattern[str]:
    """A call of the function *name* in a text that is not parsed."""
    return re.compile(rf"(?<![\w$.]){_GLOBALS}{re.escape(name)}\s*\(")


def _uses(code: _Code, name: str, own: bool) -> Iterable[tuple[Node, str]]:
    """Each place *code* uses the function *name*, and whether it calls it, passes it on or holds
    it in a string.
    """
    last = name.rsplit(".", 1)[-1]
    this = rf"|this\.{re.escape(last)}" if own and "." in name else ""
    written = re.compile(rf"{_GLOBALS}{re.escape(name)}{this}")
    in_text = _call_in_text(name)
    for n in code.nodes:
        if n.type == "string":
            text = _utf8(n.text)[1:-1]
            if written.fullmatch(text) or in_text.search(text):
                yield n, "text"
            continue
        if n.type not in ("identifier", "property_identifier", "shorthand_property_identifier"):
            continue
        if _utf8(n.text) != last or n.id in code.naming:
            continue
        use, up = n, n.parent
        if n.type == "property_identifier":
            if up is None or up.type != "member_expression":
                continue
            use, up = up, up.parent
        if not written.fullmatch(re.sub(r"\s+", "", _utf8(use.text))):
            continue
        called = up is not None and up.type == "call_expression"
        if called and up is not None and up.child_by_field_name("function") == use:
            yield use, "call"
        else:
            yield use, "reference"


class _TargetNames:
    """Finds the target's names in a function."""

    def __init__(self, inv: Inventory) -> None:
        target = target_of(inv)
        self.entities = target.entities
        self.names = Names(inv, target)

    def read(self, node: Node | None, tables: list[str]) -> Row:
        """The tables and columns that *node* spells out: those the target has, and those it lacks
        where the code says which table they are of. *tables* are those of the forms and ribbons
        that register its function or, with none, any function of its library.
        """
        if node is None:
            return {"status": "not_run", "reason": "the entry has no function", "names": []}
        texts, members, fields = _words(node)
        rows: dict[tuple[str, str, str], Row] = {}
        v2: list[str] = []
        plain: list[str] = []
        for text in texts:
            for m in _V2_SET.finditer(text):
                logical = m[1].lower()
                if logical not in self.entities:
                    a = self.names.table(logical)
                    rows["table", "", m[0]] = {
                        "name": m[0], "kind": "table", "state": a.state, "reason": a.reason
                    }  # fmt: skip
                elif logical not in v2:
                    v2.append(logical)
                    rows["table", logical, m[0]] = self._table(m[0], logical)
            if text in self.entities:
                rows["table", text, text] = self._table(text, text)
                plain.append(text)
        words = {w for text in texts for w in _WORD.findall(text)}
        for table in dict.fromkeys((*v2, *plain)):
            entity = self.entities[table]
            read = words | members if table in v2 else words
            for logical in entity.attributes:
                for spelled in {logical, entity.schema_names.get(logical, logical)} & read:
                    rows["column", table, spelled] = self._column(spelled, table, logical)
        for m in (m for text in texts for m in _SELECT.finditer(text)):
            table = m[1].lower()
            expanded = {w for e in _EXPAND.findall(m.string) for w in _WORD.findall(e)}
            for name in {n.strip() for n in m[2].split(",")} - expanded - {""}:
                whole = "/" not in name and not name.endswith("_")
                if whole and table in self.entities and ("column", table, name) not in rows:
                    rows["column", table, name] = self._column(name, table, name.lower())
        known = [t for t in dict.fromkeys(tables) if t in self.entities]
        for name in sorted(fields):
            holders = [t for t in known if name in self.entities[t].attributes]
            for table in holders or (known if len(set(tables)) == 1 else ()):
                rows["column", table, name] = self._column(name, table, name)
        return {"status": "read", "names": [rows[k] for k in sorted(rows)]}

    def _table(self, name: str, logical: str) -> Row:
        found = {"name": name, "kind": "table", "state": "found", "logical_name": logical}
        return {**found, "web_api_name": self.entities[logical].set_name}

    def _column(self, name: str, table: str, logical: str) -> Row:
        entity = self.entities[table]
        lookup = entity.attributes.get(logical) in LOOKUPS
        served = f"_{logical}_value" if lookup else logical
        answer = self.names.column(table, served)
        row: Row = {"name": name, "kind": "column", "state": answer.state, "table": table}
        if logical in entity.attributes:
            row |= {"logical_name": logical, "type": entity.attributes[logical]}
        if answer.state == "found":
            row["web_api_name"] = served
        else:
            row["reason"] = answer.reason
        if lookup and entity.navigation.get(logical):
            row["navigation_properties"] = dict(entity.navigation[logical])
        return row


class _Context:
    """The inputs of one run, read once and searched per site."""

    def __init__(
        self,
        folder: Path,
        inv: Inventory,
        ledger_path: Path,
        entries: list[Row],
        packages: PackagesOutput,
    ) -> None:
        self.folder = folder
        self.packages = packages
        self.ledger_path = ledger_path
        self.records = {(r.kind, r.key): r for r in inv.records}
        self.warnings: list[str] = []
        self._patched: dict[tuple[str, str], Row] = {}
        for e in entries:
            if e.get("status") == "patched":
                self._patched.setdefault((e["kind"], e["key"]), e)
        self._files: dict[tuple[str, str, str], _File] = {}
        self._callers: dict[tuple[str, str], list[Row]] = {}
        self._ribbons: dict[str, dict[tuple[str, str], list[Row]]] = {}
        self.scripts: dict[str, _Script] = {}
        for r in inv.records:
            if r.kind != "web_resource" or not r.artifacts:
                continue
            if r.fields.get("web_resource_type") not in (HTML, SCRIPT):
                continue
            file = self.file(r.kind, r.key, r.artifacts[0].path)
            original = self._extracted(r)
            if file.data is None or original is None:
                continue
            name = str(r.fields.get("name") or r.key)
            page = r.fields.get("web_resource_type") == HTML
            self.scripts[name.lower()] = _Script(r, name, file.data, original, page)
        self._unread: set[tuple[str, str]] = set()
        """The forms and ribbons, by kind and key, that may register more than was read."""
        self._registered: dict[tuple[str, str], list[Row]] = {}
        for r in inv.records:
            if r.kind == "form":
                self._read_form(r)
            elif r.kind == "ribbon_diff":
                for key, rows in self._ribbon(r).items():
                    self._registered.setdefault(key, []).extend(rows)

    def _extracted(self, record: Record) -> bytes | None:
        if not record.artifacts:
            return None
        data = read_verified(record.artifacts[0], self.folder)
        if isinstance(data, str):
            if data not in self.warnings:
                self.warnings.append(data)
            return None
        return normalize_text(data)

    def file(self, kind: str, key: str, path: str) -> _File:
        """The file an edit of the component starts from; *path* is the ledger's name for it.

        Raises:
            InventoryError: a patched file does not match the hash the ledger records.
        """
        at = (kind, key, path)
        if at in self._files:
            return self._files[at]
        patch = self._patched.get((kind, key))
        files = patch.get("files") if patch is not None else None
        rel = cast(Row, files).get("patched") if isinstance(files, dict) else None
        record = self.records.get((kind, key))
        more = {"repo_path": patch["repo_path"]} if patch and patch.get("repo_path") else {}
        if kind == "web_resource" and record is not None:
            more["web_resource_type"] = record.fields.get("web_resource_type")
        if patch is not None and isinstance(rel, str):
            try:
                data = ledger_file(self.ledger_path, rel).read_bytes()
            except OSError as exc:
                raise InventoryError(f"cannot read the patched file {rel}: {exc}") from exc
            if sha256_hex(data) != patch.get("patched_sha256"):
                raise InventoryError(
                    f"{rel} does not match the patched_sha256 the ledger records: re-run"
                    " `crm inventory convert` into a new folder"
                )
            found = _File({"in": "convert", "path": rel, "sha256": sha256_hex(data), **more}, data)
        elif record is not None and record.artifacts and record.artifacts[0].path == path:
            data = self._extracted(record)
            sha = sha256_hex(data) if data is not None else None
            found = _File({"in": "inventory", "path": path, "sha256": sha, **more}, data)
        else:
            found = _File({"in": "repository", "path": path, "sha256": None}, None)
        self._files[at] = found
        return found

    def _read_form(self, record: Record) -> None:
        path = record.artifacts[0].path if record.artifacts else None
        text = self.file(record.kind, record.key, path).data if path is not None else None
        if text is None:
            self._unread.add((record.kind, record.key))
            return
        base: Row = {
            "kind": "form",
            "component": record.key,
            "entity": record.fields.get("entity"),
            "form": record.fields.get("name"),
            "file": path,
        }
        tags = form_handler_tags(text)
        if tags is None:
            self._unread.add((record.kind, record.key))
            unread = {"enabled": None, "passes_execution_context": None, "line": None}
            for key in form_handler_names(text):
                self._registered.setdefault(key, []).append({**base, **unread})
            return
        for t in tags:
            row = {
                **base,
                "event": t.event,
                "attribute": t.attribute,
                "parameters": t.parameters,
                "enabled": t.enabled,
                "passes_execution_context": t.passes,
                "line": t.line,
            }
            self._registered.setdefault((t.library.lower(), t.function), []).append(row)

    def _ribbon(self, record: Record) -> dict[tuple[str, str], list[Row]]:
        """What a ribbon diff or an effective ribbon calls, by function."""
        if not record.artifacts:
            self._unread.add((record.kind, record.key))
            return {}
        path = record.artifacts[0].path
        if path in self._ribbons:
            return self._ribbons[path]
        text = self.file(record.kind, record.key, path).data
        base: Row = {
            "kind": "ribbon",
            "component": record.key,
            "source": record.kind,
            "entity": record.fields.get("entity"),
            "file": path,
        }
        out: dict[tuple[str, str], list[Row]] = {}
        read = read_ribbon_diff(text) if text is not None else None
        if read is not None:
            for a in read.actions:
                more = {"command": a.command, "parameters": list(a.parameters), "line": a.line}
                out.setdefault(a.key, []).append({**base, **more})
            for c in read.rules:
                more = {"rule": c.rule, "commands": list(c.commands), "line": c.line}
                out.setdefault(c.key, []).append({**base, **more})
        else:
            self._unread.add((record.kind, record.key))
            for key in ribbon_function_names(text) if text is not None else ():
                out.setdefault(key, []).append({**base, "line": None})
        self._ribbons[path] = out
        return out

    def registrations(self, library: str, function: str) -> list[Row]:
        """The form events and ribbon commands that call *function*. An effective ribbon is named
        only where no ribbon diff calls it, since it repeats every diff's commands.
        """
        key = (library, function)
        rows = list(self._registered.get(key, ()))
        if not any(r["kind"] == "ribbon" for r in rows):
            for (kind, _), record in self.records.items():
                if kind == "ribbon":
                    rows += self._ribbon(record).get(key, ())
        return rows

    def library_registrations(self, library: str) -> list[Row]:
        """The form events and ribbon commands that call any function of *library*."""
        found = self._registered.items()
        return [row for (name, _), rows in found if name == library for row in rows]

    def callers(self, library: str, function: str) -> list[Row]:
        """Each use of *function* in the inventory's scripts and pages. A script that defines a
        function of that name itself calls its own.
        """
        key = (library, function)
        if key in self._callers:
            return self._callers[key]
        rows: list[Row] = []
        last = function.rsplit(".", 1)[-1].encode()
        for name, script in self.scripts.items():
            own = name == library
            if last not in script.text or (not own and function in script.code.functions):
                continue
            base = {"name": script.name, "file": script.record.artifacts[0].path}
            for node, kind in _uses(script.code, function, own):
                rows.append(
                    {
                        **base,
                        "line": node.start_point.row + 1,
                        "function": script.code.owner(node),
                        "kind": kind,
                    }
                )
            if script.page:
                rows += [{**base, **r} for r in self._markup(script, function)]
        rows.sort(key=lambda r: (r["name"].lower() != library, r["name"], r["line"]))
        self._callers[key] = rows
        return rows

    @staticmethod
    def _markup(script: _Script, function: str) -> Iterable[Row]:
        """The page's lines that call *function* outside its scripts (``onclick="..."``)."""
        call = _call_in_text(function)
        inline = inline_code(script.text).split(b"\n")
        for n, line in enumerate(script.text.split(b"\n")):
            found = len(call.findall(_utf8(line))) - len(call.findall(_utf8(inline[n])))
            if found > 0:
                yield {"line": n + 1, "function": None, "kind": "markup"}

    def requirements(
        self, packages: Iterable[str], kind: str, key: str, library: str, function: str | None
    ) -> list[Row]:
        """The verification requirements that cover a site: those of its own component, else those
        of the forms and ribbons that register its function (with any that loads its library and
        could not be read in full), else those of every form and ribbon that loads its library.
        """
        out: list[Row] = []
        for package in packages:
            found = self.packages.requirements.get(package, ())
            own = [r for r in found if r.member == f"{kind}:{key}"]
            if kind in ("plugin_assembly", "project"):
                own = [r for r in found if r.kind == "plugin_step" and self._runs(r, kind, key)]
            loads = [r for r in found if library and library in _web_resources(r)]
            uses = [self._registers(r, library, function) if function else None for r in loads]
            if True in uses:
                loads = [r for r, use in zip(loads, uses, strict=True) if use is not False]
            for r in own or loads:
                out.append({"package": package, **r.to_dict()})
        return out

    def _runs(self, r: Requirement, kind: str, key: str) -> bool:
        """Whether the step of *r* runs the assembly *key*. A library project's step is not known,
        so each of its package counts.
        """
        step = self.records.get(("step", r.member.split(":", 1)[1]))
        plugin = self.records.get(("plugin_type", step.fields["plugin_type"])) if step else None
        return kind == "project" or plugin is None or plugin.fields["assembly"] == key

    def _registers(self, r: Requirement, library: str, function: str) -> bool | None:
        """Whether the form or ribbon of *r* registers the function, or None where it could not be
        read in full. Not taken from `registrations`, which leaves out what an effective ribbon
        repeats.
        """
        kind, key = r.member.split(":", 1)
        rows = self._registered.get((library, function), [])
        if kind != "form" and (record := self.records.get((kind, key))) is not None:
            rows = self._ribbon(record).get((library, function), [])
        if any((row.get("source", "form"), row["component"]) == (kind, key) for row in rows):
            return True
        return None if (kind, key) in self._unread else False


def _web_resources(r: Requirement) -> set[str]:
    """The lowercase names of the web resources a requirement's form or ribbon loads."""
    found = [r.details.get(k) for k in ("libraries", "web_resources")]
    return {
        str(n).lower() for each in found if isinstance(each, list) for n in cast(list[Any], each)
    }


def _words(node: Node) -> tuple[list[str], set[str], set[str]]:
    """The strings under *node*, the member names it reads and the columns its form calls name."""
    texts: list[str] = []
    members: set[str] = set()
    fields: set[str] = set()
    for n in walk(node):
        if n.type == "string":
            text = _utf8(n.text)[1:-1]
            texts.append(text)
            call = n.parent.parent if n.parent is not None else None
            fn = call.child_by_field_name("function") if call is not None else None
            if n.parent is not None and n.parent.type == "arguments" and fn is not None:
                prop = fn.child_by_field_name("property")
                if prop is not None and prop.text == b"getAttribute" and text:
                    fields.add(text)
        elif n.type == "template_string":
            texts.append(_utf8(n.text)[1:-1])
        elif n.type in ("property_identifier", "shorthand_property_identifier"):
            members.add(_utf8(n.text))
    return texts, members, fields


@dataclass(frozen=True)
class _Review:
    """One distinct manual-review entry, with every work package that holds it."""

    id: str
    kind: str
    key: str
    packages: tuple[str, ...]
    data: Row
    caused_by: str | None

    @property
    def group(self) -> tuple[str, str | None]:
        """The brief it belongs to and that brief's shape."""
        found = self.data.get("shape")
        if found is not None and self.data.get("line") is not None:
            return found, found
        return f"component-{sha256_hex(f'{self.kind}:{self.key}'.encode())[:12]}", None


def _reviews(path: Path, entries: list[Row]) -> tuple[list[_Review], bool]:
    """The ledger's distinct entries, and whether it lacks the ids an older crm did not write."""
    found: dict[str, _Review] = {}
    old = False
    for e in entries:
        items: object = e.get("manual_review")
        if not isinstance(items, list) or not all(
            isinstance(e.get(k), str) for k in ("package", "kind", "key")
        ):
            raise InventoryError(f"{path}: malformed entry for {e.get('key')!r}")
        for i, item in enumerate(cast(list[Any], items)):
            data = cast(Row, item) if isinstance(item, dict) else {}
            line = data.get("line")
            if not (
                all(isinstance(data.get(k), str) for k in ("file", "rule", "reason"))
                and (line is None or type(line) is int)
                and all(isinstance(data.get(k), str | None) for k in _OPTIONAL)
                and (data.get("shape") is None or _SHAPE.fullmatch(data["shape"]))
            ):
                raise InventoryError(f"{path}: malformed manual-review entry of {e['key']!r}")
            rid = data.get("id")
            if rid is None:
                old = True
                rid = (
                    f"mr-{sha256_hex(repr((e['kind'], e['key'], e.get('rule'), i)).encode())[:12]}"
                )
            cause = data.get("caused_by")
            seen = found.get(rid)
            packages = (*(seen.packages if seen else ()), e["package"])
            if seen is not None and seen.caused_by is None:
                cause = None
            found[rid] = _Review(
                rid, e["kind"], e["key"], tuple(dict.fromkeys(packages)), data, cause
            )
    return list(found.values()), old


@dataclass(frozen=True)
class BriefsResult:
    index: Row
    briefs: tuple[Row, ...]
    warnings: tuple[str, ...]


@dataclass(frozen=True)
class _Place:
    """Where an entry's code is: the *node* to read, which is its function or, with none, its
    statement, and the *range* of lines an edit of it stays in.
    """

    name: str | None
    node: Node | None = None
    statement: str | None = None
    function: Row | None = None
    range: Row | None = None


class _Builder:
    def __init__(
        self, context: _Context, reviews: list[_Review], old: bool, target: _TargetNames | None
    ) -> None:
        self.ctx = context
        self.target = target
        self.reviews = {r.id: r for r in reviews}
        self.old = old
        """An entry does not say which function it is about."""
        self._places: dict[str, _Place] = {}

    def _own(self, r: _Review) -> str:
        record = self.ctx.records.get((r.kind, r.key))
        name = record.fields.get("name") if record is not None else None
        return str(name) if isinstance(name, str) else r.key

    def _library(self, r: _Review) -> str:
        """The lowercase name of the web resource whose function the entry is about, or ""."""
        library = r.data.get("library")
        if library is not None:
            return library
        return self._own(r).lower() if r.kind == "web_resource" else ""

    def _place(self, r: _Review) -> _Place:
        if r.id not in self._places:
            self._places[r.id] = self._find(r)
        return self._places[r.id]

    def _find(self, r: _Review) -> _Place:
        library = self._library(r)
        script = self.ctx.scripts.get(library)
        line = r.data.get("line") if r.kind == "web_resource" else None
        name = r.data.get("function")
        if script is None or (line is None and name is None):
            return _Place(name)
        code = script.code
        statement = None
        if line is not None:
            keys = ("shape", "function", "snippet")
            statement = code.statement(line, *(r.data.get(k) for k in keys))
        fn = code.function(name, line, statement)
        node = fn if fn is not None else statement
        if node is None:
            return _Place(name)
        if fn is not None and fn.id in code.names:
            name = _utf8(code.names[fn.id])
        shown = code.whole(fn) if fn is not None else node
        record = script.record
        where = self.ctx.file(record.kind, record.key, record.artifacts[0].path).location
        return _Place(
            name,
            node,
            code.source(statement) if statement is not None else None,
            code.describe(fn, name) if fn is not None else None,
            {**where, **_lines(shown)},
        )

    def _head(self, r: _Review) -> Row:
        head: Row = {"id": r.id, "kind": r.kind, "key": r.key, "name": self._own(r)}
        head["packages"] = list(r.packages)
        keys = ("rule", "file", "line", "reason", "replacement", "return_use", "library", "snippet")
        return head | {k: r.data[k] for k in keys if k in r.data}

    def site(self, r: _Review, caused: list[_Review]) -> Row:
        at, library = self._place(r), self._library(r)
        name = at.name
        registered = self.ctx.registrations(library, name) if name else []
        near = registered or self.ctx.library_registrations(library)
        tables = [str(x["entity"]) for x in near]
        return {
            **self._head(r),
            "edit_file": self.ctx.file(r.kind, r.key, r.data["file"]).location,
            "statement": at.statement,
            "function": at.function,
            "range": at.range,
            "intended_change": None,
            "callers": self.ctx.callers(library, name) if name and library else [],
            "registrations": registered,
            "target_names": self._target_names(at.node, tables),
            "requirements": self.ctx.requirements(r.packages, r.kind, r.key, library, name),
            "caused": [self._caused(c, at.function) for c in caused],
        }

    def _target_names(self, node: Node | None, tables: list[str]) -> Row:
        if self.target is None:
            why = "no --target-inventory was given"
            return {"status": "not_run", "reason": why, "names": []}
        return self.target.read(node, tables)

    def _caused(self, r: _Review, shown: Row | None) -> Row:
        """An entry that repeats its cause. Its function is given where it is another one, since
        the cause's fix can need an edit there too.
        """
        at = self._place(r)
        row = {**self._head(r), "function_name": at.name, "range": at.range}
        return row if at.function == shown else {**row, "function": at.function}

    @cached_property
    def _converted(self) -> list[tuple[_Script, str, list[Row]]]:
        """Each registered function that convert changed and left no entry in or about."""
        out: list[tuple[_Script, str, list[Row]]] = []
        if self.old:
            return out
        named: set[tuple[str, str | None]] = set()
        sites: dict[str, list[Node]] = {}
        unplaced: set[str] = set()
        for r in self.reviews.values():
            library, at = self._library(r), self._place(r)
            named.add((library, at.name))
            if at.node is not None:
                sites.setdefault(library, []).append(at.node)
            elif r.kind == "web_resource":
                unplaced.add(library)
        for library, script in self.ctx.scripts.items():
            if script.text == script.original or library in unplaced:
                continue
            for name, found in script.code.functions.items():
                before = script.before.functions.get(name, [])
                if len(found) != 1 or len(before) != 1 or (library, name) in named:
                    continue
                low, high = found[0].start_byte, found[0].end_byte
                if any(low <= n.start_byte and n.end_byte <= high for n in sites.get(library, ())):
                    continue
                if script.code.source(found[0]) == script.before.source(before[0]):
                    continue
                if rows := self.ctx.registrations(library, name):
                    out.append((script, name, rows))
        return out

    def example(self, sites: list[Row]) -> Row | None:
        """A converted function registered as one of *sites* is: the same form event or a ribbon
        command first, else any form event for a form one. The shortest wins.
        """

        def kinds(rows: Iterable[Row]) -> set[tuple[str, str]]:
            return {(r["kind"], str(r.get("event") or "").lower()) for r in rows}

        wanted = kinds(r for s in sites for r in s["registrations"])
        best: tuple[tuple[bool, int, str, str], Row] | None = None
        for script, name, rows in self._converted:
            have = kinds(rows)
            if not {k for k, _ in have} & {k for k, _ in wanted}:
                continue
            code, before = script.code, script.before
            text = code.source(code.whole(code.functions[name][0]))
            rank = (not have & wanted, len(text), script.name, name)
            if best is None or rank < best[0]:
                best = (
                    rank,
                    {
                        "name": script.name,
                        "function": name,
                        "file": self.ctx.file(
                            script.record.kind, script.record.key, script.record.artifacts[0].path
                        ).location,
                        "registrations": rows,
                        "original": before.source(before.whole(before.functions[name][0])),
                        "converted": text,
                    },
                )
        return best[1] if best is not None else None

    def build(self, wanted_shape: str | None, wanted_rule: str | None) -> list[Row]:
        """The briefs, those that unblock most first; *wanted_shape* and *wanted_rule* keep only
        the ones they name, each still whole.
        """
        caused: dict[str, list[_Review]] = {}
        groups: dict[tuple[str, str | None], list[_Review]] = {}
        for r in self.reviews.values():
            if r.caused_by is not None and r.caused_by in self.reviews:
                caused.setdefault(r.caused_by, []).append(r)
            else:
                groups.setdefault(r.group, []).append(r)
        briefs: list[Row] = []
        for (brief_id, key), reviews in groups.items():
            under = [c for r in reviews for c in caused.get(r.id, ())]
            rules = sorted({x.data["rule"] for x in (*reviews, *under)})
            if wanted_shape not in (None, brief_id) or wanted_rule not in (None, *rules):
                continue
            sites = [self.site(r, caused.get(r.id, [])) for r in reviews]
            sites.sort(key=lambda s: (-len(s["caused"]), s["name"], s["line"] or 0, s["id"]))
            briefs.append(
                {
                    "schema_version": SCHEMA_VERSION,
                    "id": brief_id,
                    "shape": key,
                    "component": None if key else f"{reviews[0].kind}:{reviews[0].key}",
                    "rules": rules,
                    "unblocks": len(reviews) + len(under),
                    "note": NOTE,
                    "sites": sites,
                    "converted_example": self.example(sites),
                }
            )
        if not briefs and (wanted_shape or wanted_rule):
            asked = [f"--shape {wanted_shape}"] if wanted_shape else []
            asked += [f"--rule {wanted_rule}"] if wanted_rule else []
            raise InventoryError(f"no review brief matches {' and '.join(asked)}")
        briefs.sort(key=lambda b: (-b["unblocks"], b["id"]))
        return briefs


def build_briefs(
    inventory: Path,
    convert_out: Path,
    packages_dir: Path,
    out: Path,
    *,
    target_inventory: Path | None = None,
    wanted_shape: str | None = None,
    wanted_rule: str | None = None,
) -> BriefsResult:
    """Write one brief per shape, and per component with no shape, of the ledger's entries.

    Raises:
        InventoryError: an input is unreadable or made from another inventory, *out* is not empty
            or is inside an input, or *wanted_shape* and *wanted_rule* match no brief.
    """
    for source in (inventory, convert_out, packages_dir, target_inventory):
        if source is not None:
            require_outside(out, source)
    require_new_folder(out)
    inv = read_inventory(inventory)
    manifest = sha256_hex((inventory / MANIFEST_NAME).read_bytes())
    ledger_path = convert_out / LEDGER_NAME
    ledger = read_ledger(ledger_path)
    packages = read_packages(packages_dir)
    require_made_from("convert output", ledger.get("inventory"), manifest, "convert")
    require_made_from("packages folder", packages.index.get("inventory"), manifest, "packages")
    entries = cast(list[Row], ledger["entries"])
    reviews, old = _reviews(ledger_path, entries)
    target = read_inventory(target_inventory) if target_inventory is not None else None
    context = _Context(inventory, inv, ledger_path, entries, packages)
    names = _TargetNames(target) if target is not None else None
    briefs = _Builder(context, reviews, old, names).build(wanted_shape, wanted_rule)
    index: Row = {
        "schema_version": SCHEMA_VERSION,
        "inventory": {"manifest_sha256": manifest},
        "ledger_sha256": sha256_hex(ledger_path.read_bytes()),
        "packages_sha256": packages.sha256,
        "note": NOTE,
        "narrowed_to": {"shape": wanted_shape, "rule": wanted_rule},
        "entries": sum(b["unblocks"] for b in briefs),
        "causes": sum(len(b["sites"]) for b in briefs),
        "shapes": sum(b["shape"] is not None for b in briefs),
        "components": sum(b["shape"] is None for b in briefs),
        "briefs": [
            {
                "id": b["id"],
                "shape": b["shape"],
                "component": b["component"],
                "rules": b["rules"],
                "unblocks": b["unblocks"],
                "sites": len(b["sites"]),
                "json": f"{b['id']}.json",
                "markdown": f"{b['id']}.md",
            }
            for b in briefs
        ],
    }
    out.mkdir(parents=True, exist_ok=True)
    for name, data in ((INDEX_NAME, index), *((f"{b['id']}.json", b) for b in briefs)):
        text = json.dumps(data, ensure_ascii=False, indent=2) + "\n"
        (out / name).write_text(text, encoding="utf-8")
    for b in briefs:
        (out / f"{b['id']}.md").write_text(render_markdown(b), encoding="utf-8")
    return BriefsResult(
        index, tuple(briefs), ((OLD_LEDGER,) if old else ()) + tuple(context.warnings)
    )


def _fence(text: str, language: str = "js") -> str:
    """*text* as a code block whose fence is longer than any run of backticks in it."""
    ticks = "`" * max(3, *(len(m) + 1 for m in re.findall(r"`+", text)), 3)
    return f"{ticks}{language}\n{text}\n{ticks}"


def _registration_line(r: Row) -> str:
    where = f"line {r['line']}" if r["line"] is not None else "line not known"
    if r["kind"] == "form":
        event = " ".join(filter(None, (r.get("event"), r.get("attribute"))))
        passes = {
            True: "",
            False: ", without the execution context",
            None: ", execution context not known",
        }[r["passes_execution_context"]]
        off = ", disabled" if r["enabled"] is False else ""
        extra = f", parameters `{r['parameters']}`" if r.get("parameters") else ""
        return (
            f"form {r['entity']} / {r['form']}: {event or 'event not known'}"
            f"{extra}{passes}{off} ({where})"
        )
    entity = r["entity"] or "the application"
    if "rule" in r:
        used = ", ".join(r["commands"]) or "no command in this diff"
        return f"ribbon of {entity}: rule {r['rule'] or 'with no id'} of {used} ({where})"
    extra = f", parameters {', '.join(r['parameters'])}" if r.get("parameters") else ""
    return f"ribbon of {entity}: command {r.get('command') or 'not known'}{extra} ({where})"


def _name_line(n: Row) -> str:
    head = f"{n['kind']} `{n['name']}`"
    if n["kind"] == "column":
        head += f" of {n['table']}"
    if n["state"] != "found":
        return f"{head}: {n['state']}, {n['reason']}"
    navs = ", ".join(f"`{v}` to {k}" for k, v in n.get("navigation_properties", {}).items())
    return f"{head}: `{n['web_api_name']}`" + (f"; write it through {navs}" if navs else "")


def _bullets(title: str, rows: Iterable[str], none: str = "none found") -> list[str]:
    return [f"{title}:", "", *([f"- {r}" for r in rows] or [f"- {none}"]), ""]


def render_markdown(brief: Row) -> str:
    """One brief as a shorter page to read; its JSON has every field."""
    out = [f"# Review brief: {brief['shape'] or brief['component']}", ""]
    out += [
        f"{brief['unblocks']} entries: {len(brief['sites'])} to decide, the others only"
        f" repeat them. Rules: {', '.join(brief['rules'])}.",
        "",
        brief["note"],
        "",
    ]
    if example := brief["converted_example"]:
        out += [
            f"## Already converted: `{example['function']}` in {example['name']}",
            "",
            *_bullets("Registered on", map(_registration_line, example["registrations"])),
            _fence(example["original"]),
            "",
            "became",
            "",
            _fence(example["converted"]),
            "",
        ]
    shown: dict[tuple[str, int], int] = {}
    for n, s in enumerate(brief["sites"], 1):
        where = f", line {s['line']}" if s["line"] is not None else ""
        out += [f"## Site {n}: {s['name']}{where}", "", f"- entry: {s['id']}, rule {s['rule']}"]
        out += [f"- why it was left: {s['reason']}"]
        if s.get("replacement"):
            out += [f"- replacement: {s['replacement']}"]
        edit = s["edit_file"]
        out += [f"- file of the entry: `{edit['path']}` ({edit['in']})"]
        if s["range"] and s["range"]["path"] != edit["path"]:
            out += [f"- file of the function: `{s['range']['path']}` ({s['range']['in']})"]
        out += [""]
        if fn := s["function"]:
            key = (str(s["range"]["path"]), fn["start_line"])
            lines = f"lines {fn['start_line']} to {fn['end_line']}"
            head = f"Function `{fn['name'] or 'with no name'}`, {lines}"
            if key in shown:
                out += [f"{head}: see site {shown[key]}.", ""]
            else:
                shown[key] = n
                out += [f"{head}, parameters: {', '.join(fn['parameters']) or 'none'}", ""]
                out += [_fence(fn["text"]), ""]
        if s["statement"] and (s["function"] is None or s["statement"] != s["function"]["text"]):
            out += ["The statement:", "", _fence(s["statement"]), ""]
        out += _bullets(
            "Callers",
            (
                f"{c['name']}, line {c['line']}"
                + (f", in `{c['function']}`" if c["function"] else "")
                + f" ({c['kind']})"
                for c in s["callers"]
            ),
        )
        out += _bullets("Registrations", map(_registration_line, s["registrations"]))
        names = s["target_names"]
        none = names.get("reason", "none found")
        out += _bullets("Names in the target", map(_name_line, names["names"]), none)
        out += _bullets(
            "Verification requirements",
            (
                f"{r['id']}: {r['kind']} of {r['member']} in {r['package']}"
                for r in s["requirements"]
            ),
        )
        if s["caused"]:
            out += ["Entries that only repeat this one:", ""]
        for c in s["caused"]:
            at = f", line {c['line']}" if c["line"] is not None else ""
            inside = f", function `{c['function_name']}`" if c["function_name"] else ""
            out += [f"- {c['id']}: {c['name']}{at}{inside}, rule {c['rule']}: {c['reason']}"]
            if c.get("function"):
                out += ["", _fence(c["function"]["text"]), ""]
        if s["caused"]:
            out += [""]
    return "\n".join(out).rstrip() + "\n"
