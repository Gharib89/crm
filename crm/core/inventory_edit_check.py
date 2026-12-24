"""Check one edited script against a target migration inventory: read only (ADR 0034).

`check_edit` judges a script that a person or an agent wrote. It writes no code and gives no
score. It reports a list of checks; the one it holds, ``web_api_names`` (`inventory_edit_judge`
adds the ones that need a review brief), reads the names the
script spells out in Web API URLs, in their query options, in ``@odata.bind`` keys and in
``Xrm.WebApi`` arguments, and looks each one up in the target (`crm.core.inventory_names`).

A URL is followed through variables with the follow convert uses (`Scopes`, `expand`). What the
script does not spell out is a hole in the text: a hole where a value goes is ignored, and one
where a name goes, or joined to the end of finished text, is listed as ``unchecked``. So is a
query option, a bind key, a base address or a record the reader cannot tie to a table, a text or
record that a call it does not follow can change, and an address that gets more text where it is
not followed (`_Reader._goes_on`). Not read at all: the plain keys of a body sent without
``Xrm.WebApi``, and ``@odata.type``.
"""

from __future__ import annotations

import re
from collections import Counter
from collections.abc import Callable, Iterator
from dataclasses import asdict, dataclass, field, replace
from functools import partial
from pathlib import Path
from typing import TYPE_CHECKING, Any

from crm.core.code_parse import error_count, parse
from crm.core.inventory import InventoryError, normalize_text, read_inventory
from crm.core.inventory_names import FOUND, NOT_ANSWERED, UNKNOWN, Answer, Names, Use
from crm.core.inventory_odata import Scopes, check_target, expand, target_of, url_chains
from crm.core.inventory_transforms import walk

if TYPE_CHECKING:
    from tree_sitter import Node

UNCHECKED = "unchecked"
NAME_STATES = (UNKNOWN, NOT_ANSWERED, UNCHECKED)
"""What a listed name reads; a name the target holds is only counted."""
NOTE = (
    "a pass says that the names the script spells out exist in the target inventory. It does not"
    " cover the names listed as unchecked, and it is not `complete`: that needs `crm inventory"
    " verify`."
)
TABLE, ENTITY_SET, COLUMN = "table", "entity set", "column"
NAVIGATION, OPERATION, QUERY = "navigation property", "operation", "query"
_TARGET = "the target"
_RUN_TIME = "built at run time"
_HOLE = "\x00"
"""Stands in for a piece of text the script builds at run time."""

_API_PATH = "api/data/"
_API = re.compile(
    rf"(?<!\w){_API_PATH}(?:v\d+\.\d+|v[\d.\x00]*(?=/|$)|v[\d.]+|v?\x00)", re.IGNORECASE
)
"""The address up to its version, any part of which can be built at run time."""
_URL_END = re.compile(r"\s+HTTP/\d|#")
"""What ends a URL in a longer text: the protocol of a ``$batch`` request line, or a fragment."""
_NAME = re.compile(r"[A-Za-z_]\w*")
_OPTION_NAMES = ("$select", "$orderby", "$expand", "$filter")
_OPTION = re.compile(r"\$(?:select|filter|expand|orderby)(?:=|['\"`]$)", re.IGNORECASE)
"""A query option with its value, or alone as the whole end of a literal."""
_V2 = re.compile(r"OrganizationData\.svc", re.IGNORECASE)
_BIND = "@odata.bind"
_WEBAPI = re.compile(r"(?i)(?:^|\.)webapi(?:\.(?:online|offline))?$")
_METHODS = {
    "retrieveRecord": (2, None),
    "retrieveMultipleRecords": (1, None),
    "createRecord": (None, 1),
    "updateRecord": (None, 2),
    "deleteRecord": (None, None),
}
"""The Xrm.WebApi methods, with the position of their query options and of their record."""
_KEEPS_RECORD = re.compile(
    r"^(?:console|JSON)\.|^Object\.(?:keys|values|entries|freeze)$"
    r"|(?:\.|\[['\"])(?:createRecord|updateRecord)(?:['\"]\])?$"
)
"""The calls that take a record and leave its keys alone."""
_ADDS = re.compile(r"(?:\.|\[['\"])(?:push|unshift|splice)(?:['\"]\])?$")
_LITERALS = frozenset(("string", "template_string", "number", "true", "false", "null", "undefined"))
_EXECUTES = frozenset(("execute", "executeMultiple"))
_MEMBERS = ("member_expression", "subscript_expression")
_TEXTS = ("string", "template_string", "property_identifier")
_TESTS = ("binary_expression", "unary_expression", "parenthesized_expression")
"""What a method stands in where the script only tests that it is there."""
_ASSIGNS = ("assignment_expression", "augmented_assignment_expression")
_FUNCTIONS = (
    "function_declaration", "function_expression", "arrow_function", "method_definition"
)  # fmt: skip
_METADATA_SETS = frozenset(
    (
        "EntityDefinitions",
        "GlobalOptionSetDefinitions",
        "ManagedPropertyDefinitions",
        "RelationshipDefinitions",
    )
)
_SEGMENT = re.compile(r"([^(]*)(\(.*\))?", re.S)
_GUID = re.compile(r"\(\s*'?(?:[0-9a-fA-F-]{36}|\x00)'?\s*\)")
_PERCENT = re.compile(r"%([0-7][0-9a-fA-F])")
_DIRECTION = re.compile(r"\s+(?:asc|desc)\s*$")
_KEY_NAME = re.compile(r"[(,]\s*([^=,()']+?)\s*=")
_KEY_GOES_ON = re.compile(r"[')\w]\x00")
"""A run-time piece after a finished key value, or after the key."""
_NAMESPACE = "Microsoft.Dynamics.CRM."
_UNREAD_OPTIONS = {
    "$apply": "this check does not read the columns of an aggregation",
    "fetchxml": "this check does not read the names in FetchXML",
}
_COMPARES = frozenset(("eq", "ne", "gt", "ge", "lt", "le", "add", "sub", "mul", "div", "mod"))
_WORDS = _COMPARES | {"and", "or", "not", "in", "has", "true", "false", "null", "asc", "desc"}
_FILTER = re.compile(
    r"""(?P<ws>[\s+]+)
    |(?P<str>'(?:[^']|'')*')
    |(?P<value>[0-9a-fA-F]{8}-[0-9a-fA-F-]{27}|-?\d(?:[\w:.\-]|(?<=[:.\-T])\x00)*|@\w+)
    |(?P<name>[\w$.\x00]+(?:/[\w$.\x00]+)*)
    |(?P<punct>[()\[\],:=/])""",
    re.X,
)


@dataclass(frozen=True)
class NameRow:
    """One name the check did not find in the target or could not look up."""

    state: str
    line: int
    kind: str
    name: str
    looked_up_on: str | None
    reason: str


@dataclass(frozen=True)
class Failure:
    """One thing a check found wrong, at a *line* of the *text* it names."""

    line: int | None
    reason: str
    text: str = "edited"
    """``edited``, or ``original`` for a line the edit took away."""

    def to_dict(self) -> dict[str, Any]:
        return {"line": self.line, "in": self.text, "reason": self.reason}


@dataclass(frozen=True)
class Check:
    check: str
    status: str
    reasons: tuple[str, ...] = ()
    """Why the check did not run or could not answer in full, or what to know about a pass."""
    checked: int | None = None
    """How many of the script's names the target gave an answer for; None on any other check."""
    names: tuple[NameRow, ...] = ()
    failures: tuple[Failure, ...] = ()

    def to_dict(self) -> dict[str, Any]:
        row = asdict(self)
        if self.checked is None:
            del row["checked"], row["names"]
        row["failures"] = [f.to_dict() for f in self.failures]
        return row


@dataclass(frozen=True)
class EditReport:
    script: str
    target_inventory: str | None
    checks: tuple[Check, ...]
    note: str = NOTE

    @property
    def ok(self) -> bool:
        """No check failed; one that did not run is not a failure of the script."""
        return all(c.status != "fail" for c in self.checks)

    @property
    def result(self) -> str:
        """The one answer: ``fail`` when a check failed, ``pass`` when at least one passed."""
        if not self.ok:
            return "fail"
        return "pass" if any(c.status == "pass" for c in self.checks) else "not_run"

    @property
    def not_run(self) -> list[str]:
        return [c.check for c in self.checks if c.status == "not_run"]

    def warnings(self) -> list[str]:
        """The stderr warning for each check that did not run."""
        return [
            f"{c.check} did not run: {'; '.join(c.reasons)}"
            for c in self.checks
            if c.status == "not_run"
        ]

    def rows(self) -> list[list[Any]]:
        """One terminal row per failure and reason of a check, or one for a check with neither."""
        out: list[list[Any]] = []
        for c in self.checks:
            for f in c.failures:
                where = "" if f.text == "edited" else f"{f.line} ({f.text})"
                out.append([c.check, c.status, where or f.line or "", f.reason])
            for reason in c.reasons or ([] if c.failures else [""]):
                out.append([c.check, c.status, "", reason])
        return out

    def error(self) -> str | None:
        """The failure in one line, or None when no check failed."""
        found: list[str] = []
        for c in self.checks:
            if c.status == "fail" and c.checked is not None:
                n = sum(r.state == UNKNOWN for r in c.names)
                found.append(f"the target inventory lacks {n} name(s) the script uses")
            elif c.status == "fail":
                first = c.failures[0]
                at = f"line {first.line} of the {first.text} file: " if first.line else ""
                more = f" (and {len(c.failures) - 1} more)" if len(c.failures) > 1 else ""
                found.append(f"{c.check}: {at}{first.reason}{more}")
        return "; ".join(found) or None

    def to_dict(self) -> dict[str, Any]:
        return {
            "script": self.script,
            "target_inventory": self.target_inventory,
            "result": self.result,
            "not_run": self.not_run,
            "checks": [c.to_dict() for c in self.checks],
            "note": self.note,
        }


@dataclass(frozen=True)
class _Text:
    """Text the script builds, with the line each character comes from."""

    text: str
    lines: tuple[int, ...]

    def __getitem__(self, part: slice) -> _Text:
        return _Text(self.text[part], self.lines[part])

    @property
    def line(self) -> int:
        """The line of the first character that is not a space."""
        lead = len(self.text) - len(self.text.lstrip())
        return self.lines[min(lead, len(self.lines) - 1)] if self.lines else 0

    @property
    def name(self) -> str:
        return self.text.strip()

    @property
    def appended(self) -> bool:
        """Whether a run-time piece, which can go on with more names, ends a longer text."""
        return len(self.name) > 1 and self.name.endswith(_HOLE)

    @property
    def shown(self) -> str:
        """The text for a report, each run-time piece as ``{...}``, cut to a readable length."""
        text = " ".join(self.text.replace(_HOLE, "{...}").split())
        return text if len(text) <= 80 else text[:77] + "..."

    def decoded(self) -> _Text:
        """The text with its percent-encoded ASCII characters decoded."""
        chars: list[str] = []
        lines: list[int] = []
        at = 0
        while at < len(self.text):
            m = _PERCENT.match(self.text, at)
            chars.append(chr(int(m.group(1), 16)) if m else self.text[at])
            lines.append(self.lines[at])
            at = m.end() if m else at + 1
        return _Text("".join(chars), tuple(lines))

    def split(self, separator: str) -> Iterator[_Text]:
        """The parts between each *separator* outside quotes and parentheses."""
        depth, quoted, start = 0, False, 0
        for i, c in enumerate(self.text):
            if c == "'":
                quoted = not quoted
            elif not quoted and c in "()":
                depth += 1 if c == "(" else -1
            elif not quoted and depth == 0 and c == separator:
                yield self[start:i]
                start = i + 1
        yield self[start:]


def raw_text(node: Node | None) -> str:
    """The text of *node*, empty for none."""
    return (node.text or b"").decode("utf-8", "replace") if node is not None else ""


def _line(node: Node) -> int:
    return node.start_point[0] + 1


def _escape(text: str) -> str:
    """The character a JavaScript escape sequence stands for."""
    if m := re.fullmatch(r"\\(?:x|u\{?)([0-9a-fA-F]+)\}?", text):
        code = int(m.group(1), 16)
        return chr(code) if code < 0xD800 or 0xDFFF < code <= 0x10FFFF else "\ufffd"
    return {"n": " ", "r": " ", "t": " ", "\n": ""}.get(text[1:], text[1:])


@dataclass
class _Reader:
    """Reads every Web API name of one script and looks it up."""

    root: Node
    target: Names
    rows: dict[NameRow, None] = field(default_factory=dict[NameRow, None])
    found: set[tuple[int, str, str, str | None]] = field(
        default_factory=set[tuple[int, str, str, "str | None"]]
    )
    used: set[int] = field(default_factory=set[int])
    """The ids of the literals a URL, an option list or a bind key was read from."""
    records: set[tuple[int, str]] = field(default_factory=set[tuple[int, str]])
    """The variables whose record is being read, so one that holds itself ends."""
    unsettled: str = ""
    """Why a name being read may not be the one that is sent; an unknown one is then unchecked."""
    deleted: frozenset[str] = frozenset()
    """The keys the script deletes from the record being read."""

    def __post_init__(self) -> None:
        self.nodes = walk(self.root)
        self.scopes = Scopes(self.root)
        self.named: dict[tuple[str, str], list[Node]] = {}
        """Each member, call, function and undeclared name, by what it is and each of its names."""
        self.bound: dict[tuple[int, str], list[Node]] = {}
        """Each place that names a variable or a parameter of the script."""
        for n in self.nodes:
            if n.type in ("identifier", "shorthand_property_identifier"):
                if (binding := self.scopes.resolve(n)) is not None:
                    self.bound.setdefault(binding, []).append(n)
                else:
                    self.named.setdefault(("undeclared", raw_text(n)), []).append(n)
            elif n.type in _MEMBERS:
                self.named.setdefault(("member", _last_name(n)), []).append(n)
            elif n.type == "call_expression":
                self.named.setdefault(("call", _called(n)), []).append(n)
            elif n.type in _FUNCTIONS:
                for name in _function_names(n):
                    self.named.setdefault(("function", name), []).append(n)

    def read(self) -> None:
        for node in self.nodes:
            if node.type == "call_expression":
                self._call(node)
            else:
                self._renamed(node)
        self._urls()
        self._bind_keys()
        self._left_over()

    def _unchecked(self, line: int, kind: str, name: str, on: str | None, reason: str) -> None:
        self.rows[NameRow(UNCHECKED, line, kind, name, on, reason)] = None

    def _record(
        self, kind: str, text: _Text, on: str | None, answer: Answer, name: str | None = None
    ) -> str | None:
        """Count or list *text*'s name by its *answer*; returns the table it leads to."""
        name = name or text.name
        if answer.state == FOUND:
            self.found.add((text.line, kind, name, on))
        elif self.unsettled and answer.state == UNKNOWN:
            self._unchecked(text.line, kind, name, on, self.unsettled)
        else:
            self.rows[NameRow(answer.state, text.line, kind, name, on, answer.reason)] = None
        return answer.table

    def _tail(self, text: _Text, table: str | None) -> None:
        """List *text*, which a run-time piece goes on from where no name is read."""
        why = f"what follows is {_RUN_TIME} and can hold more names"
        self._unchecked(text.line, QUERY, text.shown, _on(table), why)

    def _text_of(self, node: Node, via: tuple[Any, ...] = ()) -> _Text:
        """The text of the expression *node*, its variables followed, each other piece a hole."""
        chars: list[str] = []
        lines: list[int] = []

        def add(text: str, line: int) -> None:
            for c in text:
                chars.append(c)
                lines.append(line)
                line += c == "\n"

        for leaf in expand(node, self.scopes, via=via):
            if leaf.node.type not in ("string", "template_string"):
                add(_HOLE, _line(leaf.node))
                continue
            self.used.add(leaf.node.id)
            for part in leaf.node.named_children:
                if part.type == "escape_sequence":
                    add(_escape(raw_text(part)), _line(part))
                elif part.type == "template_substitution" and part.named_child_count == 1:
                    inner = self._text_of(part.named_children[0], leaf.via)
                    chars += inner.text
                    lines += inner.lines
                else:
                    add(raw_text(part), _line(part))
        return _Text("".join(chars), tuple(lines))

    def _call(self, call: Node) -> None:
        """Read the arguments of an ``Xrm.WebApi`` call."""
        function, given = (call.child_by_field_name(f) for f in ("function", "arguments"))
        if function is None or given is None or function.type not in _MEMBERS:
            return
        receiver, prop = _member_of(function)
        method = raw_text(prop).strip("'\"") if prop is not None else ""
        if receiver is None or (method not in _METHODS and method not in _EXECUTES):
            return
        args = [a for a in given.named_children if a.type != "comment"]
        if not self._is_webapi(receiver):
            if method in _METHODS and args:
                why = f"this check cannot tell that `{_short(receiver)}` is Xrm.WebApi"
                self._unchecked(_line(args[0]), TABLE, _short(args[0]), _TARGET, why)
            return
        if method in _EXECUTES:
            why = "the target inventory does not record the operation a request object names"
            self._unchecked(_line(call), OPERATION, method, None, why)
            return
        if not args:
            return
        table = self._name(TABLE, self._text_of(args[0]), _TARGET, self.target.table)
        options, record = _METHODS[method]
        if options is not None and len(args) > options:
            if args[options].type not in ("null", "undefined"):
                self._options(self._text_of(args[options]), table)
        if record is not None and len(args) > record:
            self._body(args[record], table, call)

    def _is_webapi(self, node: Node) -> bool:
        """Whether *node* is ``Xrm.WebApi``, directly or through a variable."""
        if node.type == "identifier":
            binding = self.scopes.resolve(node)
            if binding is not None and self.scopes.why_not_at(binding, node) is None:
                node = self.scopes.values[binding][0]
        return _WEBAPI.search(re.sub(r"\s+", "", raw_text(node))) is not None

    def _renamed(self, node: Node) -> None:
        """List an ``Xrm.WebApi`` method that is taken off it and not called there."""
        if node.type in _MEMBERS:
            source, key = _member_of(node)
            home = node.parent
            if key is None or home is None or raw_text(key).strip("'\"") not in _METHODS:
                return
            if home.child_by_field_name("function") == node or home.type in _TESTS:
                return
        elif node.type == "variable_declarator":
            pattern, source = (node.child_by_field_name(f) for f in ("name", "value"))
            if pattern is None or pattern.type != "object_pattern":
                return
            if _METHODS.keys().isdisjoint(re.findall(r"\w+", raw_text(pattern))):
                return
        else:
            return
        if source is not None and self._is_webapi(source):
            why = "the script calls this under another name, which this check does not follow"
            self._unchecked(_line(node), OPERATION, _short(node), None, why)

    def _spelled(self, kind: str, name: str, text: _Text, on: str | None) -> bool:
        """Whether the script spells *name* out; lists *text*, which holds it, where not."""
        if _HOLE in name:
            why = f"the name is {_RUN_TIME}"
        elif not _NAME.fullmatch(name):
            why = "this is not spelled as a name"
        else:
            return True
        self._unchecked(text.line, kind, text.shown, on, why)
        return False

    def _name(
        self, kind: str, text: _Text, on: str | None, look: Callable[[str], Answer]
    ) -> str | None:
        """Look one whole *text* up with *look*, or list it when a piece of it is not known."""
        if not text.name or not self._spelled(kind, text.name, text, on):
            return None
        return self._record(kind, text, on, look(text.name))

    def _urls(self) -> None:
        """Read each Web API URL, from the literal that holds its ``/api/data/`` address."""
        literals = [
            n
            for n in self.nodes
            if n.type in ("string", "template_string") and _API_PATH in raw_text(n).lower()
        ]
        held = self.scopes.held()
        for chain in url_chains(literals, self.scopes, templates=True):
            text = self._text_of(chain)
            if chain.id in held:
                binding = held[chain.id]
                reads = self.scopes.reads.get(binding, [])
                if reads and all(self._followed(binding, r) for r in reads):
                    continue
                for read in reads:
                    again = _passed_through(read)
                    if again and any(_holds(v, read) for v in self.scopes.values[binding]):
                        self.unsettled = f"`.{again}(...)` can change this name"
            method = _passed_through(chain)
            if method is not None:
                why = f"the address goes through `.{method}(...)`, which this check does not follow"
                self._unchecked(text.line, QUERY, text.shown, None, why)
                self.unsettled = f"`.{method}(...)` can change this name"
            starts = list(_API.finditer(text.text))
            for i, m in enumerate(starts):
                last = i + 1 == len(starts)
                end = _URL_END.search(text.text, m.end())
                stop = min(
                    end.start() if end else len(text.text),
                    len(text.text) if last else starts[i + 1].start(),
                )
                rest = text[slice(m.end(), stop)]
                if rest.text.strip("/"):
                    self._url(rest)
                    if last and method is None and self._goes_on(chain, set()):
                        why = "the script adds text to this address where this check does not look"
                        self._unchecked(text.line, QUERY, text.shown, None, why)
                else:
                    why = "the names added to this address are not in a place this check can follow"
                    self._unchecked(text.line, QUERY, text.shown, None, why)
            self.unsettled = ""

    def _followed(self, binding: tuple[int, str], read: Node) -> bool:
        """Whether `expand` takes the variable *binding* to its value at *read*."""
        return read.type == "identifier" and self.scopes.why_not_at(binding, read) is None

    def _goes_on(self, node: Node, seen: set[Any]) -> bool:
        """Whether the script joins more text to that of *node* where no chain was followed.

        *seen* holds the nodes and the names already looked at.
        """
        if node.id in seen:
            return False
        first = not seen
        seen.add(node.id)
        whole, joined, picked = _whole(node)
        uses = self._uses(whole, first and not picked, seen)
        return joined or any(self._goes_on(use, seen) for use in uses)

    def _uses(self, node: Node, read: bool, seen: set[Any]) -> list[Node]:
        """Where the value of *node* comes back.

        That is its variable, or by name alone its property, the calls of the function that
        returns it, and the parameter it is passed as. With *read*, the value is an address whose
        chains are read already, so the places `expand` follows it to are left out.
        """
        home = node.parent
        if home is None:
            return []
        if node.type == "shorthand_property_identifier":
            return self._known("member", raw_text(node), seen)
        if home.type == "return_statement" or (
            home.type == "arrow_function" and home.child_by_field_name("body") == node
        ):
            while home.type not in _FUNCTIONS and home.parent is not None:
                home = home.parent
            names = _function_names(home)
            return [call for name in names for call in self._known("call", name, seen)]
        if home.type == "arguments" and home.parent is not None:
            at = [a for a in home.named_children if a.type != "comment"].index(node)
            passed = (_called(home.parent), at)
            if passed in seen:
                return []
            seen.add(passed)
            functions = self.named.get(("function", passed[0]), [])
            taken = [p for f in functions for p in _parameters(f)[at : at + 1]]
            return [use for p in taken for use in self._named(p, None, seen)]
        if home.type in (*_ASSIGNS, "variable_declarator", "pair"):
            held = home.child_by_field_name("value") or home.child_by_field_name("right")
            into = _holder(home)
            if held == node and into is not None:
                return self._named(into, node if read else None, seen)
        return []

    def _named(self, into: Node, value: Node | None, seen: set[Any]) -> list[Node]:
        """Each place that names what *into* names, but for the reads followed to *value*."""
        if into.type != "identifier":
            return self._known("member", _last_name(into), seen)
        binding = self.scopes.resolve(into)
        if binding is None:
            return self._known("undeclared", raw_text(into), seen)
        if binding in seen:
            return []
        places = self.bound.get(binding, [])
        if value in self.scopes.values.get(binding, []):
            return [n for n in places if not self._followed(binding, n)]
        seen.add(binding)
        return places

    def _known(self, what: str, name: str, seen: set[Any]) -> list[Node]:
        """What goes by this *name*, the first time a search asks for them."""
        if not name or (what, name) in seen:
            return []
        seen.add((what, name))
        return self.named.get((what, name), [])

    def _url(self, rest: _Text) -> None:
        """Read the path and the query options after ``/api/data/v<n>``."""
        query = rest.text.find("?")
        path = rest if query < 0 else rest[slice(0, query)]
        options = None if query < 0 else rest[slice(query + 1, None)]
        segments = [s for s in path.decoded().split("/") if s.name]
        if segments and segments[0].text.startswith("$"):
            if _HOLE in segments[0].text:
                self._tail(segments[0], None)
            return
        table = self._first_segment(segments[0], options) if segments else None
        for segment in segments[1:]:
            if table is None:
                break
            table = self._segment(segment, table)
        if options is not None:
            self._options(options, table)

    def _first_segment(self, segment: _Text, options: _Text | None) -> str | None:
        """The table an entity set segment names.

        A name with a capital or a publisher prefix can be a function or an action, which no
        inventory records, unless a record key or a system query option follows it. After a
        capital, a key built at run time can be the arguments of a function.
        """
        m = _SEGMENT.fullmatch(segment.text)
        name, key = (m.group(1).strip(), m.group(2) or "") if m else (segment.name, "")
        if not self._spelled(ENTITY_SET, name, segment, _TARGET):
            return None
        answer = self.target.entity_set(name)
        queried = options is not None and "$" in options.text
        capital = name != name.lower()
        record_key = _GUID.fullmatch(key) and not (capital and _HOLE in key)
        operation = key == "()" or (
            (capital or "_" in name) and not record_key and not (queried and not key)
        )
        if name in _METADATA_SETS:
            why = "the target inventory does not record the names of the metadata tables"
            self._unchecked(segment.line, ENTITY_SET, name, _TARGET, why)
            return None
        if answer.state != FOUND and operation and not answer.miscased:
            why = "this can be a function or an action, which the target inventory does not record"
            self._unchecked(segment.line, OPERATION, name, _TARGET, why)
            return None
        if answer.state == UNKNOWN and "_" in name and _HOLE in key and not answer.miscased:
            why = f"{answer.reason}, and an inventory does not record functions"
            answer = replace(answer, reason=why)
        table = self._record(ENTITY_SET, segment, _TARGET, answer, name)
        if table is not None:
            self._key(segment, table)
        return table

    def _key(self, segment: _Text, table: str) -> None:
        """Read the column names of an alternate key."""
        start = segment.text.find("(")
        if start < 0:
            return
        unquoted = re.sub(r"'(?:[^']|'')*'", lambda q: "'" * len(q.group()), segment.text)
        if _KEY_GOES_ON.search(unquoted, start):
            self._tail(segment, table)
        for m in _KEY_NAME.finditer(unquoted, start):
            self._column(segment[slice(m.start(1), m.end(1))], table, "key")

    def _segment(self, segment: _Text, table: str) -> str | None:
        """The table a path segment after the entity set leads to."""
        name = segment.name.split("(")[0]
        if name.startswith("$"):
            if _HOLE in name:
                self._tail(segment, table)
            return table
        if name.startswith(_NAMESPACE):
            cast_to = name.removeprefix(_NAMESPACE)
            if self.target.table(cast_to).state == FOUND:
                return cast_to
            why = "the target inventory does not record functions and actions"
            self._unchecked(segment.line, OPERATION, name, _on(table), why)
            return None
        to = self._column(segment[slice(0, segment.text.find(name) + len(name))], table)
        if to is not None:
            self._key(segment, to)
        return to

    def _column(self, text: _Text, table: str, use: Use = "query") -> str | None:
        """Look a column, or the navigation path to one, up on *table*."""
        head, slash, _ = text.text.rpartition("/")
        at = self._walk(COLUMN, text[slice(0, len(head))], table, self.target.column)
        last = text[slice(len(head) + len(slash), None)]
        return self._walk(COLUMN, last, at, partial(self.target.column, use=use))

    def _walk(
        self, kind: str, path: _Text, at: str | None, look: Callable[[str, str], Answer]
    ) -> str | None:
        """The table a *path* leads to from the table *at*, each part looked up with *look*.

        A type cast (``Microsoft.Dynamics.CRM.<table>``) names the table itself.
        """
        for part in path.split("/"):
            if at is None:
                break
            if part.name.startswith("$"):
                if _HOLE in part.text:
                    self._tail(part, at)
                break
            if part.name.startswith(_NAMESPACE):
                name = part[slice(part.text.find(_NAMESPACE) + len(_NAMESPACE), None)]
                at = self._name(TABLE, name, _TARGET, self.target.table)
            elif part.name:
                at = self._name(kind, part, _on(at), partial(look, at))
        return at

    def _options(self, options: _Text, table: str | None) -> None:
        """Read the query options of a URL, a ``?...`` argument or a nested ``$expand``."""
        options = options[slice(len(options.text) - len(options.text.lstrip("? ")), None)]
        for option in options.split("&"):
            spaced = _Text(option.text.replace("+", " "), option.lines)
            self._option(spaced.decoded(), table)

    def _option(self, option: _Text, table: str | None) -> None:
        key, equals, _ = option.text.partition("=")
        key = key.strip().lower()
        value = option[slice(option.text.find("=") + 1, None)]
        if not equals:
            if _HOLE in option.text:
                why = f"the query options are {_RUN_TIME}"
                self._unchecked(option.line, QUERY, option.shown, _on(table), why)
            return
        if key in _UNREAD_OPTIONS:
            self._unchecked(option.line, QUERY, option.shown, _on(table), _UNREAD_OPTIONS[key])
        elif key not in _OPTION_NAMES:
            if _HOLE in key or value.appended:
                self._tail(option, table)
        elif table is None:
            why = "the table these names belong to is not known"
            self._unchecked(option.line, QUERY, option.shown, None, why)
        elif key == "$filter":
            self._filter(value, table)
        else:
            for item in value.split(","):
                if item.name == "*":
                    continue
                if key == "$expand":
                    self._expand(item, table)
                else:
                    lead = len(item.text) - len(item.text.lstrip())
                    end = _DIRECTION.search(item.text)
                    column = item[slice(lead, end.start() if end else None)]
                    self._column(column, table, "compared" if key == "$orderby" else "query")

    def _expand(self, item: _Text, table: str) -> None:
        """Read one ``$expand`` item: a navigation property, with its nested options."""
        start = item.text.find("(")
        head = item if start < 0 else item[slice(0, start)]
        to = self._walk(NAVIGATION, head, table, self.target.navigation)
        if start >= 0:
            end = item.text.rfind(")")
            for option in item[slice(start + 1, end if end >= 0 else None)].split(";"):
                self._option(option, to)
            if end >= 0 and _HOLE in item.text[end:]:
                self._tail(item, table)

    def _filter(self, value: _Text, table: str) -> None:
        """Read the column names of a ``$filter`` expression.

        A run-time piece is a value after a comparison, inside a value list, or as a later
        argument of a function; anywhere else, the end of a finished value included, it can hold
        a name.
        """
        tokens: list[tuple[str, _Text]] = []
        at = 0
        while at < len(value.text):
            m = _FILTER.match(value.text, at)
            if m is None:
                why = "this check cannot read the filter from here"
                rest = value[slice(at, None)]
                self._unchecked(rest.line, QUERY, rest.shown, _on(table), why)
                break
            if m.lastgroup != "ws":
                tokens.append((str(m.lastgroup), value[slice(at, m.end())]))
            at = m.end()
        variables: dict[str, str | None] = {}
        lists = 0
        for i, (kind, token) in enumerate(tokens):
            before = tokens[i - 1][1].text if i else ""
            after = tokens[i + 1][1].text if i + 1 < len(tokens) else ""
            if token.text == "[" or (token.text == "(" and before == "in"):
                lists += 1
            elif lists and token.text in ("]", ")"):
                lists -= 1
            if before == "=" and i > 1 and tokens[i - 2][1].text == "PropertyName":
                if kind == "str":
                    self._column(token[slice(1, -1)], table, "key")
                else:
                    why = "the query function takes its column from elsewhere"
                    self._unchecked(token.line, COLUMN, token.shown, _on(table), why)
                continue
            if kind != "name" or token.text in _WORDS or lists:
                continue
            run_time = _HOLE in token.text
            if run_time and not token.appended and (before in _COMPARES or before in (",", "=")):
                continue
            if not run_time and (after in ("=", ":") or token.text.startswith("$")):
                continue
            path, _, last = token.text.rpartition("/")
            if after == "(":
                if last in ("any", "all") and path:
                    to = self._path(token[slice(0, len(path))], table, variables)
                    if i + 3 < len(tokens) and tokens[i + 3][1].text == ":":
                        variables[tokens[i + 2][1].text] = to
                elif run_time:
                    self._path(token, table, variables)
                continue
            if token.text.startswith(_NAMESPACE) and not path and not run_time:
                continue
            value_of = tokens[i + 2][1].text if i + 2 < len(tokens) else ""
            compared = after in _COMPARES | {"in"} and value_of != "null"
            self._path(token, table, variables, "compared" if compared else "query")

    def _path(
        self, path: _Text, table: str, variables: dict[str, str | None], use: Use = "query"
    ) -> str | None:
        """Look a filter's column path up, from the lambda variable it starts with, if any."""
        head, slash, _ = path.text.partition("/")
        if head not in variables:
            return self._column(path, table, use)
        start = variables[head]
        if not slash or start is None:
            return start
        return self._column(path[slice(len(head) + 1, None)], start, use)

    def _body(self, node: Node, table: str | None, call: Node) -> None:
        """Read the keys of the record that *call* sends, and those set on it elsewhere."""
        if node.type == "identifier":
            binding = self.scopes.resolve(node)
            why = "it is not declared in this file"
            if binding is not None:
                why = self.scopes.why_not_at(binding, node)
            if binding is None or why is not None:
                self._unchecked(_line(node), COLUMN, raw_text(node), _on(table),
                                f"the record is {_RUN_TIME}: {why}")  # fmt: skip
                return
            if binding in self.records:
                return
            self.records.add(binding)
            outer, keys = self.unsettled, self.deleted
            reads = [r for r in self.scopes.reads.get(binding, []) if r != node]
            deleted = [self._key_text(k) for r in reads if (k := _deleted(r)) is not None]
            self.deleted = frozenset(k.name for k in deleted)
            if any(_HOLE in k.text for k in deleted):
                self.unsettled = "the script deletes keys of this record that it builds at run time"
            self._body(self.scopes.values[binding][0], table, call)
            whole = self.unsettled
            for read in reads:
                late = self.scopes.follows(read, call)
                self.unsettled = "the script sets this after the call" if late else whole
                self._assigned(read, table, call)
            self.unsettled, self.deleted = outer, keys
            self.records.discard(binding)
            return
        if node.type == "array":
            for item in node.named_children:
                self._nested(item, table, call)
            return
        if node.type != "object":
            why = f"the record is {_RUN_TIME}"
            self._unchecked(_line(node), COLUMN, _short(node), _on(table), why)
            return
        for entry in node.named_children:
            if entry.type == "pair":
                key, value = (entry.child_by_field_name(f) for f in ("key", "value"))
                if key is not None:
                    self._member(self._key_text(key), value, table, call)
            elif entry.type == "shorthand_property_identifier":
                self._member(self._key_text(entry), None, table, call)
            elif entry.type == "spread_element":
                self._unchecked(_line(entry), COLUMN, raw_text(entry), _on(table),
                                f"the record is {_RUN_TIME}")  # fmt: skip

    def _assigned(self, read: Node, table: str | None, call: Node) -> None:
        """Read the key of ``<record>.<key> = ...`` or ``<record>["<key>"] = ...``.

        A read that hands the record on, to a call or to another name, can add keys out of sight.
        """
        member = read.parent
        home = member.parent if member is not None else None
        if member is None or home is None:
            return
        if member.type in _MEMBERS and _member_of(member)[0] == read:
            if home.type in _ASSIGNS and home.child_by_field_name("left") == member:
                key = _member_of(member)[1]
                if key is not None:
                    value = home.child_by_field_name("right")
                    self._member(self._key_text(key), value, table, call)
            elif _changed_inside(member):
                why = "the script adds to a record inside this one"
                self._unchecked(_line(read), COLUMN, _short(home), None, why)
        elif member.type == "arguments":
            called = home.child_by_field_name("function") or home.child_by_field_name("constructor")
            to = _short(called) if called is not None else ""
            only_read = to == "Object.assign" and member.named_children[0] != read
            if not only_read and not _KEEPS_RECORD.search(to):
                why = f"the record is passed to `{to}`, which can add names to it"
                self._unchecked(_line(read), COLUMN, raw_text(read), _on(table), why)
        elif _aliased(read, member):
            why = "the record gets a second name, and names can be added through it"
            self._unchecked(_line(read), COLUMN, raw_text(read), _on(table), why)

    def _key_text(self, key: Node) -> _Text:
        if key.type == "computed_property_name" and key.named_child_count == 1:
            key = key.named_children[0]
        if key.type in ("property_identifier", "shorthand_property_identifier"):
            name = raw_text(key)
            return _Text(name, (_line(key),) * len(name))
        return self._text_of(key)

    def _member(self, key: _Text, value: Node | None, table: str | None, call: Node) -> None:
        """Read one key of a record: a column, a nested record or an ``@odata.bind``."""
        outer, keys = self.unsettled, self.deleted
        if key.name in keys:
            self.unsettled = "the script deletes this key"
        self.deleted = frozenset()
        self._entry(key, value, table, call)
        self.unsettled, self.deleted = outer, keys

    def _entry(self, key: _Text, value: Node | None, table: str | None, call: Node) -> None:
        if key.text.endswith(_BIND):
            self._bind(key, value, table)
        elif "@" in key.text or not key.text:
            if _HOLE in key.text.partition("@")[2]:
                self._tail(key, table)
        elif table is None:
            why = "the table this name belongs to is not known"
            self._unchecked(key.line, COLUMN, key.shown, None, why)
        else:
            to = self._column(key, table, "body")
            if to is not None and value is not None:
                self._nested(value, to, call)

    def _nested(self, value: Node, table: str | None, call: Node) -> None:
        """Read a record, or a list of them, that another record holds."""
        if value.type not in _LITERALS and value.type != "comment":
            self._body(value, table, call)

    def _bind(self, key: _Text, value: Node | None, table: str | None) -> None:
        """Look up the navigation property of a bind key and the entity set of its value."""
        name = key[slice(0, len(key.text) - len(_BIND))]
        if table is not None:
            self._name(NAVIGATION, name, _on(table), partial(self.target.navigation, table))
        elif _HOLE in name.text:
            self._unchecked(key.line, NAVIGATION, key.shown, None, f"the name is {_RUN_TIME}")
        else:
            answer = self.target.navigation_anywhere(name.name)
            if answer.state == FOUND:
                why = "a table has this navigation property, but the record's table is not known"
                self._unchecked(key.line, NAVIGATION, name.name, None, why)
            else:
                self._record(NAVIGATION, name, "any table", answer)
        for item in (
            value.named_children if value is not None and value.type == "array" else [value]
        ):
            if item is not None and item.type not in ("null", "undefined", "comment"):
                self._bound_to(item)

    def _bound_to(self, value: Node) -> None:
        """Look up the entity set of the record a bind key points at."""
        text = self._text_of(value)
        if _API.search(text.text):
            return
        start = len(text.text) - len(text.text.lstrip("/ "))
        end = text.text.find("(")
        entity_set = text[slice(start, end if end >= 0 else None)]
        table = self._name(ENTITY_SET, entity_set, _TARGET, self.target.entity_set)
        if table is not None:
            self._key(text, table)

    def _bind_keys(self) -> None:
        """Read the bind keys of the records that no `Xrm.WebApi` call was read from."""
        for node in self.nodes:
            if node.type not in ("string", "template_string") or node.id in self.used:
                continue
            if _BIND not in raw_text(node):
                continue
            key, home = node, node.parent
            while home is not None and home.type in (
                "binary_expression", "parenthesized_expression", "computed_property_name"
            ):  # fmt: skip
                key, home = home, home.parent
            value: Node | None = None
            if home is not None and home.type == "pair":
                value = home.child_by_field_name("value")
            elif home is not None and home.type == "subscript_expression":
                over = home.parent
                if over is not None and over.type == "assignment_expression":
                    value = over.child_by_field_name("right")
            text = self._key_text(key)
            if value is not None and text.text.endswith(_BIND):
                self._bind(text, value, None)
            else:
                why = "this check cannot tell which record this key is set on"
                self._unchecked(_line(node), NAVIGATION, text.shown, None, why)

    def _left_over(self) -> None:
        """List each literal with query options that no URL or call was read from."""
        for node in self.nodes:
            raw = raw_text(node) if node.type in _TEXTS else ""
            if not raw or node.id in self.used:
                continue
            if node.type == "property_identifier" and raw.lower() in _OPTION_NAMES:
                why = "the table these names belong to is not known"
                self._unchecked(_line(node), QUERY, raw, None, why)
            elif _OPTION.search(raw) and not _V2.search(raw):
                text = self._text_of(node)
                why = "the table these names belong to is not known"
                self._unchecked(text.line, QUERY, text.shown, None, why)


def _member_of(node: Node) -> tuple[Node | None, Node | None]:
    """The object and the key of ``a.b`` or ``a["b"]``."""
    key = node.child_by_field_name("property") or node.child_by_field_name("index")
    return node.child_by_field_name("object"), key


def _passed_through(chain: Node) -> str | None:
    """The method that takes the text *chain* on: ``chain.<method>(...)`` or ``[chain].join``."""
    over = chain.parent
    if over is not None and over.type == "array":
        chain, over = over, over.parent
    if over is None or over.type != "member_expression" or _member_of(over)[0] != chain:
        return None
    if over.parent is None or over.parent.type != "call_expression":
        return None
    key = _member_of(over)[1]
    method = raw_text(key) if key is not None else ""
    return method if chain.type != "array" or method == "join" else None


def _whole(node: Node) -> tuple[Node, bool, bool]:
    """The expression that hands the text of *node* on, whether more text follows it there, and
    whether the text is one of two the expression picks from.
    """
    joined = picked = False
    while (over := node.parent) is not None:
        if over.type == "binary_expression":
            operator = over.child_by_field_name("operator")
            sign = raw_text(operator) if operator is not None else ""
            left = over.child_by_field_name("left") == node
            if sign not in ("+", "||", "&&", "??") or (sign == "&&" and left):
                break
            joined |= sign == "+" and left
            picked |= sign != "+"
        elif over.type == "template_substitution":
            joined |= over.next_sibling is not None and over.next_sibling.type != "`"
        elif over.type == "ternary_expression":
            if over.child_by_field_name("condition") == node:
                break
            picked = True
        elif over.type not in ("parenthesized_expression", "template_string", "await_expression"):
            break
        node = over
    if over is not None and over.type == "augmented_assignment_expression":
        joined |= over.child_by_field_name("left") == node
    return node, joined or _passed_through(node) is not None, picked


def _last_name(node: Node) -> str:
    """The name at the end of ``a``, ``a.b``, ``a["b"]`` or an object's key; none for ``a[b]``."""
    if node.type in _MEMBERS:
        key = _member_of(node)[1]
        if key is None or (node.type == "subscript_expression" and key.type != "string"):
            return ""
        node = key
    return raw_text(node).strip("'\"")


def _called(call: Node) -> str:
    """The last name of what *call* calls or constructs."""
    called = call.child_by_field_name("function") or call.child_by_field_name("constructor")
    return _last_name(called) if called is not None else ""


def _function_names(node: Node) -> set[str]:
    """The function *node*'s own name and the name of what holds it."""
    held = _holder(node.parent) if node.parent is not None else None
    return {_last_name(n) for n in (node.child_by_field_name("name"), held) if n is not None}


def _parameters(function: Node) -> list[Node]:
    """What *function* calls each of its arguments."""
    one = function.child_by_field_name("parameter")
    several = function.child_by_field_name("parameters")
    given = [one] if one is not None else several.named_children if several is not None else []
    return [p.child_by_field_name("left") or p for p in given if p.type != "comment"]


def _holder(home: Node) -> Node | None:
    """The variable, property or key that the declaration, assignment or pair *home* sets."""
    return next(filter(None, map(home.child_by_field_name, ("name", "left", "key"))), None)


def _deleted(read: Node) -> Node | None:
    """The key of the record *read* that ``delete <read>.<key>`` takes away, if it is one."""
    member = read.parent
    over = member.parent if member is not None else None
    if member is None or over is None or member.type not in _MEMBERS:
        return None
    if over.type != "unary_expression" or not raw_text(over).startswith("delete"):
        return None
    return _member_of(member)[1]


def _holds(node: Node, inner: Node) -> bool:
    return node.start_byte <= inner.start_byte and inner.end_byte <= node.end_byte


def _changed_inside(member: Node) -> bool:
    """Whether a longer path through *member* is assigned to or pushed to."""
    top = member
    while top.parent is not None and top.parent.type in _MEMBERS and (
        _member_of(top.parent)[0] == top
    ):  # fmt: skip
        top = top.parent
    over = top.parent
    if over is None:
        return False
    if over.type in _ASSIGNS:
        return over.child_by_field_name("left") == top
    return over.type == "call_expression" and _ADDS.search(raw_text(top)) is not None


def _aliased(read: Node, over: Node) -> bool:
    """Whether the record *read* gets another name in the node *over* it."""
    if read.type == "shorthand_property_identifier" or over.type == "array":
        return True
    if over.type == "binary_expression":
        operator = over.child_by_field_name("operator")
        return operator is not None and raw_text(operator) in ("||", "??")
    if over.type == "ternary_expression":
        return over.child_by_field_name("condition") != read
    held = over.child_by_field_name("value") or over.child_by_field_name("right")
    return over.type in ("variable_declarator", "assignment_expression", "pair") and held == read


def _short(node: Node) -> str:
    return " ".join(raw_text(node).split())[:80]


def _on(table: str | None) -> str | None:
    return f"table {table}" if table is not None else None


def web_api_names(root: Node, target_inventory: Path) -> Check:
    """Look every Web API name of the script *root* up in the target inventory."""
    inv = read_inventory(target_inventory)
    target = target_of(inv)
    if target.unnamed:
        why = check_target(target, unnamed_effect="no Web API name can be checked")
        return Check("web_api_names", "not_run", why[:1], 0, ())
    reader = _Reader(root, Names(inv, target))
    reader.read()
    rows = sorted(reader.rows, key=lambda r: (NAME_STATES.index(r.state), r.line, r.name))
    count = Counter(r.state for r in rows)
    reasons = tuple(dict.fromkeys(r.reason for r in rows if r.state == NOT_ANSWERED))
    checked = len(reader.found) + count[UNKNOWN]
    status = "fail" if count[UNKNOWN] else "not_run" if reasons else "pass"
    if not checked and not reasons:
        status = "not_run"
        reasons = ("the script spells out no Web API name this check reads",)
    failures = tuple(
        Failure(r.line, f"{r.kind} {r.name}: {r.reason}") for r in rows if r.state == UNKNOWN
    )
    return Check("web_api_names", status, reasons, checked, tuple(rows), failures)


def error_lines(root: Node) -> list[int]:
    """The line of each syntax error node under *root*."""
    return [_line(n) for n in walk(root) if n.type == "ERROR" or n.is_missing]


def check_edit(script: Path, target_inventory: Path) -> EditReport:
    """Run every check on *script* against *target_inventory*.

    Raises:
        InventoryError: the script does not parse, or the target inventory cannot be read.
        OSError: the script cannot be read.
    """
    if script.suffix.lower() in (".html", ".htm"):
        raise InventoryError(f"{script} is an HTML page: this check reads a JavaScript file")
    root = parse("javascript", normalize_text(script.read_bytes()))
    if error_count(root):
        line = min(error_lines(root))
        raise InventoryError(f"{script} does not parse as JavaScript: line {line}")
    return EditReport(str(script), str(target_inventory), (web_api_names(root, target_inventory),))
