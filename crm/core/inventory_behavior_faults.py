"""The faults `crm inventory compare-behavior --plant-faults` plants in an edited script.

`plant` lists small wrong edits as splices of the script's text. The harness applies one at a time
to its own copy in memory and looks whether any function then reads ``different``, so no faulty
script is ever written to a file. What it misses is what an ``equal`` of that script does not
prove.
"""

from __future__ import annotations

import re
from collections.abc import Iterator, Sequence
from typing import TYPE_CHECKING, Any

from crm.core.code_parse import parse

if TYPE_CHECKING:
    from tree_sitter import Node

MAX_FAULTS = 25
"""The most faults planted in one script, spread evenly over the ones it has room for."""
_NAMED = re.compile(rb"\$(?:select|orderby|filter)=(?:\w+\()?(\w+)")
_OPPOSITE = {
    b"===": b"!==",
    b"!==": b"===",
    b"==": b"!=",
    b"!=": b"==",
    b"<": b">=",
    b">=": b"<",
    b">": b"<=",
    b"<=": b">",
}
_FUNCTIONS = ("function_expression", "arrow_function", "function")
_Fault = tuple[int, int, bytes, str]


def _raw(node: Node | None) -> bytes:
    return (node.text or b"") if node is not None else b""


def _call_fault(node: Node) -> Iterator[_Fault]:
    """A call that is a statement of its own, left out; not one that wraps the whole script."""
    call = node.named_children[0] if node.named_children else None
    if call is None or call.type != "call_expression":
        return
    callee = call.child_by_field_name("function")
    while callee is not None and callee.type == "parenthesized_expression":
        callee = callee.named_children[0] if callee.named_children else None
    if callee is None or callee.type in _FUNCTIONS:
        return
    yield call.start_byte, call.end_byte, b"0", "call left out"


def _faults(node: Node) -> Iterator[_Fault]:
    """The faults of *node* itself: its start, its end, the new text and the kind."""
    start, end, raw = node.start_byte, node.end_byte, _raw(node)
    parent = node.parent
    key = (
        parent is not None
        and parent.type in ("pair", "pair_pattern")
        and parent.child_by_field_name("key") == node
    )
    if node.type in ("string", "template_string"):
        if names := list(_NAMED.finditer(raw)):
            for m in names:
                yield start + m.start(1), start + m.end(1), m.group(1) + b"x", "wrong name"
        elif not key and raw not in (b'"use strict"', b"'use strict'"):
            yield start, end, raw[:-1] + b"x" + raw[-1:], "changed text"
    elif node.type == "number" and not key:
        yield start, end, b"(" + raw + b" + 1)", "changed number"
    elif node.type in ("true", "false"):
        yield start, end, b"false" if node.type == "true" else b"true", "changed boolean"
    elif node.type == "if_statement":
        test = node.child_by_field_name("condition")
        inner = test.named_children[0] if test is not None and test.named_children else None
        if test is not None and _raw(_operator(inner)) not in _OPPOSITE:
            yield test.start_byte, test.end_byte, b"(!" + _raw(test) + b")", "opposite condition"
    elif node.type == "binary_expression":
        sign = _operator(node)
        if sign is not None and _raw(sign) in _OPPOSITE:
            yield sign.start_byte, sign.end_byte, _OPPOSITE[_raw(sign)], "opposite comparison"
    elif node.type == "expression_statement":
        yield from _call_fault(node)


def _operator(node: Node | None) -> Node | None:
    return node.child_by_field_name("operator") if node is not None else None


def _logs(node: Node) -> bool:
    """Whether *node* is a call of ``console``, which the run does not record."""
    if node.type != "call_expression":
        return False
    return _raw(node.child_by_field_name("function")).startswith(b"console.")


def plant(text: bytes, width: Sequence[int]) -> list[dict[str, Any]]:
    """The faults to try in the script *text*, in the order of the text.

    *width* maps each byte offset of *text* to the UTF-16 offset a JavaScript string counts in.
    """
    found: list[_Fault] = []
    stack = [parse("javascript", text)]
    while stack:
        node = stack.pop()
        statement = node.type == "expression_statement" and node.named_children
        if _logs(node) or (statement and _logs(node.named_children[0])):
            continue
        found += _faults(node)
        stack += node.children
    found.sort()
    if len(found) > MAX_FAULTS:
        found = [found[i * len(found) // MAX_FAULTS] for i in range(MAX_FAULTS)]
    return [
        {
            "start": width[start],
            "end": width[end],
            "text": new.decode("utf-8"),
            "line": text.count(b"\n", 0, start) + 1,
            "kind": kind,
            "code": _short(text[start:end]),
            "fault": _short(new),
        }
        for start, end, new, kind in found
    ]


def _short(code: bytes) -> str:
    line = " ".join(code.decode("utf-8").split())
    return line if len(line) <= 80 else line[:77] + "..."
