"""The ``odata-v2`` transform of `crm inventory convert`: OData v2 calls to the Web API (ADR 0034).

A synchronous v2 call stays synchronous. The transform rewrites the URL of an
``XMLHttpRequest`` call to ``/XRMServices/2011/OrganizationData.svc`` to the Web API, with
the entity set name and the attribute names taken from a **target inventory** (never
derived by pluralising), and routes the request through one generated adapter module per
work package, ``CrmODataV2.open``. The caller of a GET gets a v2-shaped ``responseText``
(``d.results``, ``{Value}`` for option sets and money, ``/Date()/`` dates). The consumer
code that reads the response is not touched, and the third argument of ``open`` (sync or
async) is kept as written, so control flow never changes.

A write (#1320) is a POST: a create posts to ``<Set>``; an update or a delete names
``<Set>(guid'...')`` and sets one literal ``X-HTTP-Method`` (``MERGE`` or ``DELETE``) on the
request in the same function. The transform rewrites the method to ``PATCH`` or ``DELETE``
and removes the header call; the adapter translates the v2 body to Web API spelling when
the script sends it (``@odata.bind`` lookups, unwrapped ``{Value}``, ISO dates), sends
``If-Match: *`` on a PATCH so an update never creates, and throws before anything is sent
on a body it cannot translate.

Where a call is not provably the same on the Web API, it stays as written and becomes a
manual-review entry: a URL shape or query option this module does not translate, a header
shape it cannot prove, a name the target inventory does not resolve, a write against a
target inventory extracted before the write metadata existed, and a GET with no
``$select`` (the v2 spelling of the response's attribute names is known only from the
``$select`` list). This module touches no org.
"""

from __future__ import annotations

import json
import re
from collections.abc import Iterable, Mapping
from dataclasses import dataclass, field, replace
from pathlib import Path
from typing import TYPE_CHECKING

from crm.core.inventory import Inventory, read_inventory
from crm.core.inventory_html import HTML_PAGE
from crm.core.inventory_transforms import (
    ODATA_TRANSFORM,
    Edit,
    Plan,
    Transform,
    Unproven,
    Used,
    register,
    variable_tag,
)

if TYPE_CHECKING:
    from tree_sitter import Node

ADAPTER_NAME = "crm-odata-v2-adapter.js"
"""The adapter's file name in each work package folder."""
ADAPTER_GLOBAL = "CrmODataV2"
"""The global the adapter defines."""
API_VERSION = "v9.0"
"""The Web API version the rewritten URLs name: every v9 target serves it."""
_HOLE = "\x00"
"""Stands in for a non-literal piece of a URL while its literal pieces are translated."""

_V2 = re.compile(rb"(?i)/XRMServices/2011/OrganizationData\.svc")
_PATH = re.compile(
    r"(?i)/XRMServices/2011/OrganizationData\.svc/(\w+)"
    r"(\(guid'(?:[0-9a-f-]{36}|\x00)'\))?(?:\?(.*))?",
    re.S,
)
_NAMED = re.compile(r"(?i:/XRMServices/2011/OrganizationData\.svc)/(\w+)Set\b")
_GUID_OPEN = len("(guid'")
"""Length of the ``(guid'`` that opens a by-key segment."""
LOOKUPS = frozenset(("lookup", "customer", "owner"))
"""The attribute types whose value is a reference to a record."""
_VALUES = frozenset(("picklist", "state", "status", "money"))
"""Attribute types a v2 filter reads through ``/Value``."""
_KEYWORDS = frozenset(
    ("and", "or", "not", "eq", "ne", "gt", "ge", "lt", "le", "true", "false", "null")
)
_FUNCTIONS = frozenset(("startswith", "endswith"))
_NAME = re.compile(r"\w+")
_TOKEN = re.compile(
    r"""(?P<ws>\s+)
    |guid'(?P<guid>[0-9a-fA-F-]{36}|\x00)'
    |datetime'(?P<date>\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d)'
    |(?P<str>'(?:[^']|'')*')
    |(?P<hole>\x00)
    |(?P<num>-?\d+(?:\.\d+)?)(?![\w.])
    |(?P<name>[A-Za-z_]\w*(?:/[A-Za-z_]\w*)*)
    |(?P<punct>[(),])""",
    re.X,
)


class _No(Exception):
    """The reason a call is not rewritten."""


class _Cut(_No):
    """A followed variable's literal cuts the URL inside a name or a query option."""

    def __init__(self, read: Node) -> None:
        super().__init__(
            "a followed variable cuts the URL inside a name or a query option, where its pieces"
            " cannot be translated apart"
        )
        self.read = read
        """The read that followed the variable: left unfollowed, its value stays as written."""


@dataclass(frozen=True)
class TargetEntity:
    logical: str
    set_name: str | None
    attributes: Mapping[str, str]
    """Each attribute's logical name and lower-cased type."""
    schema_names: Mapping[str, str] = field(default_factory=dict[str, str])
    """Each attribute's schema name (the v2 spelling of a write body), where recorded."""
    date_only: frozenset[str] = frozenset()
    """The DateOnly date attributes."""
    navigation: Mapping[str, Mapping[str, str]] = field(
        default_factory=dict[str, Mapping[str, str]]
    )
    """Each lookup's navigation property by the entity it points at."""
    unwritable: str | None = None
    """Why a write to the entity cannot be translated, or None."""
    partial: bool = False
    """Whether the extract left out stock components, so stock attributes can be missing."""


@dataclass(frozen=True)
class Target:
    """The names of a target migration inventory, by entity logical name."""

    entities: Mapping[str, TargetEntity]
    clears_lookups: bool = False
    """Whether a write body's ``<nav>@odata.bind: null`` clears a lookup: Dataverse online only.

    On-premises v9.1 rejects it and ignores ``<nav>: null`` (#1320 live probe), so a converted
    write to an on-premises target throws on a null lookup.
    """
    stock_left_out: bool = False
    """Whether the extract's scope left out the stock components."""

    @property
    def unnamed(self) -> bool:
        """Whether the inventory holds entities and records an entity set name for none."""
        return bool(self.entities) and all(e.set_name is None for e in self.entities.values())


_REEXTRACT = (
    "the target inventory was extracted before writes were translated: {what}; re-extract it"
    " with `crm inventory extract`"
)
_SEE = "; see `target_warnings` in the ledger"
"""Added to a refusal that a `check_target` warning can explain."""
OWNERS = ("systemuser", "team")
"""The entities an owner lookup points at, all through its one relationship to ``owner``."""


def read_target(folder: Path) -> Target:
    """Read the entity set names, attribute types and write metadata of the target inventory."""
    return target_of(read_inventory(folder))


def target_of(inv: Inventory) -> Target:
    """The names of the read inventory *inv*."""
    attributes: dict[str, dict[str, str]] = {}
    schema: dict[str, dict[str, str]] = {}
    dates: dict[str, set[str]] = {}
    navs: dict[str, dict[str, dict[str, str]]] = {}
    missing: dict[str, set[str]] = {}
    for r in inv.records:
        f = r.fields
        if r.kind == "attribute":
            entity, name = str(f["entity"]), str(f["logical_name"])
            kind = str(f.get("type") or "").lower()
            attributes.setdefault(entity, {})[name] = kind
            if isinstance(f.get("schema_name"), str):
                schema.setdefault(entity, {})[name] = str(f["schema_name"])
            else:
                missing.setdefault(entity, set()).add("attribute schema names")
            if kind == "datetime" and "date_behavior" not in f:
                missing.setdefault(entity, set()).add("date behaviours")
            if f.get("date_behavior") == "DateOnly":
                dates.setdefault(entity, set()).add(name)
        elif r.kind == "relationship" and f.get("type") == "one_to_many":
            entity = str(f.get("referencing_entity") or "")
            if "navigation_property" not in f:
                missing.setdefault(entity, set()).add("relationship navigation properties")
            elif f["navigation_property"]:
                to = str(f.get("referenced_entity") or "")
                lookup = navs.setdefault(entity, {}).setdefault(
                    str(f.get("referencing_attribute") or ""), {}
                )
                for each in OWNERS if to == "owner" else (to,):
                    lookup[each] = str(f["navigation_property"])
    entities: dict[str, TargetEntity] = {}
    stock_left_out = inv.scope.system == "excluded"
    for r in inv.records:
        if r.kind == "entity":
            name = str(r.fields["logical_name"])
            set_name = r.fields.get("entity_set_name")
            gaps = missing.get(name)
            stale = f"its records of {name} lack {', '.join(sorted(gaps))}" if gaps else None
            entities[name] = TargetEntity(
                logical=name,
                set_name=set_name if isinstance(set_name, str) and set_name else None,
                attributes=attributes.get(name, {}),
                schema_names=schema.get(name, {}),
                date_only=frozenset(dates.get(name, ())),
                navigation=navs.get(name, {}),
                unwritable=_REEXTRACT.format(what=stale) if stale else None,
                partial=stock_left_out,
            )
    return Target(
        entities,
        clears_lookups=inv.source.platform == "cloud",
        stock_left_out=stock_left_out,
    )


def check_target(
    target: Target,
    tables: Iterable[str] = (),
    unnamed_effect: str = "no OData v2 call can be rewritten",
) -> tuple[str, ...]:
    """Why *target* cannot support work with Web API names, one warning per cause.

    *tables* are the logical names the source code uses. The ones the target lacks are listed
    only when nothing else is wrong: a target with no set names or no stock components has to be
    extracted again first, which changes what it lacks.
    """
    out: list[str] = []
    if target.unnamed:
        out.append(
            f"the target inventory records no entity set names, so {unnamed_effect}:"
            " extract it again from the v9 or Dataverse target org with a current crm"
            " (`crm inventory extract`)"
        )
    if target.stock_left_out:
        out.append(
            "the target inventory was extracted without the stock components, so stock tables,"
            " columns and relationships can be missing from it: extract it again with"
            " `crm inventory extract --include-system`"
        )
    missing = sorted(set(tables) - target.entities.keys())
    if missing and not out:
        out.append(
            "the target inventory lacks tables that the source's OData v2 calls name:"
            f" {', '.join(missing)}. Check that it was extracted from the right org, without"
            " `--solution`, after the solutions that hold these tables were imported"
        )
    return tuple(out)


@dataclass(frozen=True)
class _Url:
    text: str
    entity: TargetEntity
    selected: tuple[Used, ...]
    cuts: Mapping[int, int]
    """Each structural boundary of the template mapped to the same boundary in *text*.

    The boundaries sit after the endpoint, after the entity set and key, and around each query
    option: the places a URL built from several variables may be cut, each piece still
    translating on its own.
    """


def _field(entity: TargetEntity, name: str) -> tuple[str, str]:
    """The logical name and type of the v2 attribute *name* in *entity*, else `_No`."""
    logical = name.lower()
    kind = entity.attributes.get(logical)
    if kind is None:
        raise _No(
            f"{name} is not an attribute of {entity.logical} in the target inventory"
            + (_SEE if entity.partial else "")
        )
    return logical, kind


def _v4(logical: str, kind: str) -> str:
    return f"_{logical}_value" if kind in LOOKUPS else logical


def _select(value: str, entity: TargetEntity, set_name: str) -> tuple[str, tuple[Used, ...]]:
    out: list[str] = []
    used: list[Used] = []
    for part in value.split(","):
        name = part.strip()
        if not _NAME.fullmatch(name):
            raise _No(f"$select item {part!r} is not a plain attribute name")
        logical, kind = _field(entity, name)
        out.append(_v4(logical, kind))
        used.append(Used(set_name, entity.logical, logical, name, kind))
    return ",".join(out), tuple(used)


def _orderby(value: str, entity: TargetEntity) -> str:
    out: list[str] = []
    for part in value.split(","):
        m = re.fullmatch(r"\s*(\w+)(\s+(?:asc|desc))?\s*", part)
        if m is None:
            raise _No(f"$orderby item {part!r} is not an attribute with an optional direction")
        logical, kind = _field(entity, m.group(1))
        out.append(_v4(logical, kind) + (m.group(2) or ""))
    return ",".join(out)


def _attribute(path: str, entity: TargetEntity) -> str:
    """The v4 spelling of a v2 filter operand ``Name``, ``Lookup/Id`` or ``OptionSet/Value``."""
    head, _, tail = path.partition("/")
    logical, kind = _field(entity, head)
    if not tail:
        if kind in LOOKUPS:
            raise _No(f"{head} is a lookup: a v2 filter compares {head}/Id")
        return logical
    if tail == "Id" and kind in LOOKUPS:
        return _v4(logical, kind)
    if tail == "Value" and kind in _VALUES:
        return logical
    raise _No(f"{path} is not translated for a {kind} attribute")


def _filter(value: str, entity: TargetEntity) -> str:
    tokens: list[tuple[str, str, str, str]] = []
    pos, lead = 0, ""
    while pos < len(value):
        m = _TOKEN.match(value, pos)
        if m is None:
            raise _No(
                f"$filter has syntax this rewrite does not cover near {value[pos : pos + 20]!r}"
            )
        pos = m.end()
        kind = m.lastgroup or ""
        if kind == "ws":
            lead = m.group()
        else:
            group = m.group(kind) if kind in ("guid", "date") else ""
            tokens.append((kind, m.group(), group, lead))
            lead = ""
    out: list[str] = []
    i = 0
    while i < len(tokens):
        kind, text, group, lead = tokens[i]
        nxt = tokens[i + 1][1] if i + 1 < len(tokens) else ""
        if kind == "name" and text == "substringof":
            w = tokens[i + 1 : i + 6]
            if (
                len(w) == 5
                and [t[1] for t in (w[0], w[2], w[4])] == ["(", ",", ")"]
                and w[1][0] == "str"
                and w[3][0] == "name"
            ):
                out.append(f"{lead}contains({_attribute(w[3][1], entity)},{w[1][1]})")
                i += 6
                continue
            raise _No("substringof is translated only as substringof(<string>, <attribute>)")
        if kind == "name" and nxt == "(" and text not in _KEYWORDS:
            if text not in _FUNCTIONS:
                raise _No(f"the $filter function {text} is not translated")
            out.append(lead + text)
        elif kind == "name":
            out.append(lead + (text if text in _KEYWORDS else _attribute(text, entity)))
        elif kind == "hole":
            raise _No(
                "a non-literal piece of $filter outside a string or guid literal may be v2 syntax"
            )
        elif kind == "guid":
            out.append(lead + (group if group != _HOLE else _HOLE))
        elif kind == "date":
            out.append(f"{lead}{group}Z")
        else:
            out.append(lead + text)
        i += 1
    return "".join(out)


def _written(entity: TargetEntity, target: Target) -> tuple[Used, ...]:
    """Every attribute of the written *entity*, for the adapter's body translation."""
    out: list[Used] = []
    for logical, kind in sorted(entity.attributes.items()):
        navs = tuple(
            (to, nav, other.set_name)
            for to, nav in sorted(entity.navigation.get(logical, {}).items())
            if (other := target.entities.get(to)) is not None and other.set_name
        )
        out.append(
            Used(
                set_name=entity.set_name or "",
                entity=entity.logical,
                attribute=logical,
                v2_name=entity.schema_names[logical],
                kind=kind,
                write=True,
                date_only=logical in entity.date_only,
                navs=navs,
            )
        )
    return tuple(out)


def translate(template: str, target: Target, method: str = "GET") -> _Url:
    """Translate the v2 URL *template* (from the endpoint path on, a `_HOLE` for each non-literal
    piece) to its Web API form for the request *method* (``GET`` or a Web API write), else raise
    `_No` with why not.

    A write URL needs no hole check: it has no query (refused first), so every hole sits in the
    key. Each query option's leading ``?`` or ``&`` and its first character are cuts.
    """
    m = _PATH.fullmatch(template)
    if m is None:
        raise _No("the URL shape is not covered: only <Set> and <Set>(guid'...') with a query")
    v2_set = m.group(1)
    if not v2_set.endswith("Set"):
        raise _No(f"{v2_set} is not a v2 entity set name (<SchemaName>Set)")
    entity = target.entities.get(v2_set[:-3].lower())
    if entity is None:
        explained = target.stock_left_out or not target.unnamed
        raise _No(
            f"entity {v2_set[:-3]} is not in the target inventory" + (_SEE if explained else "")
        )
    if entity.set_name is None:
        raise _No(
            f"the target inventory records no entity set name for {entity.logical}"
            + (_SEE if target.unnamed else "")
        )
    key = f"({m.group(2)[_GUID_OPEN:-2]})" if m.group(2) else ""
    api = f"/api/data/{API_VERSION}"
    path = f"{api}/{entity.set_name}{key}"
    cuts = {0: 0, m.start(1) - 1: len(api), m.start(1): len(api) + 1}
    cuts[m.end(2) if m.group(2) else m.end(1)] = len(path)
    if method != "GET":
        if m.group(3) is not None:
            raise _No("a v2 write URL with a query option is not translated")
        if (method == "POST") == bool(m.group(2)):
            raise _No("a create posts to <Set>; an update or a delete names <Set>(guid'...')")
        if entity.unwritable:
            raise _No(entity.unwritable)
        return _Url(path, entity, _written(entity, target), cuts)
    params: list[str] = []
    used: tuple[Used, ...] = ()
    start, at = m.start(3), len(path) + 1
    for part in (m.group(3) or "").split("&"):
        here, start = start, start + len(part) + 1
        if not part:
            continue
        cuts[here - 1], cuts[here] = at - 1, at
        name, _, value = part.partition("=")
        if name == "$select":
            text, used = _select(value, entity, entity.set_name)
            params.append(f"$select={text}")
        elif name == "$filter":
            params.append(f"$filter={_filter(value, entity)}")
        elif name == "$orderby":
            params.append(f"$orderby={_orderby(value, entity)}")
        elif name == "$top" and re.fullmatch(r"\d+|\x00", value):
            params.append(part)
        elif name == "$inlinecount" and value == "allpages":
            params.append("$count=true")
        else:
            raise _No(f"the query option {name} is not translated")
        at += len(params[-1]) + 1
    if not used:
        raise _No("there is no $select: the v2 spelling of the response's attributes is unknown")
    text = path + ("?" + "&".join(params) if params else "")
    if text.count(_HOLE) != template.count(_HOLE):
        raise _No("a non-literal piece of the URL sits where the rewrite cannot keep it")
    cuts[len(template)] = len(text)
    return _Url(text, entity, used, cuts)


def _is_plus(node: Node | None) -> bool:
    """Whether *node* is one ``<a> + <b>``."""
    if node is None or node.type != "binary_expression":
        return False
    return any(c.type == "+" for c in node.children)


def _flatten(node: Node) -> list[Node]:
    """The operands of a ``+`` chain, left to right; any other node is one operand.

    A loop, not recursion: a script can join more pieces than Python's stack is deep.
    """
    out: list[Node] = []
    stack = [node]
    while stack:
        n = stack.pop()
        left, right = n.child_by_field_name("left"), n.child_by_field_name("right")
        if _is_plus(n) and left is not None and right is not None:
            stack += [right, left]
        elif n.type == "parenthesized_expression" and n.named_child_count == 1:
            stack.append(n.named_children[0])
        else:
            out.append(n)
    return out


def _literal(node: Node) -> str | None:
    """The text of a plain string literal that holds no escape or line break, else None."""
    text = (node.text or b"").decode("utf-8", "replace")
    if node.type != "string" or "\\" in text or "\n" in text:
        return None
    return text[1:-1]


_PARAM_PARENTS = frozenset(
    ("formal_parameters", "assignment_pattern", "rest_pattern", "catch_clause")
)
_SCOPES = frozenset(
    (
        "program",
        "function_declaration",
        "function_expression",
        "function",
        "generator_function",
        "generator_function_declaration",
        "arrow_function",
        "method_definition",
    )
)


def _scope(node: Node) -> int:
    """The id of the function or program *node* sits in: its binding scope, as `var` hoists."""
    cur = node.parent
    while cur is not None and cur.type not in _SCOPES:
        cur = cur.parent
    return cur.id if cur is not None else -1


def _encloses(scope: int, node: Node) -> bool:
    """True when the function or program *scope* (an id) holds *node*."""
    cur = node.parent
    while cur is not None and cur.id != scope:
        cur = cur.parent
    return cur is not None


def _xhr_names(root: Node) -> frozenset[tuple[int, str]]:
    """The (scope, name) pairs every binding of which is `new XMLHttpRequest()` in that scope.

    The adapter assumes the native request object, so a name also bound to anything else in the
    scope (a parameter, another value, a reassignment) is not proven one, and a call in another
    function than the declaration is not tied to it.
    """
    xhr: set[tuple[int, str]] = set()
    other: set[tuple[int, str]] = set()
    stack = [root]
    while stack:
        node = stack.pop()
        stack.extend(node.children)
        name: Node | None = None
        value: Node | None = None
        if node.type == "variable_declarator":
            name, value = node.child_by_field_name("name"), node.child_by_field_name("value")
        elif node.type == "assignment_expression":
            name, value = node.child_by_field_name("left"), node.child_by_field_name("right")
        elif node.type == "identifier" and node.parent is not None:
            parent = node.parent
            if parent.type in _PARAM_PARENTS or (
                parent.type == "arrow_function" and parent.child_by_field_name("parameter") == node
            ):
                other.add((_scope(node), (node.text or b"").decode()))
        if name is None or name.type != "identifier":
            continue
        key = (_scope(name), (name.text or b"").decode())
        ctor = value.child_by_field_name("constructor") if value is not None else None
        is_xhr = value is not None and value.type == "new_expression" and ctor is not None
        (xhr if is_xhr and ctor and ctor.text == b"XMLHttpRequest" else other).add(key)
    return frozenset(xhr - other)


_Binding = tuple[int, str]
"""A name's binding: the id of the function or program that declares it, and the name."""
_DECLARATIONS = frozenset(
    (
        "function_declaration",
        "generator_function_declaration",
        "class_declaration",
        "function_expression",
        "function",
        "generator_function",
    )
)
_HOISTED = frozenset(
    ("function_declaration", "generator_function_declaration", "class_declaration")
)
_PATTERNS = frozenset(("object_pattern", "array_pattern", "rest_pattern"))
_OUTSIDE = (
    "an OData v2 URL outside a <request>.open(<method>, <url>) call is a shape this rewrite"
    " does not cover"
)


def _text(node: Node) -> str:
    return (node.text or b"").decode("utf-8", "replace")


def _field_is(parent: Node, field: str, node: Node) -> bool:
    return parent.child_by_field_name(field) == node


_PATTERN_PARTS = frozenset(
    (*_PATTERNS, "pair_pattern", "assignment_pattern", "object_assignment_pattern")
)


def _pattern_home(node: Node) -> tuple[Node, Node | None]:
    """The outermost destructuring pattern holding *node* (or *node* itself), and its parent."""
    top = node
    while top.parent is not None and top.parent.type in _PATTERN_PARTS:
        top = top.parent
    return top, top.parent


def _declares(node: Node) -> str | None:
    """How the identifier *node* declares its name (``var``, ``param``, ``other``), or None.

    A name in a destructuring assignment (``[a] = x``) declares nothing: it is a write. A
    ``let`` or ``const`` counts as the function's own only at the top of the program or of a
    function body; one in a nested block or a ``for`` head (the program's included) binds only
    there, which the scope walk (one scope per function) cannot place.
    """
    p = node.parent
    if p is None:
        return None
    if p.type in _DECLARATIONS:
        return "other" if _field_is(p, "name", node) else None
    if p.type in ("assignment_pattern", "object_assignment_pattern") and not _field_is(
        p, "left", node
    ):
        return None
    if p.type == "pair_pattern" and not _field_is(p, "value", node):
        return None
    top, home = _pattern_home(node)
    if home is None:
        return None
    if home.type == "variable_declarator":
        if not _field_is(home, "name", top):
            return None
        if top is not node:
            return "other"
        decl = home.parent
        body = decl.parent if decl is not None else None
        if (
            decl is not None
            and decl.type == "lexical_declaration"
            and not (
                body is not None
                and (
                    body.type == "program"
                    or (
                        body.type == "statement_block"
                        and body.parent is not None
                        and body.parent.type in _SCOPES - {"program"}
                    )
                )
            )
        ):
            return "other"
        return "var"
    if home.type in ("formal_parameters", "catch_clause") or (
        home.type == "arrow_function" and _field_is(home, "parameter", top)
    ):
        return "param"
    if home.type == "for_in_statement" and _field_is(home, "left", top):
        return "other" if any(c.type in ("var", "let", "const") for c in home.children) else None
    return None


class Scopes:
    """Where each name of one file is declared, how often it is written, and each read of it.

    Every `var`, `let` and `const` binds in its function (block scopes are not told apart, so
    two blocks declaring one name count as two writes). The follow takes a name only where this
    proves one binding with one write; anything it cannot read counts against following.

    A declaration's name binds outside it; a function expression's binds inside. Each name a
    destructuring write reaches gets a write no follow can read, names in a default value or a
    computed key included: that refuses more, never less. A compound write (``+=``, ``++``, a
    for-in) counts double, since it is never the one write a follow needs.
    """

    def __init__(self, root: Node) -> None:
        self.kinds: dict[_Binding, set[str]] = {}
        self.values: dict[_Binding, list[Node]] = {}
        self.writes: dict[_Binding, int] = {}
        self.reads: dict[_Binding, list[Node]] = {}
        nodes: list[Node] = []
        stack = [root]
        while stack:
            node = stack.pop()
            nodes.append(node)
            stack.extend(node.children)
        for node in nodes:
            if node.type in ("identifier", "shorthand_property_identifier_pattern"):
                kind = _declares(node)
                if kind is not None:
                    p = node.parent
                    if p is not None and p.type in _HOISTED:
                        where = _scope(p)
                    elif p is not None and p.type in _DECLARATIONS:
                        where = p.id
                    else:
                        where = _scope(node)
                    self.kinds.setdefault((where, _text(node)), set()).add(kind)
        for node in nodes:
            target: Node | None = None
            value: Node | None = None
            if node.type == "variable_declarator":
                target, value = node.child_by_field_name("name"), node.child_by_field_name("value")
                if value is None:
                    continue
            elif node.type == "assignment_expression":
                target, value = node.child_by_field_name("left"), node.child_by_field_name("right")
            elif node.type in ("augmented_assignment_expression", "for_in_statement"):
                target = node.child_by_field_name("left")
            elif node.type == "update_expression":
                target = node.child_by_field_name("argument")
            elif node.type in ("identifier", "shorthand_property_identifier"):
                b = self.resolve(node)
                if b is not None and not self._binds(node):
                    self.reads.setdefault(b, []).append(node)
                continue
            if target is not None and target.type in _PATTERN_PARTS:
                stack2 = [target]
                while stack2:
                    part = stack2.pop()
                    stack2.extend(part.children)
                    if part.type in ("identifier", "shorthand_property_identifier_pattern"):
                        hit = self.resolve(part)
                        if hit is not None:
                            self.writes[hit] = self.writes.get(hit, 0) + 2
                continue
            if target is None or target.type != "identifier":
                continue
            b = self.resolve(target)
            if b is None:
                continue
            self.writes[b] = self.writes.get(b, 0) + (1 if value is not None else 2)
            if value is not None:
                self.values.setdefault(b, []).append(value)

    @staticmethod
    def _binds(node: Node) -> bool:
        p = node.parent
        if p is None:
            return False
        if p.type in ("assignment_expression", "augmented_assignment_expression"):
            return _field_is(p, "left", node)
        return p.type == "update_expression" or _declares(node) is not None

    def resolve(self, node: Node) -> _Binding | None:
        """The binding the name *node* refers to, or None for a name this file never declares."""
        name = _text(node)
        cur = node.parent
        while cur is not None:
            if cur.type in _SCOPES and (cur.id, name) in self.kinds:
                return (cur.id, name)
            cur = cur.parent
        return None

    def why_not(self, b: _Binding) -> str | None:
        """Why the follow cannot take *b* to its value, or None when it can."""
        name = b[1]
        kinds = self.kinds[b]
        if "param" in kinds:
            return f"`{name}` is a function parameter"
        if kinds != {"var"}:
            return f"`{name}` is not a plain variable"
        if self.writes.get(b, 0) > 1:
            return f"`{name}` is assigned more than once"
        if not self.values.get(b):
            return f"`{name}` is never assigned"
        return None

    def held(self) -> dict[int, _Binding]:
        """The variable each assigned value is held in, by the id of the value's node."""
        return {v.id: b for b, values in self.values.items() for v in values}

    @staticmethod
    def follows(node: Node, call: Node) -> bool:
        """Whether *node* runs after *call*: below it, in its function or a callback there."""
        return node.start_byte >= call.end_byte and _encloses(_scope(call), node)

    def why_not_at(self, b: _Binding, read: Node) -> str | None:
        """Why the follow cannot take *b* to its value at *read*, or None when it can."""
        why = self.why_not(b)
        if why is None and not _encloses(_scope(self.values[b][0]), read):
            why = _not_enclosing(b)
        return why


@dataclass(frozen=True)
class _Leaf:
    """One operand of a URL once its variables are followed: a string literal, or a hole."""

    node: Node
    chain: Node
    """The ``+`` chain the leaf is an operand of.

    Literals next to each other in one chain are one edit, as an inline URL's are.
    """
    literal: bool
    via: tuple[tuple[_Binding, Node], ...]
    """Each variable followed to reach the leaf, with the read that followed it."""
    stop: str | None = None
    """For a hole, where and why the follow stopped, if it was a follow stop."""


def expand(
    node: Node,
    scopes: Scopes,
    keep: frozenset[int] = frozenset(),
    via: tuple[tuple[_Binding, Node], ...] = (),
) -> list[_Leaf]:
    """The leaves of the URL expression *node*, a variable assigned once replaced by its value,
    except at the reads whose ids are in *keep*.
    """
    out: list[_Leaf] = []
    for p in _flatten(node):
        stop: str | None = None
        if p.type == "string":
            out.append(_Leaf(p, node, True, via))
            continue
        if p.type == "identifier":
            b = scopes.resolve(p)
            if p.id in keep:
                pass
            elif b is None:
                stop = f"`{_text(p)}` is not declared in this file"
            elif any(b == seen for seen, _ in via):
                stop = f"`{_text(p)}` refers to itself"
            else:
                stop = scopes.why_not_at(b, p)
                if stop is None:
                    out.extend(expand(scopes.values[b][0], scopes, keep, (*via, (b, p))))
                    continue
        elif p.type == "call_expression":
            stop = (
                f"`{via[-1][0][1]}` holds" if via else "it is"
            ) + " a value returned from a function"
        out.append(_Leaf(p, node, False, via, stop))
    return out


@dataclass
class _Site:
    call: Node
    leaves: list[_Leaf]
    hits: list[Node]
    """The v2 endpoint literals the URL reaches."""
    via: dict[_Binding, set[int]]
    """Each variable whose literals the rewrite edits, with the ids of the reads that reach it."""
    edits: list[Edit] = field(default_factory=list[Edit])
    selected: tuple[Used, ...] = ()
    reason: str | None = None
    own: bool = True
    """The reason is the site's own, not a refusal shared through a variable."""
    shared: _Binding | None = None
    """The variable a refusal that is not the site's own came through."""
    keep: frozenset[int] = frozenset()
    """The reads left unfollowed."""
    cut: int | None = None
    """The read a `_Cut` asks to leave unfollowed next."""


def _attempt(
    call: Node,
    url: Node,
    scopes: Scopes,
    keep: frozenset[int],
    target: Target | None,
    xhr: frozenset[tuple[int, str]],
) -> _Site | None:
    """The ``open`` *call* planned with its *url* followed (except at *keep*), or None when the URL
    reaches no v2 literal.
    """
    leaves = expand(url, scopes, keep)
    hits = [x for x in leaves if x.literal and _V2.search(x.node.text or b"")]
    if not hits:
        return None
    via: dict[_Binding, set[int]] = {}
    for leaf in leaves[leaves.index(hits[0]) :]:
        if leaf.literal:
            for b, read in leaf.via:
                via.setdefault(b, set()).add(read.id)
    site = _Site(call, leaves, [x.node for x in hits], via, keep=keep)
    try:
        if target is None:
            raise _No("no --target-inventory: the Web API names cannot be resolved")
        site.edits, site.selected = _site(call, leaves, target, xhr, scopes)
    except _Cut as why:
        site.reason = str(why)
        site.cut = why.read.id if why.read.id not in keep else None
    except _No as why:
        site.reason = str(why)
    return site


def _site(
    call: Node,
    leaves: list[_Leaf],
    target: Target,
    xhr: frozenset[tuple[int, str]],
    scopes: Scopes,
) -> tuple[list[Edit], tuple[Used, ...]]:
    """Plan the edits that rewrite one ``open`` *call*, else raise `_No` with why not.

    The URL's places are runs of literals next to each other in one ``+`` chain, each one edit,
    with holes between. A place the translation cannot cut at raises `_Cut` at the innermost
    variable, so an outer one that also holds v2 literals stays followed (a ``url`` built from a
    filter value ``name`` keeps ``name`` as written). The adapter reads the method as written,
    so a write's new method and a lowercase literal are both emitted upper-case.
    """
    fn = call.child_by_field_name("function")
    args = call.child_by_field_name("arguments")
    recv = fn.child_by_field_name("object") if fn is not None else None
    if fn is None or args is None or recv is None or len(args.named_children) < 2:
        raise _No("the call is not <request>.open(<method>, <url>, ...)")
    if recv.type != "identifier":
        raise _No("the receiver of open is not a plain variable")
    if any(c.type == "optional_chain" for c in (*fn.children, *call.children)):
        raise _No("an optional chain: the rewrite would drop its short-circuit")
    method_node = args.named_children[0]
    method = _literal(method_node)
    if method is None or method.upper() not in ("GET", "POST"):
        raise _No("the method is not the literal GET or POST")
    method = method.upper()
    header: Node | None = None
    if method == "POST":
        method, header = _write_method(call, recv, scopes)
    if b"\n" in (call.text or b"")[: args.start_byte + 1 - call.start_byte]:
        raise _No("the call head spans lines")

    hits = [i for i, x in enumerate(leaves) if x.literal and _V2.search(x.node.text or b"")]
    if len(hits) != 1 or sum(len(_V2.findall(x.node.text or b"")) for x in leaves) != 1:
        raise _No("the URL names the v2 endpoint other than once in a literal")
    tail = leaves[hits[0] :]
    first = _literal(tail[0].node)
    if first is None:
        raise _No("the URL literal holds an escape or a line break")
    at = _V2.search((tail[0].node.text or b"")[1:-1])
    prefix = first[: at.start()] if at is not None else ""
    places: list[list[_Leaf]] = []
    holes: list[_Leaf] = []
    template = ""
    spans: list[tuple[int, int]] = []
    last: _Leaf | None = None
    for leaf in tail:
        if not leaf.literal:
            holes.append(leaf)
            template += _HOLE
        else:
            piece = _literal(leaf.node)
            if piece is None:
                raise _No("a URL literal holds an escape or a line break")
            if (
                last is not None
                and last.literal
                and (last.chain, last.via) == (leaf.chain, leaf.via)
            ):
                places[-1].append(leaf)
                spans[-1] = (spans[-1][0], len(template) + len(piece))
            else:
                places.append([leaf])
                spans.append((len(template), len(template) + len(piece)))
            template += piece
        last = leaf
    template = template[len(prefix) :]
    spans = [(max(s - len(prefix), 0), e - len(prefix)) for s, e in spans]
    named = re.match(r"(?i)/XRMServices/2011/OrganizationData\.svc/([^(?]*)", template)
    if named is not None and _HOLE in named.group(1):
        stop = holes[template[: named.start(1) + named.group(1).index(_HOLE)].count(_HOLE)].stop
        raise _No("the entity set name is not a literal" + (f": {stop}" if stop else ""))
    result = translate(template, target, method)
    if (_scope(call), (recv.text or b"").decode()) not in xhr:
        raise _No(
            "the receiver of open is not a variable bound only to new XMLHttpRequest() in its own"
            " function: the adapter needs the native request object"
        )
    cuts = dict(result.cuts)
    new_holes = [i for i, c in enumerate(result.text) if c == _HOLE]
    old_holes = [i for i, c in enumerate(template) if c == _HOLE]
    for h, g in zip(old_holes, new_holes, strict=True):
        for a, b in ((h, g), (h + 1, g + 1)):
            if cuts.setdefault(a, b) != b:
                raise _No("a non-literal piece of the URL sits where the rewrite cannot keep it")
    uncut = [p for p, (s, e) in zip(places, spans, strict=True) if s not in cuts or e not in cuts]
    if uncut:
        followed = max(uncut, key=lambda p: len(p[0].via))
        if followed[0].via:
            raise _Cut(followed[0].via[-1][1])
        raise _No("a non-literal piece of the URL sits where the rewrite cannot keep it")
    covered = set(new_holes)
    edits: list[Edit] = []
    for n, (place, (s, e)) in enumerate(zip(places, spans, strict=True)):
        segment = result.text[cuts[s] : cuts[e]]
        covered.update(range(cuts[s], cuts[e]))
        quote = (place[0].node.text or b"")[:1]
        text = (prefix if n == 0 else "") + segment
        if quote.decode() in text:
            raise _No("the translated URL contains the string's own quote")
        chain = place[0].chain
        span = (chain.text or b"")[
            place[0].node.start_byte - chain.start_byte : place[-1].node.end_byte - chain.start_byte
        ]
        edits.append(
            Edit(
                place[0].node.start_byte,
                place[-1].node.end_byte,
                quote + text.encode() + quote + b"\n" * span.count(b"\n"),
            )
        )
    if len(covered) != len(result.text):
        raise _No("a translated segment has no literal to hold it")
    edits.append(
        Edit(
            fn.start_byte,
            args.start_byte + 1,
            f"{ADAPTER_GLOBAL}.open({(recv.text or b'').decode()}, ".encode(),
        )
    )
    written = method_node.text or b'""'
    quote = written[:1]
    if written[1:-1] != method.encode():
        edits.append(
            Edit(method_node.start_byte, method_node.end_byte, quote + method.encode() + quote)
        )
    if header is not None:
        edits.append(Edit(header.start_byte, header.end_byte, b""))
    return edits, result.selected


def _write_method(call: Node, recv: Node, scopes: Scopes) -> tuple[str, Node | None]:
    """The Web API method of the v2 ``POST`` *call* and the ``X-HTTP-Method`` statement to
    remove: ``POST`` and None for a create, else ``PATCH`` (``MERGE``) or ``DELETE``.

    Only one ``<recv>.setRequestHeader("X-HTTP-Method", <MERGE or DELETE>)`` statement in the
    call's own function is read, in the block that holds the ``open`` statement and after
    it, with only literal ``setRequestHeader`` calls or ``on<event>`` handler assignments on
    the same request in between, and the ``open`` call a statement of its own; any other
    shape of that header raises `_No`. A header on a name bound elsewhere (another
    function's own ``req``) is another request's.

    The header must run whenever ``open`` does, hence the same block and not a branch or a
    loop: otherwise the rewrite changes the path that skips it. Only a header set after
    ``open`` and before ``send`` overrode the request that went out, and a send has many
    spellings (an alias, ``req["send"]``, a helper, an argument), so every statement between
    them must surely send nothing (`_sends_nothing`).
    """
    binding = scopes.resolve(recv)
    scope = _scope(call)
    found: list[Node] = []
    root = call
    while root.parent is not None:
        root = root.parent
    stack = [root]
    while stack:
        node = stack.pop()
        stack.extend(node.children)
        fn = node.child_by_field_name("function") if node.type == "call_expression" else None
        obj, prop = _member(fn)
        args = node.child_by_field_name("arguments")
        if obj is None or prop is None or args is None or prop.text != b"setRequestHeader":
            continue
        first = _literal(args.named_children[0]) if args.named_children else None
        if (
            obj.type == "identifier"
            and scopes.resolve(obj) == binding
            and first is not None
            and first.lower() == "x-http-method"
        ):
            found.append(node)
    if not found:
        return "POST", None
    if any(_scope(n) != scope for n in found):
        raise _No("X-HTTP-Method is set on the request in another function")
    if len(found) > 1:
        raise _No("X-HTTP-Method is set on the request more than once")
    (node,) = found
    args = node.child_by_field_name("arguments")
    value = _literal(args.named_children[1]) if args and len(args.named_children) == 2 else None
    if value is None:
        raise _No("the X-HTTP-Method value is not a literal")
    method = {"MERGE": "PATCH", "DELETE": "DELETE"}.get(value.upper())
    if method is None:
        raise _No(f"the X-HTTP-Method {value} is not MERGE or DELETE")
    statement = node.parent
    if statement is None or statement.type != "expression_statement":
        raise _No("the X-HTTP-Method call is not a statement of its own")
    opened = call
    while opened.parent is not None and opened.parent.type not in ("statement_block", "program"):
        opened = opened.parent
    if opened.type != "expression_statement" or opened.named_children[0] != call:
        raise _No("the open call is not a statement of its own")
    if statement.parent != opened.parent:
        raise _No("the X-HTTP-Method call does not always run with the open call")
    between: list[Node] = []
    sibling = opened.next_named_sibling
    while sibling is not None and sibling != statement:
        if sibling.type != "comment":
            between.append(sibling)
        sibling = sibling.next_named_sibling
    if sibling is None or not all(_sends_nothing(n, binding, scopes) for n in between):
        raise _No("the X-HTTP-Method call does not sit between the open and the send")
    return method, statement


def _member(node: Node | None) -> tuple[Node | None, Node | None]:
    """The object and property of a member expression ``<object>.<property>``, else Nones."""
    if node is None or node.type != "member_expression":
        return None, None
    return node.child_by_field_name("object"), node.child_by_field_name("property")


def _sends_nothing(statement: Node, binding: _Binding | None, scopes: Scopes) -> bool:
    """Whether *statement* surely sends nothing now: ``<req>.setRequestHeader(<literal>,
    <literal>)``, or ``<req>.on<event> = function ...`` (a handler runs later), on *binding*.
    Only an ``on`` handler: assigning ``setRequestHeader`` or ``send`` replaces a method that
    a later call runs at once.
    """
    expr = statement.named_children[0] if statement.type == "expression_statement" else None
    if expr is None:
        return False
    if expr.type == "call_expression":
        obj, prop = _member(expr.child_by_field_name("function"))
        args = expr.child_by_field_name("arguments")
        ok = (
            prop is not None
            and prop.text == b"setRequestHeader"
            and args is not None
            and all(_literal(a) is not None for a in args.named_children)
        )
    elif expr.type == "assignment_expression":
        obj, prop = _member(expr.child_by_field_name("left"))
        right = expr.child_by_field_name("right")
        ok = (
            prop is not None
            and (prop.text or b"").startswith(b"on")
            and right is not None
            and right.type in ("function_expression", "arrow_function")
        )
    else:
        return False
    return ok and obj is not None and obj.type == "identifier" and scopes.resolve(obj) == binding


def _tag(b: _Binding, scopes: Scopes) -> str:
    """The tag of a followed variable, which is assigned once."""
    return variable_tag(b[1], scopes.values[b][0].start_byte)


def _not_enclosing(b: _Binding) -> str:
    """The stop for a variable written in a function the reading call is not inside."""
    return f"`{b[1]}` is assigned in a function that does not enclose the call"


def _opens(node: Node) -> bool:
    """Whether *node* is a call to a member named ``open``: ``<x>.open(...)``."""
    fn = node.child_by_field_name("function") if node.type == "call_expression" else None
    name = _member(fn)[1]
    return name is not None and name.text == b"open"


def _shared(
    via: Mapping[_Binding, set[int]], scopes: Scopes, reached: Mapping[_Binding, set[int]]
) -> _Binding | None:
    """The first followed variable in *via* with a read outside *reached*, if any."""
    return next((b for b in via if {r.id for r in scopes.reads.get(b, [])} - reached[b]), None)


def url_chains(strings: list[Node], scopes: Scopes, templates: bool = False) -> list[Node]:
    """The ``+`` chains the literals *strings* are part of, directly or through a variable.

    With *templates*, a chain inside a template literal's ``${}`` goes on as that literal.
    """
    held = scopes.held()
    out: dict[int, Node] = {}
    todo = list(strings)
    while todo:
        top = todo.pop()
        while top.parent is not None and (
            _is_plus(top.parent)
            or top.parent.type == "parenthesized_expression"
            or (templates and top.parent.type in ("template_substitution", "template_string"))
        ):
            top = top.parent
        if top.id not in out:
            out[top.id] = top
            if top.id in held:
                todo.extend(scopes.reads.get(held[top.id], ()))
    return list(out.values())


def _tables(leaves: list[_Leaf]) -> set[str]:
    """The logical name of each table the v2 URL made of *leaves* names in its literals."""
    text = "".join(
        _text(x.node)[1:-1] if x.node.type in ("string", "template_string") else _HOLE
        for x in leaves
    )
    return {m.group(1).lower() for m in _NAMED.finditer(text)}


def _unreached(s: Node, scopes: Scopes) -> str:
    """Why the v2 literal *s*, which no ``open`` call's URL reaches, is not rewritten."""
    top = s
    while top.parent is not None and top.parent.type in (
        "binary_expression",
        "parenthesized_expression",
    ):
        top = top.parent
    p = top.parent
    if p is None:
        return _OUTSIDE
    if p.type == "return_statement":
        return "an OData v2 URL returned from a function: the follow stops at a return value"
    if p.type == "arguments" and p.parent is not None and not _opens(p.parent):
        return (
            "an OData v2 URL passed to a function other than <request>.open: the follow"
            " stops at a function parameter"
        )
    held: Node | None = None
    if p.type == "variable_declarator" and _field_is(p, "value", top):
        held = p.child_by_field_name("name")
    elif p.type in ("assignment_expression", "augmented_assignment_expression") and _field_is(
        p, "right", top
    ):
        held = p.child_by_field_name("left")
    if held is not None and held.type == "identifier":
        b = scopes.resolve(held)
        why = scopes.why_not(b) if b is not None else None
        if (
            b is not None
            and why is None
            and not all(_encloses(_scope(top), r) for r in scopes.reads.get(b, []))
        ):
            why = _not_enclosing(b)
        if why:
            return f"an OData v2 URL held in a variable the follow cannot take: {why}"
    return _OUTSIDE


def _plan_odata(root: Node, target: Target | None) -> Plan:
    """Plan the rewrite of every OData v2 ``open`` call in one file.

    A variable whose literal sits inside a query option (a filter value, say) is kept as
    written, a non-literal piece, as it would be had the follow not taken it. Rewrites are all
    or nothing per variable: a followed variable is rewritten only when every read of it sits
    in a call that converts, and every such call wants the same text from it.

    The plan's tables come from every ``+`` chain an endpoint literal is part of, directly or
    through a variable, so a URL that no ``open`` call takes (``$.ajax``) names its table too.
    """
    stack = [root]
    strings: list[Node] = []
    calls: list[tuple[Node, Node]] = []
    while stack:
        node = stack.pop()
        stack.extend(node.children)
        if node.type in ("string", "template_string") and _V2.search(node.text or b""):
            strings.append(node)
        args = node.child_by_field_name("arguments")
        if _opens(node) and args and len(args.named_children) >= 2:
            calls.append((node, args.named_children[1]))
    scopes = Scopes(root)
    xhr = _xhr_names(root)
    sites: list[_Site] = []
    for call, url in calls:
        site = _attempt(call, url, scopes, frozenset(), target, xhr)
        while site is not None and isinstance(site.cut, int):
            retry = _attempt(call, url, scopes, site.keep | {site.cut}, target, xhr)
            if retry is None:
                break
            site = retry
        if site is not None:
            sites.append(site)
    changed = True
    while changed:
        changed = False
        ok = [x for x in sites if x.reason is None]
        reached: dict[_Binding, set[int]] = {}
        wanted: dict[tuple[int, int], set[bytes]] = {}
        for x in ok:
            for b, reads in x.via.items():
                reached.setdefault(b, set()).update(reads)
            for e in x.edits:
                wanted.setdefault((e.start, e.end), set()).add(e.text)
        for x in ok:
            shared = _shared(x.via, scopes, reached)
            if shared is not None:
                x.reason, x.own = (
                    (
                        f"`{shared[1]}` also feeds a call or a use this rewrite does not convert:"
                        " a shared variable is rewritten for every use or for none"
                    ),
                    False,
                )
                x.shared = shared
            elif any(len(wanted[(e.start, e.end)]) > 1 for e in x.edits):
                x.reason, x.own = "two calls need different rewrites of one shared literal", False
            changed = changed or x.reason is not None
    unproven: list[Unproven] = []
    for x in sites:
        if x.reason is None:
            continue
        reason = x.reason
        if x.own:
            mine = set[int]().union(*x.via.values())
            shared = _shared(x.via, scopes, dict.fromkeys(x.via, mine))
            if shared is not None:
                reason += f"; `{shared[1]}` is shared, so the calls that read it stay unchanged too"
        site = Unproven.at(x.call, reason)
        if x.own:
            site = replace(site, gives=tuple(_tag(b, scopes) for b in x.via))
        elif x.shared is not None:
            site = replace(site, waits=(_tag(x.shared, scopes),))
        unproven.append(site)
    seen = {h.id for x in sites for h in x.hits}
    unproven.extend(Unproven.at(s, _unreached(s, scopes)) for s in strings if s.id not in seen)
    done = [x for x in sites if x.reason is None]
    edits = sorted(
        {(e.start, e.end, e.text): e for x in done for e in x.edits}.values(), key=lambda e: e.start
    )
    unproven.sort(key=lambda u: u.line)
    return Plan(
        tuple(edits),
        tuple(unproven),
        cleared=len({h.id for x in done for h in x.hits}),
        adapter=tuple(u for x in done for u in x.selected),
        tables=frozenset[str]().union(
            *(_tables(expand(u, scopes)) for u in url_chains(strings, scopes))
        ),
    )


register(ODATA_TRANSFORM, Transform("javascript", (HTML_PAGE, 3), _plan_odata, needs_target=True))

_KINDS = {
    "lookup": "lookup",
    "customer": "lookup",
    "owner": "lookup",
    "picklist": "option",
    "state": "option",
    "status": "option",
    "money": "money",
    "datetime": "date",
    "decimal": "string",
    "bigint": "string",
}

_ADAPTER = r"""/* Generated by `crm inventory convert` (ADR 0034): do not edit, re-run convert.
   Load this web resource before the scripts that call CrmODataV2.open. */
(function (global) {
  "use strict";
  // entity set -> { entity, attrs: logical name -> [the v2 spelling, the adapter kind],
  //   write (a written entity only): schema name -> [logical name, write kind, navigations] }
  var TABLE = __TABLE__;
  var SET = /\/api\/data\/v[0-9.]+\/([^\/(?]+)/;
  var BRACED = /^([^(?]*\/api\/data\/v[0-9.]+\/[^\/(?]+)\((?:\{|%7B)([0-9a-f-]{36})(?:\}|%7D)\)/i;
  // Whether `<nav>@odata.bind: null` clears a lookup on the target (Dataverse online only).
  var CLEARS = __CLEARS__;
  var RAW = Object.getOwnPropertyDescriptor(XMLHttpRequest.prototype, "responseText");

  // v2 never returns null for an option set, money or lookup: the empty form is an object.
  function convert(kind, value) {
    if (value === null || value === undefined) {
      return kind === "option" || kind === "money" ? { Value: null } : null;
    }
    if (kind === "option") { return { Value: value }; }
    if (kind === "money") { return { Value: String(value) }; }
    if (kind === "date") { return "/Date(" + Date.parse(value) + ")/"; }
    if (kind === "string") { return String(value); }
    return value;
  }

  function row(entity, source) {
    var out = {};
    Object.keys(source).forEach(function (key) {
      if (key.indexOf("@") >= 0) { return; }
      var lookup = /^_(.+)_value$/.exec(key);
      var def = entity.attrs[lookup ? lookup[1] : key] || [lookup ? lookup[1] : key, "plain"];
      out[def[0]] = lookup
        ? (source[key] === null ? { Id: null, LogicalName: null, Name: null } : {
            Id: source[key],
            LogicalName: source[key + "@Microsoft.Dynamics.CRM.lookuplogicalname"],
            Name: source[key + "@OData.Community.Display.V1.FormattedValue"]
          })
        : convert(def[1], source[key]);
    });
    return out;
  }

  function toV2(set, text) {
    var body = JSON.parse(text);
    if (body.error) {
      var message = body.error.message;
      return JSON.stringify({ error: { code: body.error.code,
        message: { lang: "en-US", value: typeof message === "string" ? message : "" } } });
    }
    var entity = TABLE[set] || { attrs: {} };
    var d;
    if (Array.isArray(body.value)) {
      d = { results: body.value.map(function (r) { return row(entity, r); }) };
      if (body["@odata.count"] !== undefined) { d.__count = String(body["@odata.count"]); }
    } else {
      d = row(entity, body);
    }
    return JSON.stringify({ d: d });
  }

  // A v2 write body to the Web API's, by TABLE[set].write: schema name -> [logical name, the
  // write kind, { entity it can point at: [navigation property, its entity set] }]. A value it
  // cannot map throws before anything is sent: a wrong write corrupts data.
  var GUID = /^\{?([0-9a-fA-F]{8}-(?:[0-9a-fA-F]{4}-){3}[0-9a-fA-F]{12})\}?$/;
  var V2DATE = /^\/Date\((-?[0-9]+)(?:[+-][0-9]{4})?\)\/$/;
  var ISO = /^(\d{4})-(\d{2})-(\d{2})(T\d{2}:\d{2}(?::\d{2}(?:\.\d+)?)?(?:Z|[+-]\d{2}:\d{2})?)?$/;

  function fail(why) { throw new Error("CrmODataV2: " + why + "; nothing was sent"); }

  function pad(n) { return (n < 10 ? "0" : "") + n; }

  function number(where, value) {
    var n = typeof value === "string" && value.trim() !== "" ? Number(value) : value;
    if (typeof n !== "number" || !isFinite(n)) { fail(where + " is not a number"); }
    // A double keeps 15 significant digits: a longer v2 decimal, money or bigint string would
    // be written changed.
    var digits = typeof value === "string" ? value.trim().replace(/^[+-]/, "").split(/e/i)[0]
      .replace(".", "").replace(/^0+/, "").replace(/0+$/, "") : "";
    if (digits.length > 15) { fail(where + " has more than 15 significant digits"); }
    return n;
  }

  function wrapped(where, value, what) {
    if (value === null || typeof value !== "object" || !("Value" in value)) {
      fail(where + " is " + what + " written as {Value: ...}");
    }
    return value.Value;
  }

  function date(where, value, dateOnly) {
    var m = typeof value === "string" ? V2DATE.exec(value) : null;
    // ISO 8601 only, on a real calendar day: `Date.parse` also takes `01/02/2020` and rolls
    // `2020-02-30` into March.
    var iso = !m && typeof value === "string" ? ISO.exec(value) : null;
    if (iso) {
      var month = Number(iso[2]) - 1, dayOf = Number(iso[3]);
      var day = new Date(Date.UTC(Number(iso[1]), month, dayOf));
      if (day.getUTCMonth() !== month || day.getUTCDate() !== dayOf) {
        fail(where + " is not a real calendar day");
      }
      if (dateOnly && !iso[4]) { return value; }
    }
    var ms = m ? Number(m[1]) : (iso ? Date.parse(value) : NaN);
    if (isNaN(ms)) { fail(where + " is a date neither /Date(n)/ nor ISO 8601"); }
    var d = new Date(ms);
    // A DateOnly column (Edm.Date) takes no time part: the calendar day the script built.
    return dateOnly ? d.getFullYear() + "-" + pad(d.getMonth() + 1) + "-" + pad(d.getDate())
      : d.toISOString();
  }

  function bind(out, where, kind, navs, value) {
    var targets = Object.keys(navs).sort();
    // v2 clears a lookup with `{Id: null, LogicalName: null}`, the shape a read hands back too.
    if (value && value.Id === null && value.LogicalName == null) { value = null; }
    if (value === null) {
      // A customer's navigation properties each clear it, whatever it points at (live probe).
      var one = kind === "customer" ? targets.length > 0
        : kind === "lookup" && targets.length === 1;
      if (!one) {
        fail(where + ": no single navigation property clears a null " + kind + " lookup");
      }
      // On-premises v9 rejects `<nav>@odata.bind: null` and ignores `<nav>: null`.
      if (!CLEARS) { fail(where + ": on-premises v9 clears no lookup in a write body"); }
      out[navs[targets[0]][0] + "@odata.bind"] = null;
      return;
    }
    var id = value && typeof value.Id === "string" ? GUID.exec(value.Id) : null;
    if (!id || typeof value.LogicalName !== "string") {
      fail(where + " is a lookup not written as {Id, LogicalName}");
    }
    var nav = navs[value.LogicalName];
    if (!nav) { fail(where + " cannot point at " + value.LogicalName + " in the target"); }
    out[nav[0] + "@odata.bind"] = "/" + nav[1] + "(" + id[1] + ")";
  }

  function toWebApi(table, body) {
    var out = {};
    Object.keys(body).forEach(function (name) {
      if (name === "__metadata") { return; }
      var where = table.entity + "." + name;
      var def = table.write[name];
      if (!def) { fail(where + " is not an attribute in the target inventory"); }
      var logical = def[0], kind = def[1], value = body[name];
      if (kind === "lookup" || kind === "customer" || kind === "owner") {
        bind(out, where, kind, def[2], value);
        return;
      }
      if (kind === "none") { fail(where + " has a type a write does not translate"); }
      if (value === null) { out[logical] = null; return; }
      if (kind === "option") {
        value = wrapped(where, value, "an option set");
        if (value !== null && (typeof value !== "number" || value % 1 !== 0)) {
          fail(where + " is an option set whose Value is not an integer");
        }
      } else if (kind === "money") {
        value = wrapped(where, value, "money");
        value = value === null ? null : number(where, value);
      } else if (kind === "date" || kind === "dateonly") {
        value = date(where, value, kind === "dateonly");
      } else if (kind === "number") {
        value = number(where, value);
      } else if (typeof value !== kind) {
        fail(where + " is not a " + kind);
      }
      out[logical] = value;
    });
    return out;
  }

  // A converted write: the method was translated at convert time, so an X-HTTP-Method header
  // would turn an update or a delete back into a create. The body is translated at send.
  function guard(xhr, method, table) {
    var header = xhr.setRequestHeader, send = xhr.send, bad = false;
    xhr.setRequestHeader = function (name) {
      if (String(name).toLowerCase() === "x-http-method") {
        bad = true;
        fail("X-HTTP-Method is set on a converted " + method);
      }
      return header.apply(xhr, arguments);
    };
    xhr.send = function (body) {
      if (bad) { fail("X-HTTP-Method is set on a converted " + method); }
      if (method !== "DELETE" && body !== null && body !== undefined) {
        var parsed;
        try { parsed = JSON.parse(body); } catch (e) { fail(method + " body is not JSON"); }
        if (parsed === null || typeof parsed !== "object" || Array.isArray(parsed)) {
          fail(method + " body is not a JSON object");
        }
        body = JSON.stringify(toWebApi(table, parsed));
      }
      return send.call(xhr, body);
    };
  }

  global.CrmODataV2 = {
    // A no-op: a ribbon command calls it as its first action so this file loads before the rest.
    load: function () {},
    toV2: toV2,
    open: function (xhr, method, url) {
      var set = SET.exec(String(url)), args = Array.prototype.slice.call(arguments, 1);
      // v2 took a key in braces, as getId() returns it; the Web API answers 400 (live probe).
      if (set) { args[1] = String(url).replace(BRACED, "$1($2)"); }
      xhr.open.apply(xhr, args);
      xhr.setRequestHeader("OData-MaxVersion", "4.0");
      xhr.setRequestHeader("OData-Version", "4.0");
      // A create returns its record, as v2 did.
      xhr.setRequestHeader("Prefer", (method === "POST" ? "return=representation," : "") +
        'odata.include-annotations="*"');
      // A PATCH on a missing key would create the record; v2 MERGE failed instead.
      if (method === "PATCH") { xhr.setRequestHeader("If-Match", "*"); }
      if (method !== "GET") {
        guard(xhr, method, (set && TABLE[set[1]]) || { entity: "", write: {} });
      }
      var seen, converted;
      Object.defineProperty(xhr, "responseText", { configurable: true, get: function () {
        var text = RAW.get.call(xhr);
        if (xhr.readyState !== 4 || !text || !set) { return text; }
        if (text !== seen) {
          try { converted = toV2(set[1], text); } catch (e) { converted = text; }
          seen = text;
        }
        return converted;
      } });
    }
  };
})(typeof window !== "undefined" ? window : globalThis);
"""

_WRITE_KINDS = {
    "lookup": "lookup",
    "customer": "customer",
    "owner": "owner",
    "picklist": "option",
    "state": "option",
    "status": "option",
    "money": "money",
    "datetime": "date",
    "integer": "number",
    "bigint": "number",
    "decimal": "number",
    "double": "number",
    "string": "string",
    "memo": "string",
    "uniqueidentifier": "string",
    "boolean": "boolean",
}
"""The adapter's write kind for each attribute type; any other type is "none" and throws."""


def whole_adapter(target: Target) -> str:
    """The adapter for every table of *target* that `unspelled` does not name."""
    named = [e for e in target.entities.values() if e.set_name and e.unwritable is None]
    return render_adapter({u for e in named for u in _written(e, target)}, target.clears_lookups)


def unspelled(text: bytes, target: Target) -> str | None:
    """Why no adapter can be made for the Web API addresses *text* spells out, or None."""
    called = {m.decode() for m in re.findall(rb"/api/data/v[\d.]+/(\w+)", text)}
    for e in target.entities.values():
        if e.set_name in called and e.unwritable is not None:
            return e.unwritable
    return None


def render_adapter(used: set[Used], clears_lookups: bool = False) -> str:
    """The adapter module for the attributes *used* by a work package's rewritten calls;
    *clears_lookups* is `Target.clears_lookups`.
    """
    table: dict[str, tuple[str, dict[str, list[str]], dict[str, list[object]]]] = {}
    for u in sorted(used):
        _, attrs, write = table.setdefault(u.set_name, (u.entity, {}, {}))
        attrs.setdefault(u.attribute, [u.v2_name, _KINDS.get(u.kind, "plain")])
        if u.write:
            kind = "dateonly" if u.date_only else _WRITE_KINDS.get(u.kind, "none")
            write[u.v2_name] = [u.attribute, kind, {t: [n, s] for t, n, s in u.navs}]
    table_json = {
        k: {"entity": e, "attrs": a, **({"write": w} if w else {})}
        for k, (e, a, w) in table.items()
    }
    return _ADAPTER.replace("__TABLE__", json.dumps(table_json, sort_keys=True, indent=2)).replace(
        "__CLEARS__", json.dumps(clears_lookups)
    )
