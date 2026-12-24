"""Form XML half of the `form-handler-context` transform (ADR 0034).

A form's ``<Handler>`` elements register script functions. This module maps each one to its
bytes in the FormXml text, so a rewritten handler gets ``passExecutionContext="true"`` as a
minimal edit and the rest of the file stays byte for byte as it was.
"""

from __future__ import annotations

import re
from collections.abc import Mapping
from dataclasses import dataclass
from html import unescape
from xml.etree.ElementTree import ParseError

from crm.core.inventory_transforms import Edit, Plan, Unproven
from crm.utils.safe_xml import fromstring

_TAG = re.compile(rb"<Handler\b(?:\"[^\"]*\"|'[^']*'|[^>\"'])*>")
_HIDDEN = re.compile(rb"<!--.*?-->|<!\[CDATA\[.*?\]\]>", re.DOTALL)
_ATTR = re.compile(rb"([\w:.-]+)\s*=\s*(\"[^\"]*\"|'[^']*')")


@dataclass(frozen=True)
class HandlerTag:
    """One ``<Handler>`` of a form: what it registers and where its tag sits in the text."""

    function: str
    library: str
    enabled: bool
    passes: bool
    parameters: str
    line: int
    flag: tuple[int, int] | None
    """Where ``passExecutionContext``'s value (quotes excluded) sits, else None."""
    internal: bool
    """The platform's own registration (``InternalHandlers``): read, never edited."""
    insert: int
    """Where an added attribute goes: before the tag's closing ``>`` or ``/>``."""
    event: str = ""
    """The event's name (``onload``), and the *attribute* it is on for an ``onchange``."""
    attribute: str | None = None


def _attributes(tag: re.Match[bytes]) -> dict[str, str]:
    return {
        a.group(1).decode(): unescape(a.group(2)[1:-1].decode("utf-8", "replace"))
        for a in _ATTR.finditer(tag.group(0))
    }


def _true(value: str | None) -> bool:
    return value is not None and value.strip().lower() == "true"


def form_handler_tags(text: bytes) -> list[HandlerTag] | None:
    """The handlers `map_form_handlers` maps, or None when it refuses the text."""
    mapped = map_form_handlers(text)
    return None if isinstance(mapped, str) else mapped


def map_form_handlers(text: bytes) -> list[HandlerTag] | str:
    """The handlers of a FormXml in document order, or what keeps them from being mapped.

    The text and a real XML parse must agree on how many handlers there are, and each must sit
    in an event's ``Handlers`` or ``InternalHandlers``, so a tag in a comment, a handler
    elsewhere or an unreadable file is refused rather than guessed at.
    """
    try:
        parsed = fromstring(text.decode("utf-8"))
    except (ParseError, ValueError) as exc:
        return f"the XML does not parse: {exc}"
    tags = list(_TAG.finditer(text))

    def at(m: re.Match[bytes]) -> str:
        function = _attributes(m).get("functionName", "")
        return f"the <Handler> of {function!r} at line {text.count(b'\n', 0, m.start()) + 1}"

    hidden = [m.span() for m in _HIDDEN.finditer(text)]
    for m in tags:
        if any(start < m.start() < end for start, end in hidden):
            return f"{at(m)} is in a comment or a CDATA section"
    parents = {child: up for up in parsed.iter() for child in up}
    found = list(parsed.iter("Handler"))
    if len(tags) != len(found):
        return f"the text shows {len(tags)} <Handler> tags and the XML holds {len(found)}"
    internal: list[bool] = []
    events: list[tuple[str, str | None]] = []
    for m, element in zip(tags, found, strict=True):
        block = parents.get(element)
        event = parents.get(block) if block is not None else None
        if (
            block is None
            or event is None
            or event.tag != "event"
            or block.tag not in ("Handlers", "InternalHandlers")
        ):
            where = "/".join(f"<{e.tag}>" for e in (event, block) if e is not None)
            return f"{at(m)} sits in {where}, not in the handler blocks of an <event>"
        internal.append(block.tag == "InternalHandlers")
        events.append((event.get("name") or "", event.get("attribute")))
    out: list[HandlerTag] = []
    for m, platform, (event, attribute) in zip(tags, internal, events, strict=True):
        attrs = _attributes(m)
        flag = None
        for a in _ATTR.finditer(m.group(0)):
            if a.group(1) == b"passExecutionContext":
                if b"\n" in a.group(2) or b"\r" in a.group(2):
                    return f"passExecutionContext of {at(m)} spans lines"
                flag = (m.start() + a.start(2) + 1, m.start() + a.end(2) - 1)
        end = m.end() - (2 if m.group(0).endswith(b"/>") else 1)
        while text[end - 1 : end] in (b" ", b"\t", b"\r", b"\n"):
            end -= 1
        out.append(
            HandlerTag(
                attrs.get("functionName", ""),
                attrs.get("libraryName", ""),
                _true(attrs.get("enabled", "true")),
                _true(attrs.get("passExecutionContext")),
                attrs.get("parameters", ""),
                text.count(b"\n", 0, m.start()) + 1,
                flag,
                platform,
                end,
                event,
                attribute,
            )
        )
    return out


def form_handler_names(text: bytes) -> list[tuple[str, str]]:
    """The ``(lowercase library, function)`` of every ``<Handler>`` the text shows, mapped or not.

    For a form whose handlers cannot be mapped: it still registers these, so a function they
    name must not have its signature changed behind them.
    """
    out: list[tuple[str, str]] = []
    for m in _TAG.finditer(text):
        attrs = _attributes(m)
        out.append((attrs.get("libraryName", "").lower(), attrs.get("functionName", "")))
    return out


def plan_form_handlers(
    tags: list[HandlerTag],
    rewritten: set[tuple[str, str]],
    reasons: Mapping[tuple[str, str], str],
) -> Plan:
    """Set the flag on each enabled handler of a ``(lowercase library, function)`` in *rewritten*.

    A handler in *reasons* is one the library's rewrite did not cover, so it stays and
    becomes an unproven site. The platform's own handlers and any other handler are not this
    transform's concern.
    """
    edits: list[Edit] = []
    unproven: list[Unproven] = []
    for t in tags:
        key = (t.library.lower(), t.function)
        if not t.enabled or t.passes or t.internal:
            continue
        if key in rewritten:
            if t.flag is not None:
                edits.append(Edit(t.flag[0], t.flag[1], b"true"))
            else:
                edits.append(Edit(t.insert, t.insert, b' passExecutionContext="true"'))
        elif key in reasons:
            unproven.append(Unproven(t.line, reasons[key], function=t.function, library=key[0]))
    return Plan(tuple(edits), tuple(unproven))
