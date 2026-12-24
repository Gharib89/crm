"""Judge a finished edit of one script or page against its review briefs: read only (ADR 0034).

`judge_edit` compares the file an edit started from with the edited one and gives one answer from
seven fixed checks: the file parses, the briefs' findings are gone, no compatibility rule finds
more than before, the change stays in the briefs' ranges, no legacy statement was deleted or
commented out, every Web API name exists in the target, and the side-by-side run shows no
difference a brief does not declare. It writes no code and gives no score.

A check that lacks what it needs reads ``not_run`` with the reason, never ``pass``. Findings are
counted with the patterns `crm inventory assess` uses, which also read comments, so legacy code
left in a comment is still a finding.
"""

from __future__ import annotations

import json
import re
import tempfile
from bisect import bisect_left
from collections import Counter
from collections.abc import Callable, Iterator, Sequence
from dataclasses import dataclass
from functools import cached_property
from itertools import pairwise
from pathlib import Path
from typing import TYPE_CHECKING, Any, cast

from crm.core.code_parse import error_count, parse
from crm.core.code_text import HTML, SCRIPT, live_code
from crm.core.inventory import InventoryError, normalize_text, sha256_hex
from crm.core.inventory_assess import ContentPattern, Rule, content_rule, load_rules
from crm.core.inventory_behavior import V2_ENDPOINT, compare_behavior, effect_text, read_file_pair
from crm.core.inventory_briefs import SCHEMA_VERSION
from crm.core.inventory_edit_check import (
    Check,
    EditReport,
    Failure,
    error_lines,
    raw_text,
    web_api_names,
)
from crm.core.inventory_html import inline_code, inline_errors
from crm.core.inventory_odata import ADAPTER_GLOBAL
from crm.core.inventory_review import is_statement
from crm.core.inventory_transforms import definitions, walk

if TYPE_CHECKING:
    from tree_sitter import Node

NOTE = (
    "a pass says that no check found a fault in this edit. It does not cover a check that reads"
    " not_run or a name listed as unchecked, and it is not `complete`: that needs `crm inventory"
    " verify`."
)
_NO_PARSE = "the edited file does not parse"
_CALLS = ("call_expression", "new_expression")
_COMMENTS = ("comment", "html_comment")
_SIDES = ("original", "edited")
_FUNCTIONS = (
    "function_declaration",
    "generator_function_declaration",
    "method_definition",
    "function_expression",
    "generator_function",
    "arrow_function",
)
_READS = ("identifier", "member_expression", "subscript_expression", "template_string")
_PAGE = re.compile(r"(?:\w+\.)*Xrm\.Page")
_PASSES = (
    "variable_declarator",
    "assignment_expression",
    "return_statement",
    "pair",
    "array",
    "arrow_function",
)
"""The nodes that pass on the value they hold."""
_NO_REPLACEMENT = re.compile(r"(?:^|\.)getFormContext$|^(?:window\.)?console\.")
"""The calls that never stand for a removed one: reading the form context, and logging."""


def _squash(text: str) -> str:
    return re.sub(r"\s+", "", text).strip(";")


@dataclass(frozen=True)
class _Target:
    """An entry of a brief that is in the judged file: a site or one it causes."""

    id: str
    kind: str
    name: str
    rule: str
    line: int | None
    snippet: str | None
    statement: str | None
    function: str | None
    range: tuple[int, int, str | None] | None
    """The first and last line an edit may touch, and the text there when the brief holds it."""
    site: bool
    intended: str | None


class _Text:
    """One version of the file, with its code and what each compatibility rule matches."""

    def __init__(self, data: bytes, page: bool) -> None:
        self.data = data
        self.page = page
        self.text = data.decode("utf-8")
        self.root = parse("javascript", inline_code(data) if page else data)
        self.lines = self.text.split("\n")

    @cached_property
    def nodes(self) -> list[Node]:
        return walk(self.root)

    @cached_property
    def statements(self) -> list[Node]:
        """Each statement, in source order with an outer one first."""
        found = [n for n in self.nodes if is_statement(n)]
        return sorted(found, key=lambda n: (n.start_byte, -n.end_byte))

    def errors(self) -> int | None:
        """The syntax error nodes, or None for a page whose script tags cannot be placed."""
        return inline_errors(self.data, "javascript") if self.page else error_count(self.root)

    def broken(self) -> Counter[tuple[str, ...]]:
        """What tells one syntax error from another: its text and the nodes it is in."""
        found: list[tuple[str, ...]] = []
        for node in self.nodes:
            if node.type == "ERROR" or node.is_missing:
                path, up = [raw_text(node), node.type], node.parent
                while up is not None:
                    path.append(up.type)
                    up = up.parent
                found.append(tuple(path))
        return Counter(found)

    def utf16(self, at: int) -> int:
        """Byte offset *at* as the UTF-16 offset the side-by-side run gives its ranges in."""
        if self.text.isascii():
            return at
        return len(self.data[:at].decode("utf-8").encode("utf-16-le")) // 2

    def enclosing(self, node: Node) -> list[str]:
        """The names of the functions *node* is in, as the side-by-side run lists them."""
        return [
            name.decode("utf-8").removeprefix("window.")
            for name, defs in definitions(self.nodes).items()
            if any(d.start_byte <= node.start_byte < d.end_byte for d, _ in defs)
        ]

    def line(self, at: int) -> int:
        return self.data.count(b"\n", 0, at) + 1

    def start(self, line: int) -> int:
        """The byte offset at which 1-based *line* starts, or the end of the text."""
        at = 0
        for _ in range(line - 1):
            at = self.data.find(b"\n", at) + 1
            if not at:
                return len(self.data)
        return at

    def matches(self, rule: Rule) -> list[int]:
        """The byte offset of each match of the content *rule*."""
        d = cast(ContentPattern, rule.detection)
        text = live_code(HTML if self.page else SCRIPT, self.text)[0] if d.code_only else self.text
        plain = self.text.isascii()
        starts = (m.start() for m in d.pattern.finditer(text))
        return [at if plain else len(self.text[:at].encode()) for at in starts]

    def owner(self, at: int) -> Node | None:
        """The innermost statement of the code at byte *at*; None in a comment or in markup."""
        node = self.root.descendant_for_byte_range(at, at)
        while node is not None and not is_statement(node):
            if node.type in _COMMENTS:
                return None
            node = node.parent
        return node

    @cached_property
    def starts(self) -> list[int]:
        return [n.start_byte for n in self.statements]

    def outermost(self, low: int, high: int) -> list[Node]:
        """The statements that start between two offsets, without those inside another."""
        out: list[Node] = []
        for node in self.statements[bisect_left(self.starts, low) :]:
            if node.start_byte >= high:
                break
            if not out or node.start_byte >= out[-1].end_byte:
                out.append(node)
        return out

    def comment(self, at: int) -> bool:
        node = self.root.descendant_for_byte_range(at, at)
        return node is not None and node.type in _COMMENTS

    def statement(self, target: _Target) -> Node | None:
        """The statement of a site: the innermost on its line that reads as the brief shows it."""
        if target.line is None or target.kind != "web_resource":
            return None
        start = (target.snippet or "").removesuffix("...")
        found = [
            n
            for n in self.statements
            if n.start_point.row < target.line <= n.end_point.row + 1
            and (
                raw_text(n) == target.statement
                if target.statement
                else raw_text(n).startswith(start)
            )
        ]
        return min(found, key=lambda n: n.end_byte - n.start_byte, default=None)

    def span(self, given: tuple[int, int, str | None]) -> tuple[int, int]:
        """The bytes of a brief's range: the text it holds, where that is there, else its lines."""
        first, last, text = given
        low, high = self.start(first), self.start(last + 1)
        if text:
            at = self.data.find(text.encode(), low, high)
            if at >= 0:
                return at, at + len(text.encode())
        return low, max(low, high - (self.data[high - 1 : high] == b"\n"))


def _own(statement: Node) -> Iterator[Node]:
    """The nodes of *statement* that no statement inside it holds, comments left out."""
    stack = list(reversed(statement.children))
    while stack:
        node = stack.pop()
        if node.type in _COMMENTS or is_statement(node):
            continue
        yield node
        stack.extend(reversed(node.children))


def _is_leaf(node: Node) -> bool:
    return not node.children and node.type != ";"


def _own_text(statement: Node) -> str:
    return " ".join(raw_text(n) for n in _own(statement) if _is_leaf(n))


def _leaves(node: Node) -> str:
    """The text of *node* as `_own_text` shows it inside its statement."""
    return raw_text(node) if _is_leaf(node) else _own_text(node)


def _calls(statement: Node) -> int:
    """The calls of *statement* that can stand for a removed one."""
    found = [n for n in _own(statement) if n.type in _CALLS]
    names = (
        n.child_by_field_name("function") or n.child_by_field_name("constructor") for n in found
    )
    return sum(not _NO_REPLACEMENT.search(_squash(raw_text(n))) for n in names)


def _is_effect(statement: Node) -> bool:
    """Whether *statement* only calls: its value goes nowhere, so the call is all it does."""
    return statement.type == "expression_statement" and not any(
        n.type in ("assignment_expression", "augmented_assignment_expression")
        for n in statement.named_children
    )


def _has_effect(statement: Node) -> bool:
    """Whether *statement* can stand for a removed call: it calls, or sets a member."""
    return bool(_calls(statement)) or any(
        (left := n.child_by_field_name("left")) is not None and left.type != "identifier"
        for n in _own(statement)
        if n.type == "assignment_expression"
    )


def _sets(statement: Node) -> set[str]:
    """The names and members *statement* itself gives a value."""
    found = (
        n.child_by_field_name("name") or n.child_by_field_name("left")
        for n in _own(statement)
        if n.type in ("variable_declarator", "assignment_expression")
    )
    return {_squash(raw_text(n)) for n in found if n is not None}


def _is_alias(statement: Node) -> bool:
    """Whether *statement* only passes the page object on, which `getFormContext()` replaces."""
    if statement.type == "if_statement" or _calls(statement):
        return False
    for node in _own(statement):
        if node.type != "member_expression" or not _PAGE.fullmatch(_squash(raw_text(node))):
            continue
        up = node.parent
        while up is not None and (
            up.type in ("parenthesized_expression", "ternary_expression")
            or (up.type == "binary_expression" and re.search(r"&&|\|\|", _operator(up)))
        ):
            up = up.parent
        if up is not None and up.type in _PASSES:
            return True
    return False


def _operator(node: Node) -> str:
    sign = node.child_by_field_name("operator")
    return raw_text(sign) if sign is not None else ""


def _acts(statement: Node) -> bool:
    """Whether *statement* does something that can stand for a removed one: a call, or a value
    that is read or set. A function's header, an empty value and a bare name do not.
    """
    if _calls(statement):
        return True
    if statement.type in _FUNCTIONS:
        return False
    if _is_effect(statement):
        return False
    stack = list(statement.children)
    while stack:
        node = stack.pop()
        if node.type in (*_COMMENTS, *_CALLS, *_FUNCTIONS) or is_statement(node):
            continue
        if node.type in _READS or (node.type == "string" and len(raw_text(node)) > 2):
            return True
        fields = ["name", "key", "parameter"]
        if node.type != "binary_expression":
            fields.append("left")
        named = {n.id for n in map(node.child_by_field_name, fields) if n}
        stack.extend(n for n in node.children if n.id not in named)
    return False


def _is_converted(original: object, edited: object) -> bool:
    """Whether two effects are an OData v2 request and the request that took its place."""
    if not isinstance(original, dict) or not isinstance(edited, dict):
        return False
    return (
        V2_ENDPOINT.search(effect_text(cast(object, original)).encode()) is not None
        and cast(dict[str, Any], edited)["kind"] in ("request", "call")
        and re.search(r"/api/data/|\bWebApi\b", effect_text(cast(object, edited))) is not None
    )


def _pick(nodes: Sequence[Node], wanted: Counter[str] | Sequence[Node]) -> list[Node]:
    """The *nodes* whose own text *wanted* holds, each text as often as it is there."""
    left = Counter(wanted if isinstance(wanted, Counter) else map(_own_text, wanted))
    out: list[Node] = []
    for node in nodes:
        text = _own_text(node)
        if left[text]:
            left[text] -= 1
            out.append(node)
    return out


def _optional_text(row: dict[str, Any], field: str) -> str | None:
    value = row.get(field)
    if value is None or isinstance(value, str):
        return value
    raise TypeError(f"{field}: it must be text or null")


def _line_number(row: dict[str, Any], field: str) -> int:
    value = row[field]
    if type(value) is int and value > 0:
        return value
    raise TypeError(f"{field}: it must be a line number")


def _target(row: dict[str, Any], site: bool) -> _Target:
    given, fn = row["range"], row.get("function")
    lines = None
    if given is not None:
        text = _optional_text(row, "statement") if fn is None else _optional_text(fn, "text")
        (text or "").encode("utf-8")
        lines = (_line_number(given, "start_line"), _line_number(given, "end_line"), text)
    line = _line_number(row, "line") if row["line"] is not None else None
    name = _optional_text(row, "function_name") if fn is None else _optional_text(fn, "name")
    intended = (_optional_text(row, "intended_change") or "").strip() if site else ""
    return _Target(
        id=str(row["id"]),
        kind=str(row["kind"]),
        name=str(row["name"]),
        rule=str(row["rule"]),
        line=line,
        snippet=_optional_text(row, "snippet"),
        statement=_optional_text(row, "statement"),
        function=name,
        range=lines,
        site=site,
        intended=intended or None,
    )


def _read_brief(
    path: Path, hashes: Sequence[str], wanted: Sequence[str]
) -> tuple[list[_Target], bool | None, set[str]]:
    """The entries of the brief at *path* that are in the file of *hashes*, whether that file is
    an HTML page (None when the brief does not say) and the ids of the brief's sites. *wanted*
    keeps the sites it names, all of them when empty. *hashes* are the file's, as it stands and
    normalized: convert wrote its patched file normalized, and doing it twice can change it.

    Raises:
        InventoryError: the file is not a review brief this crm reads, or none of its sites, or
            not each wanted one, starts from the original.
    """
    try:
        brief: Any = json.loads(path.read_text(encoding="utf-8-sig"))
    except (OSError, ValueError) as exc:
        raise InventoryError(f"cannot read the review brief {path}: {exc}") from exc
    out: list[_Target] = []
    page: bool | None = None
    ids: set[str] = set()
    elsewhere: list[str] = []
    xml = False
    try:
        if brief["schema_version"] != SCHEMA_VERSION:
            raise InventoryError(
                f"{path}: schema_version {brief['schema_version']!r} is not supported; this crm"
                f" reads {SCHEMA_VERSION}"
            )
        for row in brief["sites"]:
            ids.add(str(row["id"]))
            edit, scope = row["edit_file"], row["range"]
            where = scope if scope is not None else edit
            if where["sha256"] not in hashes or (scope is None and row["kind"] != "web_resource"):
                xml = xml or (edit["sha256"] in hashes and row["kind"] != "web_resource")
                if row["id"] in wanted:
                    elsewhere.append(str(row["id"]))
                continue
            if wanted and row["id"] not in wanted:
                continue
            kind = where.get("web_resource_type")
            page = page if kind is None else kind == HTML
            out.append(_target(row, True))
            for c in row["caused"]:
                at = c["range"]
                same = (c["kind"], c["key"]) == (row["kind"], row["key"])
                if (at is None and same) or (at is not None and at["sha256"] in hashes):
                    out.append(_target(c, False))
    except (KeyError, TypeError, AttributeError, ValueError) as exc:
        raise InventoryError(f"{path} is not a review brief: malformed {exc}") from exc
    if elsewhere or (not out and not (wanted and ids.isdisjoint(wanted))):
        why = (
            "is the XML that registers the function: this check reads the script or page, so"
            " give the file of the function"
            if xml
            else f"is not the file {', '.join(elsewhere) or 'any site'} starts from (its sha256"
            " differs)"
        )
        raise InventoryError(f"{path}: the --original file {why}")
    return out, page, ids


class _Judge:
    def __init__(self, before: _Text, after: _Text, targets: Sequence[_Target]) -> None:
        self.before = before
        self.after = after
        self.targets = targets
        self.rules = {r.id: r for r in load_rules().rules}
        kind = HTML if before.page else SCRIPT
        self.content = {
            r.id: r
            for r in self.rules.values()
            if r.kind == "web_resource"
            and isinstance(r.detection, ContentPattern)
            and kind in r.detection.web_resource_types
        }
        self.old = {i: before.matches(r) for i, r in self.content.items()}
        self.new = {i: after.matches(r) for i, r in self.content.items()}
        self.places = {t.id: before.statement(t) for t in targets}

    def parses(self) -> Check:
        old, new = self.before.errors(), self.after.errors()
        if new is None:
            why = "the page's <script> tags cannot be placed in its text"
            if old is None:
                return Check("parses", "not_run", (f"{why}, nor in the original's",))
            return Check("parses", "fail", failures=(Failure(None, why),))
        if not new:
            return Check("parses", "pass")
        fresh = self.after.broken() - self.before.broken()
        if new <= (old or 0):
            left = f"{new} syntax error node(s) were in the original too"
            if not fresh:
                return Check("parses", "pass", (left,))
            why = "the original has syntax errors too, and the edited file's are not the same ones"
            return Check("parses", "not_run", (why,))
        known = {self.before.lines[n - 1].strip() for n in error_lines(self.before.root)}
        lines = sorted(set(error_lines(self.after.root)))
        found = [n for n in lines if self.after.lines[n - 1].strip() not in known] or lines
        failures = tuple(Failure(n, "syntax error") for n in found)
        return Check("parses", "fail", failures=failures or (Failure(None, "syntax error"),))

    def _at(self, text: _Text, at: int) -> str:
        """What identifies a match besides its place: its statement, comment, tag or else line."""
        node = text.owner(at)
        if node is not None:
            return _own_text(node)
        if text.comment(at):
            return raw_text(text.root.descendant_for_byte_range(at, at))
        low = max(text.data.rfind(b"<", 0, at), text.start(text.line(at))) if text.page else at
        end = text.data.find(b">", at)
        if text.page and end >= 0:
            return text.data[low : end + 1].decode("utf-8", "replace")
        return text.lines[text.line(at) - 1].strip()

    def _fresh(self, rule: str, kept: Sequence[int]) -> list[int]:
        """The matches of *rule* in the edited file that are none of *kept*, matches in the
        original.
        """
        known = Counter(self._at(self.before, at) for at in kept)
        out: list[int] = []
        for at in self.new[rule]:
            text = self._at(self.after, at)
            if known[text]:
                known[text] -= 1
            else:
                out.append(at)
        return out

    def _still(self, rule: str, places: Sequence[int], verb: str) -> list[Failure]:
        """One failure per edited line that holds one of *places*."""
        lines = {self.after.line(at): self.after.comment(at) for at in places}
        return [
            Failure(n, f"{rule} {verb}" + (" (in a comment, which the rule reads too)" * inert))
            for n, inert in sorted(lines.items())
        ]

    def _site_matches(self, t: _Target, rule: str) -> list[int]:
        """The matches of *rule* that the entry *t* is about, in the original."""
        found = self.old[rule]
        if t.kind != "web_resource":
            low, high = self.before.span(t.range) if t.range is not None else (0, 0)
            return [at for at in found if low <= at < high]
        if t.line is None:
            return found
        home = self.places[t.id]
        if home is None:
            return [at for at in found if self.before.line(at) == t.line]
        return [at for at in found if (own := self.before.owner(at)) is not None and own == home]

    def finding_gone(self) -> Check:
        chosen: dict[str, set[int]] = {}
        unseen: list[str] = []
        notes: list[str] = []
        for t in self.targets:
            rule = self.rules.get(t.rule)
            content = content_rule(rule, self.rules) if rule is not None else None
            if content is not None and content.id in self.content:
                found = self._site_matches(t, content.id)
                chosen.setdefault(content.id, set()).update(found)
                if not found and t.kind == "web_resource":
                    unseen.append(
                        f"{t.id}: rule {content.id} matches nothing at this site of the original,"
                        " so no search can show that it is gone"
                    )
            elif t.kind == "web_resource":
                (unseen if t.site else notes).append(
                    f"{t.id}: rule {t.rule} does not search a file's text"
                )
            if t.kind != "web_resource":
                (unseen if t.site else notes).append(
                    f"{t.id}: rule {t.rule} reads the XML of {t.kind} {t.name}, which this check"
                    " does not"
                )
        failures: list[Failure] = []
        for rule, places in chosen.items():
            kept = [at for at in self.old[rule] if at not in places]
            failures += self._still(rule, self._fresh(rule, kept), "still matches")
        if failures:
            return Check("finding_gone", "fail", tuple(unseen + notes), failures=tuple(failures))
        return Check("finding_gone", "not_run" if unseen else "pass", tuple(unseen + notes))

    def no_new_finding(self) -> Check:
        failures: list[Failure] = []
        notes: list[str] = []
        for rule, old in self.old.items():
            found = self._still(rule, self._fresh(rule, old), "matches here now")
            if len(self.new[rule]) > len(old):
                failures += found
            else:
                notes += [
                    f"line {f.line}: {f.reason}, in code the edit changed, but the file has no more"
                    " matches of it than before"
                    for f in found
                ]
        status = "fail" if failures else "pass"
        return Check("no_new_finding", status, tuple(notes), failures=tuple(failures))

    def in_range(self) -> Check:
        """Every byte outside the ranges must still be there, in order, and a function's range must
        not gain a statement beside the function.
        """
        old, new = self.before.data.rstrip(b"\n"), self.after.data.rstrip(b"\n")
        spans: list[tuple[int, int]] = []
        for low, high in sorted(self.before.span(t.range) for t in self.targets if t.range):
            if spans and low <= spans[-1][1]:
                spans[-1] = (spans[-1][0], max(high, spans[-1][1]))
            else:
                spans.append((low, high))
        lines = ", ".join(
            f"{self.before.line(low)} to {self.before.line(max(low, high - 1))}"
            for low, high in spans
        )
        outside = f"the change leaves the brief's range (lines {lines} of the original)"
        failure = self._outside(old, new, spans, outside) if spans else None
        if spans and failure is None or old == new:
            return Check("in_range", "pass")
        unknown = [t.id for t in self.targets if t.site and t.range is None]
        if unknown:
            why = f"the brief gives no range for {', '.join(unknown)}"
            return Check("in_range", "not_run", (why,))
        return Check("in_range", "fail", failures=(failure or Failure(None, outside),))

    def _outside(
        self, old: bytes, new: bytes, spans: Sequence[tuple[int, int]], why: str
    ) -> Failure | None:
        head, tail = old[: spans[0][0]], old[spans[-1][1] :]
        if not new.startswith(head):
            at = next((i for i, (a, b) in enumerate(zip(head, new, strict=False)) if a != b), None)
            return Failure(self.after.line(at if at is not None else len(new)), why)
        if not new.endswith(tail) or len(new) < len(head) + len(tail):
            back = zip(reversed(tail), reversed(new), strict=False)
            same = next((i for i, (a, b) in enumerate(back) if a != b), min(len(tail), len(new)))
            return Failure(self.after.line(max(0, len(new) - same - 1)), why)
        at, end = len(head), len(new) - len(tail)
        held: list[tuple[int, int]] = []
        for (first, low), (high, _) in pairwise(spans):
            found = self._gap(old[low:high], at, end, len(self.before.outermost(first, low)))
            if found < 0:
                return Failure(self.before.line(low), why, "original")
            held.append((at, found))
            at = found + high - low
        functions = [self.before.span(t.range)[0] for t in self.targets if t.range and t.function]
        for (low, high), (start, stop) in zip(spans, (*held, (at, end)), strict=True):
            inside = self.after.outermost(start, stop)
            extra = len(inside) - len(self.before.outermost(low, high))
            if extra > 0 and any(low <= f < high for f in functions):
                inside.sort(key=lambda n: n.end_byte - n.start_byte)
                return Failure(min(n.start_point.row for n in inside[:extra]) + 1, why)
        return None

    def _gap(self, text: bytes, at: int, end: int, count: int) -> int:
        """Where *text*, the unchanged part between two ranges, stands in the edited file: the first
        place after *count* whole statements, since a short text also stands inside a function.
        """
        first = found = self.after.data.find(text, at, end)
        while found >= 0:
            inside = self.after.outermost(at, found)
            if len(inside) >= count and all(n.end_byte <= found for n in inside):
                return found
            found = self.after.data.find(text, found + 1, end)
        return first

    @cached_property
    def changed(self) -> tuple[list[Node], list[Node]]:
        """The statements only the original has, and those only the edited file has."""
        old = Counter(map(_own_text, self.before.statements))
        new = Counter(map(_own_text, self.after.statements))
        return _pick(self.before.statements, old - new), _pick(self.after.statements, new - old)

    def no_dropped_code(self) -> Check:
        """Each legacy statement that is gone needs a new one that acts in its place, or new ones
        with as many calls when they were joined. A guard that calls nothing stands only for a
        guard, and `getFormContext()` for one alias of the page object. A new comment may not hold
        the old code.
        """
        homes = {n.id: n for n in self.places.values() if n is not None}
        for found in self.old.values():
            homes |= {n.id: n for at in found if (n := self.before.owner(at)) is not None}
        gone, added = self.changed
        removed = _pick(sorted(homes.values(), key=lambda n: n.start_byte), gone)
        guards = sum(n.type == "if_statement" for n in removed)
        contexts = sum(".getFormContext()" in _own_text(n).replace(" ", "") for n in added)
        aliases = [n for n in removed if _is_alias(n)][:contexts]
        settled = set[str]().union(*map(_sets, aliases))
        acting: list[Node] = []
        for node in added:
            if not _has_effect(node):
                if not _acts(node) or (_sets(node) & settled):
                    continue
                if node.type == "if_statement":
                    guards -= 1
                    if guards < 0:
                        continue
            acting.append(node)
        failures = self._commented(removed)
        joined = acting and sum(map(_calls, acting)) >= sum(max(1, _calls(n)) for n in removed)
        effects = [n for n in removed if _is_effect(n)]
        short = len(effects) - sum(map(_has_effect, acting))
        gap = len(removed) - len(aliases) - len(acting)
        if (gap > 0 or short > 0) and not joined:
            words = [set(re.findall(r"\w+", _own_text(n))) for n in acting]

            def kept(node: Node) -> float:
                own = set(re.findall(r"\w+", _own_text(node)))
                return max((len(own & w) / len(own) for w in words), default=0.0) if own else 0.0

            lost = sorted(effects, key=kept)[: max(0, short)]
            rest = sorted((n for n in removed if n not in (*lost, *aliases)), key=kept)
            lost += rest[: max(0, gap - len(lost))]
            for node in sorted(lost, key=lambda n: n.start_byte):
                text = " ".join(raw_text(node).split())[:80]
                why = f"the legacy statement is gone and nothing took its place: {text}"
                failures.append(Failure(node.start_point.row + 1, why, "original"))
        if failures:
            return Check("no_dropped_code", "fail", failures=tuple(failures))
        markup = self._markup_gone()
        why = f"legacy code in the page's markup changed (line {', '.join(map(str, markup))} of the"
        why += " original), and this check reads only script"
        return Check("no_dropped_code", "not_run" if markup else "pass", (why,) if markup else ())

    def _markup_gone(self) -> list[int]:
        """The lines of a page's markup that a rule matched and that are not in the edit."""
        return sorted(
            {
                self.before.line(at)
                for found in self.old.values()
                for at in found
                if self.before.page
                and self.before.owner(at) is None
                and not self.before.comment(at)
                and self._at(self.before, at) not in self.after.text
            }
        )

    def _commented(self, removed: Sequence[Node]) -> list[Failure]:
        """Each new comment that holds a removed statement, or a line of one that is code."""
        code = {_squash(raw_text(n)) for n in removed}
        for found in self.old.values():
            for at in found:
                line = _squash(self.before.lines[self.before.line(at) - 1])
                if self.before.owner(at) in removed and re.search(r"[(=]", line):
                    code.add(line)
        old = Counter(raw_text(n) for n in self.before.nodes if n.type in _COMMENTS)
        failures: list[Failure] = []
        for node in self.after.nodes:
            text = raw_text(node)
            if node.type not in _COMMENTS:
                continue
            if old[text]:
                old[text] -= 1
            elif any(c and c in _squash(text) for c in code):
                why = "the legacy code was commented out: delete it"
                failures.append(Failure(node.start_point.row + 1, why))
        return failures

    def same_behavior(self, original: Path, edited: Path) -> Check:
        name = "same_behavior"
        with tempfile.TemporaryDirectory(prefix="crm-check-edit-") as folder:
            try:
                pairs = read_file_pair(original, edited)
                out = Path(folder) / "run"
                (script,) = compare_behavior(pairs, out, ()).scripts
                seen = script["evidence"]
                trace: dict[str, Any] = (
                    json.loads((out / seen["path"]).read_text("utf-8")) if seen else {}
                )
            except (InventoryError, OSError, ValueError) as exc:
                return Check(name, "not_run", (str(exc),))
        if script["status"] != "compared":
            return Check(name, "not_run", (str(script["reason"]),))
        declared = {
            t.function.removeprefix("window."): t.intended
            for t in self.targets
            if t.function and t.intended
        }
        notes = [
            f"{t.id} declares an intended change, but its brief names no function to allow it for"
            for t in self.targets
            if t.intended and not t.function
        ]
        lines = {
            raw.decode("utf-8").removeprefix("window."): defs[-1][0].start_point.row + 1
            for raw, defs in definitions(self.after.nodes).items()
        }
        rows = {str(f["name"]): f for f in script["functions"]}
        failures: list[Failure] = []
        unproven: list[str] = []
        for fn, row in rows.items():
            if row["state"] != "different":
                continue
            diff = row["first_difference"]
            what = "; ".join(f"{side}: {effect_text(diff[side])}" for side in _SIDES)
            if fn in declared:
                notes.append(f"{fn} reads different, as its brief intends ({declared[fn]}): {what}")
            elif _is_converted(diff["original"], diff["edited"]):
                unproven.append(
                    f"{fn} sends an OData v2 request in the original and another one now, which the"
                    f" run cannot judge: {what}"
                )
            else:
                failures.append(Failure(lines.get(fn), f"{fn} reads different: {what}"))
        if failures:
            return Check(name, "fail", tuple(notes), failures=tuple(failures))
        unproven += self._unwatched(rows, trace) + self._unreached(rows, trace)
        named = {(t.function or "").removeprefix("window.") for t in self.targets}
        for fn, row in rows.items():
            if row.get("stopped") and fn in named:
                notes.append(f"{fn} was compared in part: {row['stopped']}")
        if added := script["only_in_edited"]:
            notes.append(f"only the edited file has {', '.join(added)}, so nothing was compared")
        return Check(name, "not_run" if unproven else "pass", tuple(unproven + notes))

    def _unwatched(self, rows: dict[str, dict[str, Any]], trace: dict[str, Any]) -> list[str]:
        """Why the run says nothing about a site's function."""
        out: list[str] = []
        runs = {t["name"]: t["runs"] for t in trace.get("traces", ())}
        named = [t for t in self.targets if t.function]
        for fn, t in {(t.function or "").removeprefix("window."): t for t in named}.items():
            row = rows.get(fn)
            low, high = self.before.span(t.range) if t.range is not None else (0, 0)
            if row is None:
                out.append(f"the run cannot reach {fn}, so its behaviour was not compared")
            elif row["state"] == "not_exercised":
                out.append(f"{fn} was not exercised: {row['reason']}")
            elif ADAPTER_GLOBAL.encode() in self.before.data[low:high]:
                out.append(f"{fn} calls the OData adapter, whose answer the run does not give")
            elif row.get("stopped") and all(
                any(e["kind"] == "throw" for e in r["original"]) for r in runs.get(fn, ())
            ):
                out.append(f"{fn} stopped early for every input: {row['stopped']}")
        return out

    def _unreached(self, rows: dict[str, dict[str, Any]], trace: dict[str, Any]) -> list[str]:
        """Why the run says nothing about code the edit changed: a part of a statement that is new
        and never ran, or a statement that ran in no function with an effect to compare.
        """
        never: dict[str, list[tuple[int, int]] | None] = trace.get("unreached") or {}
        texts = (self.before, self.after)
        out: list[str] = []
        for side, text, nodes, others in zip(
            _SIDES, texts, self.changed, self.changed[::-1], strict=True
        ):
            missed = never.get(side)
            if missed is None:
                if nodes:
                    out.append(f"the run has no record of which code of the {side} file ran")
                continue
            there = "\n".join(f" {_own_text(n)} " for n in others)
            blind: set[int] = set()
            for node in nodes:
                if raw_text(node).strip(";") == "return":
                    continue
                homes = [n for n in text.enclosing(node) if n in rows] or ["(load)"]
                if any(rows[n]["state"] != "not_exercised" for n in homes if n in rows):
                    parts = self._missed(text, node, missed)
                else:
                    own = [node, *_own(node)]
                    inner = [n for n in own if n.type in _CALLS]
                    parts = (
                        [[n] for n in inner]
                        if any(n.type in _FUNCTIONS for n in own)
                        else [own[:1]]
                    )
                for part in parts:
                    code = " ".join(map(_leaves, part))
                    if re.search(r"\w", code) and f" {code} " not in there:
                        blind.add(text.line(part[0].start_byte))
            if blind:
                lines = ", ".join(map(str, sorted(blind)))
                out.append(f"the edit changed code the run did not compare: line {lines} ({side})")
        return out

    def _missed(
        self, text: _Text, node: Node, missed: Sequence[tuple[int, int]]
    ) -> list[list[Node]]:
        """The parts of *node* that never ran, one for each range of the run that meets it."""
        first, last = text.utf16(node.start_byte), text.utf16(node.end_byte)
        near = [(low, high) for low, high in missed if low < last and high > first]
        if not near:
            return []
        leaves = [(text.utf16(n.start_byte), n) for n in _own(node) if _is_leaf(n)]
        parts = ([n for at, n in leaves if low <= at < high] for low, high in near)
        return [part for part in parts if part]


def _names(after: _Text, target_inventory: Path | None) -> Check:
    if target_inventory is None:
        return Check("web_api_names", "not_run", ("no --target-inventory was given",))
    if after.page:
        return Check("web_api_names", "not_run", ("an HTML page, not a script",))
    return web_api_names(after.root, target_inventory)


def judge_edit(
    script: Path,
    original: Path,
    briefs: Sequence[Path],
    *,
    sites: Sequence[str] = (),
    target_inventory: Path | None = None,
    run: bool = True,
) -> EditReport:
    """Run every check on *script*, an edit of *original* that *briefs* asked for.

    *sites* keeps the entries it names, for an edit that settles only those. *run* allows the
    side-by-side run, which runs the code of both files on this machine.

    Raises:
        InventoryError: a brief cannot be read or no site of it starts from *original*, *sites*
            names one no brief has, a file is not UTF-8, or the target inventory cannot be read.
        OSError: *script* or *original* cannot be read.
    """
    data = original.read_bytes()
    old, new = normalize_text(data), normalize_text(script.read_bytes())
    hashes = (sha256_hex(old), sha256_hex(data))
    targets: dict[str, _Target] = {}
    known: set[str] = set()
    page: bool | None = None
    for path in briefs:
        found, kind, ids = _read_brief(path, hashes, sites)
        targets |= {t.id: t for t in found if t.site or t.id not in targets}
        page = kind if kind is not None else page
        known |= ids
    if missing := [s for s in sites if s not in known]:
        raise InventoryError(f"no brief given has the site {', '.join(missing)}")
    if page is None:
        page = original.suffix.lower() in (".html", ".htm")
    try:
        before, after = _Text(old, page), _Text(new, page)
    except UnicodeDecodeError as exc:
        raise InventoryError(f"{original} or {script} is not UTF-8 text") from exc
    judge = _Judge(before, after, list(targets.values()))
    steps: dict[str, Callable[[], Check]] = {
        "finding_gone": judge.finding_gone,
        "no_new_finding": judge.no_new_finding,
        "in_range": judge.in_range,
        "no_dropped_code": judge.no_dropped_code,
        "web_api_names": lambda: _names(after, target_inventory),
        "same_behavior": lambda: (
            judge.same_behavior(original, script)
            if run
            else Check("same_behavior", "not_run", ("--no-run was given",))
        ),
    }
    checks = [judge.parses()]
    unread = checks[0].status == "fail" or after.errors() is None
    for name, step in steps.items():
        stopped = unread and name != "in_range"
        checks.append(
            Check(name, "not_run", checks[0].reasons or (_NO_PARSE,)) if stopped else step()
        )
    target = str(target_inventory) if target_inventory is not None else None
    return EditReport(str(script), target, tuple(checks), NOTE)
