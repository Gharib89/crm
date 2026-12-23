"""The live code of a web resource's text, with everything a browser does not run blanked out.

A `code_only` content rule of `crm inventory assess` searches this text, so a name in a comment
or a string is no match. Blanked characters become spaces and newlines stay, so a match keeps
its line and column.
"""

from __future__ import annotations

import re
from html import unescape

from crm.core.code_parse import error_count, parse

HTML, SCRIPT, XML, XSL = 1, 3, 4, 9
READABLE = (HTML, SCRIPT, XML, XSL)
"""The ``web_resource_type`` values `live_code` reads."""

_INERT = frozenset(
    ("comment", "html_comment", "string", "string_fragment", "escape_sequence", "regex")
)
_TAG = r"(?:=\s*\"[^\"]*(?:\"|\Z)|=\s*'[^']*(?:'|\Z)|[^>])*+(?:>|\Z)"
_HTML = re.compile(
    r"<!--(?:-?>|[\s\S]*?(?:--!?>|\Z))|<(?:style|title)\s*+/>"
    r"|<(?P<text>script|style|title|textarea|xmp|iframe|noscript|noembed|noframes)(?=[\s/>])"
    rf"(?P<attrs>{_TAG})"
    r"(?P<body>[\s\S]*?)(?:(?P<close></(?P=text)(?=[\s/>])[^>]*>)|\Z)"
    rf"|<[a-z](?P<tag>{_TAG})",
    re.IGNORECASE,
)
"""Reads a page as a browser does: a quote counts after ``=`` only, the elements that hold text
hold no tag or comment, and an open tag, string, comment or element runs to the end of the page.
A bare ``<title/>`` or ``<style/>`` is taken as the SVG element, which holds nothing.
"""
_ATTR = re.compile(
    r"(?<![^\s\"'/])(?P<name>[^\s=>\"'/]++)\s*+=\s*+(?P<value>\"[^\"]*\"|'[^']*'|[^\s\"'>][^\s>]*)"
)
_ENTITY = re.compile(r"&#?\w+;")
_ADDRESSES = frozenset(("href", "xlink:href", "src", "action", "formaction"))
_RUNS = re.compile(r"|module|(?:text|application)/(?:x-)?(?:java|ecma|j|live)script[\d.]*")
"""The ``type`` values of a script a browser runs; any other value marks a data block.

Wider than `inventory_html.ScriptTag.javascript`, which names the scripts `convert` may rewrite.
"""
_XML = re.compile(
    r"<!--[\s\S]*?(?:-->|\Z)|<!\[CDATA\[[\s\S]*?(?:\]\]>|\Z)|<\?[\s\S]*?(?:\?>|\Z)"
    r"|<!DOCTYPE(?:\"[^\"]*(?:\"|\Z)|'[^']*(?:'|\Z)|[^\[>\"'])*+"
    r"(?:\[(?:<!--[\s\S]*?(?:-->|\Z)|<\?[\s\S]*?(?:\?>|\Z)"
    r"|\"[^\"]*(?:\"|\Z)|'[^']*(?:'|\Z)|[^\]\"'])*+(?:\]|\Z))?[^>]*+(?:>|\Z)"
    r"|<[^!?/]"
)


def _blank(text: str) -> str:
    return re.sub(r"[^\n]", " ", text)


def _script(text: str) -> tuple[str, bool]:
    data = text.encode("utf-8")
    root = parse("javascript", data)
    inert: list[tuple[int, int]] = []
    stack = [root]
    while stack:
        node = stack.pop()
        if node.type in _INERT:
            inert.append((node.start_byte, node.end_byte))
        else:
            stack.extend(node.children)
    out: list[str] = []
    at = 0
    for start, end in sorted(inert):
        out += (data[at:start].decode("utf-8"), _blank(data[start:end].decode("utf-8")))
        at = end
    out.append(data[at:].decode("utf-8"))
    return "".join(out), error_count(root) == 0


def _attribute(value: str) -> tuple[str, bool]:
    """Read the script in an attribute value with its entities decoded.

    The output is as long as *value*: a decoded character is padded after the parse, so that an
    operator written as two entities stays whole for it, and a decoded newline reads as a space.
    """
    code, whole = _script(_ENTITY.sub(lambda e: unescape(e[0]), value))
    out: list[str] = []
    at = read = 0
    for entity in _ENTITY.finditer(value):
        start = read + entity.start() - at
        end = start + len(unescape(entity[0]))
        out += (code[read:start], code[start:end].replace("\n", " ").ljust(len(entity[0])))
        at, read = entity.end(), end
    out.append(code[read:])
    return "".join(out), whole


def _page(text: str) -> tuple[str, bool]:
    """Keep the inline scripts, the event handler attributes and the ``javascript:`` addresses.

    Of a repeated attribute a browser keeps the first.
    """
    live: list[tuple[int, int, bool]] = []
    for m in _HTML.finditer(text):
        group = "attrs" if m["attrs"] is not None else "tag"
        if m[group] is None:
            continue
        attrs: dict[str, tuple[int, str]] = {}
        for a in _ATTR.finditer(m[group]):
            attrs.setdefault(a["name"].lower(), (m.start(group) + a.start("value"), a["value"]))
        for name, (start, value) in attrs.items():
            quoted = value[0] in "\"'"
            address = unescape(value).strip("\"'").lstrip().lower()
            if name.startswith("on") or (name in _ADDRESSES and address.startswith("javascript:")):
                live.append((start + quoted, start + len(value) - quoted, True))
        kind = attrs.get("type", (0, ""))[1].strip("\"'").strip().lower()
        script = (m["text"] or "").lower() == "script"
        if script and m["close"] is not None and "src" not in attrs and _RUNS.fullmatch(kind):
            live.append((*m.span("body"), False))
    out: list[str] = []
    at, parsed = 0, True
    for start, end, attribute in live:
        code, whole = (_attribute if attribute else _script)(text[start:end])
        out += (_blank(text[at:start]), code)
        at, parsed = end, parsed and whole
    out.append(_blank(text[at:]))
    return "".join(out), parsed


def _markup(text: str) -> str:
    """Blank the comments, CDATA sections, DOCTYPE and every instruction past the root's start tag.

    A browser applies an ``xml-stylesheet`` instruction from the prolog only.
    """
    out: list[str] = []
    at, prolog = 0, True
    for m in _XML.finditer(text):
        instruction = m[0].startswith("<?")
        if not m[0].startswith("<!") and not instruction:
            prolog = False
        elif not (instruction and prolog):
            out += (text[at : m.start()], _blank(m[0]))
            at = m.end()
    out.append(text[at:])
    return "".join(out)


def live_code(web_resource_type: int, text: str) -> tuple[str, bool]:
    """*text* with its inert parts blanked, and whether every script in it parsed cleanly.

    A script that does not parse is still read, but its strings and comments may be misplaced.

    Raises:
        ValueError: *web_resource_type* is not one of `READABLE`.
    """
    if web_resource_type == SCRIPT:
        return _script(text)
    if web_resource_type == HTML:
        return _page(text)
    if web_resource_type in (XML, XSL):
        return _markup(text), True
    raise ValueError(f"web resource type {web_resource_type} holds no readable code")
