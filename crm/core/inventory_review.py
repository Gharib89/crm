"""What `crm inventory convert` records of a site it left for a person: the manual-review entry.

An entry carries the statement at the site, its **shape** (a hash of that statement's syntax
tokens with names and literals masked, so two sites that differ only in those share one) and,
where it only repeats another entry of its work package, that entry's id. `crm inventory briefs`
groups the entries by these (`inventory_briefs`).
"""

from __future__ import annotations

import hashlib
from collections.abc import Sequence
from dataclasses import dataclass, field
from typing import TYPE_CHECKING, Any, NamedTuple

if TYPE_CHECKING:
    from tree_sitter import Node

Tag = tuple[str, ...]
"""What one entry reports and another may wait on, such as a function that was not rewritten."""


class Links(NamedTuple):
    """What an entry *gives* another to wait on, and what it *waits* on itself."""

    gives: tuple[Tag, ...] = ()
    waits: tuple[Tag, ...] = ()


SNIPPET_MAX = 240
"""The most characters of a manual-review entry's ``snippet``, its closing ``...`` included."""


@dataclass(frozen=True)
class ManualReview:
    """A site a rule matches but the rewrite is not proven for. *line* is None for a whole file.

    The optional fields are written only when known: the *snippet* of the statement at the site,
    the rule's *replacement*, the *return_use* of a call whose result the transform classifies,
    the statement's *shape*, the named *function* the site is in or registers, the *library* web
    resource (lowercase) that function lives in when it is not the entry's own file, and
    *caused_by*, the id of the entry this one only repeats.

    *repeat* tells apart the entries of one component that agree on everything their id reads,
    such as two registrations of one function on one line of XML.

    *gives* and *waits* are not written: they are what `link_causes` finds *caused_by* from.
    """

    file: str
    line: int | None
    rule: str
    reason: str
    snippet: str | None = None
    replacement: str | None = None
    return_use: str | None = None
    shape: str | None = None
    function: str | None = None
    library: str | None = None
    column: int | None = None
    caused_by: str | None = None
    repeat: int = 0
    gives: tuple[Tag, ...] = field(default=(), compare=False)
    waits: tuple[Tag, ...] = field(default=(), compare=False)

    @property
    def id(self) -> str:
        """The same in every work package that holds the component. *file* names the component."""
        parts = (self.file, self.rule, self.line, self.column, self.reason, self.repeat)
        return f"mr-{_hash(repr(parts))}"

    def to_dict(self) -> dict[str, Any]:
        base = {"id": self.id, "file": self.file, "line": self.line, "rule": self.rule}
        optional = {
            "snippet": self.snippet,
            "replacement": self.replacement,
            "return_use": self.return_use,
            "shape": self.shape,
            "function": self.function,
            "library": self.library,
            "caused_by": self.caused_by,
        }
        return {**base, "reason": self.reason, **{k: v for k, v in optional.items() if v}}


def _hash(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8", "surrogatepass")).hexdigest()[:12]


_DECLARATIONS = (
    "lexical_declaration",
    "variable_declaration",
    "function_declaration",
    "generator_function_declaration",
    "class_declaration",
    "method_definition",
)
_FUNCTION_VALUES = ("function_expression", "generator_function", "arrow_function")


def is_statement(node: Node) -> bool:
    """True for a statement, and for a method of an object literal, which no statement but the
    whole literal's holds.
    """
    if node.type == "pair":
        value = node.child_by_field_name("value")
        return value is not None and value.type in _FUNCTION_VALUES
    return node.type.endswith("_statement") or node.type in _DECLARATIONS


def statement_at(root: Node, line: int, column: int | None = None) -> Node | None:
    """The statement holding 1-based *line* at 0-based *column*, or without a column the innermost
    one on the line.
    """
    row = line - 1
    if column is not None:
        node = root.descendant_for_point_range((row, column), (row, column))
        while node is not None and not is_statement(node):
            node = node.parent
        return node
    best: Node | None = None
    stack = [root]
    while stack:
        node = stack.pop()
        if not node.start_point.row <= row <= node.end_point.row:
            continue
        stack.extend(node.children)
        if is_statement(node) and (
            best is None or node.end_byte - node.start_byte <= best.end_byte - best.start_byte
        ):
            best = node
    return best


def snippet(source: bytes, line: int, statement: Node | None) -> str | None:
    """The text of *statement*, or of the *line* where the site has none (XML, page markup),
    trimmed and capped at `SNIPPET_MAX`.
    """
    text = (statement.text or b"") if statement is not None else b""
    if not text.strip():
        lines = source.split(b"\n")
        text = lines[line - 1] if 0 < line <= len(lines) else b""
    out = text.decode("utf-8", "replace").strip()
    if len(out) > SNIPPET_MAX:
        out = out[: SNIPPET_MAX - 3] + "..."
    return out or None


_NAMES = frozenset(
    (
        "identifier",
        "property_identifier",
        "private_property_identifier",
        "shorthand_property_identifier",
        "shorthand_property_identifier_pattern",
        "statement_identifier",
        "undefined",
    )
)
_LITERALS = frozenset(("string", "number", "regex", "true", "false", "null"))


def shape(statement: Node) -> str:
    """The key of *statement*'s syntax tokens, each name and each literal masked.

    Comments and semicolons are left out: neither tells two sites apart.
    """
    tokens: list[str] = []
    stack = [statement]
    while stack:
        node = stack.pop()
        if node.type in _NAMES:
            tokens.append("name")
        elif node.type in _LITERALS:
            tokens.append("literal")
        elif node.type == "template_string":
            tokens.append("literal")
            stack.extend(c for c in reversed(node.children) if c.type == "template_substitution")
        elif node.type in ("comment", "html_comment", ";"):
            continue
        elif node.children:
            stack.extend(reversed(node.children))
        else:
            tokens.append(node.type)
    return f"shape-{_hash(' '.join(tokens))}"


def link_causes(reviews: Sequence[ManualReview]) -> list[str | None]:
    """For each of one work package's *reviews*, the id of the entry it only repeats, or None.

    An entry repeats the first other one that gives a tag it waits on. The id is always that of
    an entry that repeats none itself: a chain is followed to its end, and of entries that wait
    on each other the first stands for all.
    """
    givers: dict[Tag, int] = {}
    for i, review in enumerate(reviews):
        for tag in review.gives:
            givers.setdefault(tag, i)
    cause = [
        next((givers[t] for t in review.waits if givers.get(t, i) != i), None)
        for i, review in enumerate(reviews)
    ]
    out: list[str | None] = []
    for i in range(len(reviews)):
        path, at = [i], cause[i]
        while at is not None and at not in path:
            path.append(at)
            at = cause[at]
        root = path[-1] if at is None else min(path[path.index(at) :])
        out.append(None if root == i else reviews[root].id)
    return out
