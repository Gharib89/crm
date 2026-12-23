"""Check one edited script against a target migration inventory: read only (ADR 0034).

`check_edit` judges a script that a person or an agent wrote. It writes no code and gives no
score. It reports a list of checks; the one it holds, ``web_api_names``, reads the names the
script spells out in Web API URLs, in their query options, in ``@odata.bind`` keys and in
``Xrm.WebApi`` arguments, and looks each one up in the target (`crm.core.inventory_names`).

A URL is followed through variables with the follow convert uses (`Scopes`, `expand`). What the
script does not spell out is a hole in the text: a hole where a value goes is ignored, and one
where a name goes is listed as ``unchecked``. So is a query option, a bind key or a base address
the reader cannot tie to a table, so a name is never dropped without a row.
"""

from __future__ import annotations

import re
from collections import Counter
from collections.abc import Callable, Iterator
from dataclasses import asdict, dataclass, field
from functools import partial
from pathlib import Path
from typing import TYPE_CHECKING, Any

from crm.core.code_parse import error_count, parse
from crm.core.inventory import InventoryError, normalize_text, read_inventory
from crm.core.inventory_names import FOUND, NOT_ANSWERED, UNKNOWN, Answer, Names
from crm.core.inventory_odata import Scopes, check_target, expand, target_of, url_chains
from crm.core.inventory_transforms import walk

if TYPE_CHECKING:
    from tree_sitter import Node

UNCHECKED = "unchecked"
NAME_STATES = (UNKNOWN, NOT_ANSWERED, UNCHECKED)
"""What a listed name reads; a name the target holds is only counted."""
STATUSES = ("pass", "fail", "not_run")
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

_API = re.compile(r"/api/data/(?:v[\d.\x00]*|\x00)", re.IGNORECASE)
_OPTION = re.compile(r"\$(?:select|filter|expand|orderby)=", re.IGNORECASE)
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
_EXECUTES = frozenset(("execute", "executeMultiple"))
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
    |(?P<value>[0-9a-fA-F]{8}-[0-9a-fA-F-]{27}|-?\d[\w:.\-\x00]*|@\w+)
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
class Check:
    check: str
    status: str
    reasons: tuple[str, ...]
    """Why the check did not run, or could not answer for every name."""
    checked: int
    """How many of the script's names the target gave an answer for."""
    names: tuple[NameRow, ...]


@dataclass(frozen=True)
class EditReport:
    script: str
    target_inventory: str
    checks: tuple[Check, ...]

    @property
    def ok(self) -> bool:
        """No check failed; one that did not run is not a failure of the script."""
        return all(c.status != "fail" for c in self.checks)

    def warnings(self) -> list[str]:
        """The stderr warning for each check that did not run."""
        return [
            f"{c.check} did not run: {'; '.join(c.reasons)}"
            for c in self.checks
            if c.status == "not_run"
        ]

    def error(self) -> str | None:
        """The failure in one line, or None when no check failed."""
        n = sum(r.state == UNKNOWN for c in self.checks for r in c.names)
        return None if self.ok else f"the target inventory lacks {n} name(s) the script uses"

    def to_dict(self) -> dict[str, Any]:
        return {**asdict(self), "note": NOTE}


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


def _raw(node: Node) -> str:
    return (node.text or b"").decode("utf-8", "replace")


def _line(node: Node) -> int:
    return node.start_point[0] + 1


def _escape(text: str) -> str:
    """The character a JavaScript escape sequence stands for."""
    if m := re.fullmatch(r"\\(?:x|u\{?)([0-9a-fA-F]+)\}?", text):
        code = int(m.group(1), 16)
        return chr(code) if code <= 0x10FFFF else " "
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

    def __post_init__(self) -> None:
        self.nodes = walk(self.root)
        self.scopes = Scopes(self.root)

    def read(self) -> None:
        for node in self.nodes:
            if node.type == "call_expression":
                self._call(node)
        self._urls()
        self._bind_keys()
        self._left_over()

    def _unchecked(self, line: int, kind: str, name: str, on: str | None, reason: str) -> None:
        self.rows[NameRow(UNCHECKED, line, kind, name, on, reason)] = None

    def _record(
        self, kind: str, text: _Text, on: str, answer: Answer, name: str | None = None
    ) -> str | None:
        """Count or list *text*'s name by its *answer*; returns the table it leads to."""
        name = name or text.name
        if answer.state == FOUND:
            self.found.add((text.line, kind, name, on))
        else:
            self.rows[NameRow(answer.state, text.line, kind, name, on, answer.reason)] = None
        return answer.table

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
                    add(_escape(_raw(part)), _line(part))
                elif part.type == "template_substitution" and part.named_child_count == 1:
                    inner = self._text_of(part.named_children[0], leaf.via)
                    chars += inner.text
                    lines += inner.lines
                else:
                    add(_raw(part), _line(part))
        return _Text("".join(chars), tuple(lines))

    def _call(self, call: Node) -> None:
        """Read the arguments of an ``Xrm.WebApi`` call."""
        function, given = (call.child_by_field_name(f) for f in ("function", "arguments"))
        if function is None or given is None or function.type != "member_expression":
            return
        receiver, prop = (function.child_by_field_name(f) for f in ("object", "property"))
        method = _raw(prop) if prop is not None else ""
        if receiver is None or (method not in _METHODS and method not in _EXECUTES):
            return
        if receiver.type == "identifier":
            binding = self.scopes.resolve(receiver)
            if binding is not None and self.scopes.why_not_at(binding, receiver) is None:
                receiver = self.scopes.values[binding][0]
        if not _WEBAPI.search(re.sub(r"\s+", "", _raw(receiver))):
            return
        args = [a for a in given.named_children if a.type != "comment"]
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
            self._body(args[record], table)

    def _name(self, kind: str, text: _Text, on: str, look: Callable[[str], Answer]) -> str | None:
        """Look one whole *text* up with *look*, or list it when a piece of it is not known."""
        if _HOLE in text.text:
            self._unchecked(text.line, kind, text.shown, on, f"the name is {_RUN_TIME}")
            return None
        return self._record(kind, text, on, look(text.name)) if text.name else None

    def _urls(self) -> None:
        """Read each Web API URL, from the literal that holds its ``/api/data/`` address."""
        literals = [
            n
            for n in self.nodes
            if n.type in ("string", "template_string")
            and (_API.search(_raw(n)) or "/api/data/" in _raw(n).lower())
        ]
        held = {v.id: b for b, values in self.scopes.values.items() for v in values}
        for chain in url_chains(literals, self.scopes, templates=True):
            text = self._text_of(chain)
            if chain.id in held:
                binding = held[chain.id]
                reads = self.scopes.reads.get(binding, [])
                if reads and all(self.scopes.why_not_at(binding, r) is None for r in reads):
                    continue
            m = _API.search(text.text)
            if m is None:
                continue
            rest = text[slice(m.end(), None)]
            if rest.text.strip("/"):
                self._url(rest)
            else:
                why = "the names added to this address are not in a place this check can follow"
                self._unchecked(text.line, QUERY, text.shown, None, why)

    def _url(self, rest: _Text) -> None:
        """Read the path and the query options after ``/api/data/v<n>``."""
        query = rest.text.find("?")
        path = rest if query < 0 else rest[slice(0, query)]
        options = None if query < 0 else rest[slice(query + 1, None)]
        segments = [s for s in path.decoded().split("/") if s.name]
        if not segments or segments[0].text.startswith("$"):
            return
        table = self._first_segment(segments[0], options)
        for segment in segments[1:]:
            if table is None:
                break
            table = self._segment(segment, table)
        if options is not None:
            self._options(options, table)

    def _first_segment(self, segment: _Text, options: _Text | None) -> str | None:
        """The table an entity set segment names.

        A name with a capital can be a function or an action, which no inventory records, unless
        a record key or a system query option follows it.
        """
        m = _SEGMENT.fullmatch(segment.text)
        name, key = (m.group(1).strip(), m.group(2) or "") if m else (segment.name, "")
        if _HOLE in name:
            self._unchecked(segment.line, ENTITY_SET, segment.shown, _TARGET,
                            f"the name is {_RUN_TIME}")  # fmt: skip
            return None
        answer = self.target.entity_set(name)
        queried = options is not None and "$" in options.text
        operation = key == "()" or (
            name != name.lower() and not _GUID.fullmatch(key) and not (queried and not key)
        )
        if name in _METADATA_SETS:
            why = "the target inventory does not record the names of the metadata tables"
            self._unchecked(segment.line, ENTITY_SET, name, _TARGET, why)
            return None
        if answer.state != FOUND and operation and "case-sensitive" not in answer.reason:
            why = "this can be a function or an action, which the target inventory does not record"
            self._unchecked(segment.line, OPERATION, name, _TARGET, why)
            return None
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
        for m in _KEY_NAME.finditer(unquoted, start):
            self._column(segment[slice(m.start(1), m.end(1))], table, logical=True)

    def _segment(self, segment: _Text, table: str) -> str | None:
        """The table a path segment after the entity set leads to."""
        name = segment.name.split("(")[0]
        if name.startswith("$"):
            return table
        if name.startswith(_NAMESPACE):
            cast_to = name.removeprefix(_NAMESPACE)
            if self.target.table(cast_to).state == FOUND:
                return cast_to
            why = "the target inventory does not record functions and actions"
            self._unchecked(segment.line, OPERATION, name, f"table {table}", why)
            return None
        return self._column(segment[slice(0, segment.text.find(name) + len(name))], table)

    def _column(self, text: _Text, table: str, logical: bool = False) -> str | None:
        """Look a column, or the navigation path to one, up on *table*."""
        at: str | None = table
        for part in text.split("/"):
            if at is None or part.name.startswith("$"):
                break
            where = at
            at = self._name(COLUMN, part, f"table {where}",
                            partial(self.target.column, where, logical=logical))  # fmt: skip
        return at

    def _options(self, options: _Text, table: str | None) -> None:
        """Read the query options of a URL, a ``?...`` argument or a nested ``$expand``."""
        options = options[slice(len(options.text) - len(options.text.lstrip("? ")), None)]
        for option in options.split("&"):
            self._option(option.decoded(), table)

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
        elif key not in ("$select", "$orderby", "$expand", "$filter"):
            return
        elif table is None:
            why = "the table these names belong to is not known"
            self._unchecked(option.line, QUERY, option.shown, None, why)
        elif key == "$filter":
            self._filter(value, table)
        else:
            for item in value.split(","):
                if key == "$expand":
                    self._expand(item, table)
                elif item.name != "*":
                    lead = len(item.text) - len(item.text.lstrip())
                    end = _DIRECTION.search(item.text)
                    column = item[slice(lead, end.start() if end else None)]
                    self._column(column, table)

    def _expand(self, item: _Text, table: str) -> None:
        """Read one ``$expand`` item: a navigation property, with its nested options."""
        start = item.text.find("(")
        head = item if start < 0 else item[slice(0, start)]
        to: str | None = table
        for part in head.split("/"):
            if to is None or part.name.startswith("$"):
                break
            if part.name.startswith(_NAMESPACE):
                to = part.name.removeprefix(_NAMESPACE)
                continue
            where = to
            to = self._name(NAVIGATION, part, f"table {where}",
                            partial(self.target.navigation, where))  # fmt: skip
        if start >= 0:
            for option in item[slice(start + 1, item.text.rfind(")"))].split(";"):
                self._option(option, to)

    def _filter(self, value: _Text, table: str) -> None:
        """Read the column names of a ``$filter`` expression.

        A run-time piece is a value after a comparison, inside a value list, or as a later
        argument of a function; anywhere else it can hold a name.
        """
        tokens: list[tuple[str, _Text]] = []
        at = 0
        while at < len(value.text):
            m = _FILTER.match(value.text, at)
            if m is None:
                why = "this check cannot read the filter from here"
                rest = value[slice(at, None)]
                self._unchecked(rest.line, QUERY, rest.shown, f"table {table}", why)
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
            if kind == "str" and before == "=" and i > 1:
                if tokens[i - 2][1].text == "PropertyName":
                    self._column(token[slice(1, -1)], table, logical=True)
                continue
            if kind != "name" or token.text in _WORDS or lists:
                continue
            if _HOLE in token.text and (before in _COMPARES or before in (",", "=")):
                continue
            if after in ("=", ":") or token.text.startswith("$"):
                continue
            path, _, last = token.text.rpartition("/")
            if after == "(":
                if last in ("any", "all") and path:
                    to = self._path(token[slice(0, len(path))], table, variables)
                    if i + 3 < len(tokens) and tokens[i + 3][1].text == ":":
                        variables[tokens[i + 2][1].text] = to
                elif _HOLE in token.text:
                    self._path(token, table, variables)
                continue
            if not token.text.startswith(_NAMESPACE):
                self._path(token, table, variables)

    def _path(self, path: _Text, table: str, variables: dict[str, str | None]) -> str | None:
        """Look a filter's column path up, from the lambda variable it starts with, if any."""
        head, slash, _ = path.text.partition("/")
        if head not in variables:
            return self._column(path, table)
        start = variables[head]
        if not slash or start is None:
            return start
        return self._column(path[slice(len(head) + 1, None)], start)

    def _body(self, node: Node, table: str | None) -> None:
        """Read the keys of the record a create or an update sends, and those set on it later."""
        if node.type == "identifier":
            binding = self.scopes.resolve(node)
            why = "it is not declared in this file"
            if binding is not None:
                why = self.scopes.why_not_at(binding, node)
            if binding is None or why is not None:
                self._unchecked(_line(node), COLUMN, _raw(node), _on(table),
                                f"the record is {_RUN_TIME}: {why}")  # fmt: skip
                return
            for read in self.scopes.reads.get(binding, []):
                self._assigned(read, table)
            node = self.scopes.values[binding][0]
        if node.type != "object":
            self._unchecked(_line(node), COLUMN, " ".join(_raw(node).split())[:80], _on(table),
                            f"the record is {_RUN_TIME}")  # fmt: skip
            return
        for entry in node.named_children:
            if entry.type == "pair":
                key, value = (entry.child_by_field_name(f) for f in ("key", "value"))
                if key is not None:
                    self._member(self._key_text(key), value, table)
            elif entry.type == "shorthand_property_identifier":
                self._member(self._key_text(entry), None, table)
            elif entry.type == "spread_element":
                self._unchecked(_line(entry), COLUMN, _raw(entry), _on(table),
                                f"the record is {_RUN_TIME}")  # fmt: skip

    def _assigned(self, read: Node, table: str | None) -> None:
        """Read the key of ``<record>.<key> = ...`` or ``<record>["<key>"] = ...``."""
        member = read.parent
        home = member.parent if member is not None else None
        if member is None or home is None or member.child_by_field_name("object") != read:
            return
        if home.type != "assignment_expression" or home.child_by_field_name("left") != member:
            return
        key = member.child_by_field_name("property") or member.child_by_field_name("index")
        if key is not None:
            self._member(self._key_text(key), home.child_by_field_name("right"), table)

    def _key_text(self, key: Node) -> _Text:
        if key.type == "computed_property_name" and key.named_child_count == 1:
            key = key.named_children[0]
        if key.type in ("property_identifier", "shorthand_property_identifier"):
            name = _raw(key)
            return _Text(name, (_line(key),) * len(name))
        return self._text_of(key)

    def _member(self, key: _Text, value: Node | None, table: str | None) -> None:
        """Read one key of a record: a column, a nested record or an ``@odata.bind``."""
        if key.text.endswith(_BIND):
            self._bind(key, value, table)
        elif "@" in key.text or not key.text:
            return
        elif table is None:
            why = "the table this name belongs to is not known"
            self._unchecked(key.line, COLUMN, key.shown, None, why)
        else:
            to = self._column(key, table, logical=True)
            nested = [value] if value is not None and value.type == "object" else []
            if value is not None and value.type == "array":
                nested = [v for v in value.named_children if v.type == "object"]
            for record in nested if to is not None else ():
                self._body(record, to)

    def _bind(self, key: _Text, value: Node | None, table: str | None) -> None:
        """Look up the navigation property of a bind key and the entity set of its value."""
        name = key[slice(0, len(key.text) - len(_BIND))]
        if table is not None:
            self._name(NAVIGATION, name, f"table {table}",
                       partial(self.target.navigation, table))  # fmt: skip
        elif _HOLE in name.text:
            self._unchecked(key.line, NAVIGATION, key.shown, None, f"the name is {_RUN_TIME}")
        else:
            answer = self.target.navigation_anywhere(name.name)
            if answer.state == FOUND:
                why = "a table has this navigation property, but the record's table is not known"
                self._unchecked(key.line, NAVIGATION, name.name, None, why)
            else:
                self._record(NAVIGATION, name, "any table", answer)
        if value is None or value.type in ("null", "undefined"):
            return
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
            if _BIND not in _raw(node):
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
            if node.type not in ("string", "template_string") or node.id in self.used:
                continue
            raw = _raw(node)
            if _OPTION.search(raw) and not _V2.search(raw):
                text = self._text_of(node)
                why = "the table these names belong to is not known"
                self._unchecked(text.line, QUERY, text.shown, None, why)


def _on(table: str | None) -> str | None:
    return f"table {table}" if table is not None else None


def _web_api_names(root: Node, target_inventory: Path) -> Check:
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
    return Check("web_api_names", status, reasons, checked, tuple(rows))


def check_edit(script: Path, target_inventory: Path) -> EditReport:
    """Run every check on *script* against *target_inventory*.

    Raises:
        InventoryError: the script does not parse, or the target inventory cannot be read.
        OSError: the script cannot be read.
    """
    root = parse("javascript", normalize_text(script.read_bytes()))
    if error_count(root):
        line = min(_line(n) for n in walk(root) if n.type == "ERROR" or n.is_missing)
        raise InventoryError(f"{script} does not parse as JavaScript: line {line}")
    return EditReport(str(script), str(target_inventory), (_web_api_names(root, target_inventory),))
