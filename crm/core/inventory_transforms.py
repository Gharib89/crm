"""The transform registry for `crm inventory convert` and its transforms (ADR 0034).

A **transform** is named by a compatibility rule's optional ``transform`` id. It reads
one source file's syntax tree and returns a `Plan`: the byte edits it can prove
equivalent, and the **unproven** sites where the rule matches but the rewrite is not
provable. A transform never writes; the engine applies the edits, gates them and
emits the patch.

A transform registers itself with `register` and names its rule's id in
``compatibility-rules.json``. A file whose findings name several transforms runs them
one after another on the text the one before left, so a transform never sees a site an
earlier one rewrote, and each owns the sites its rule describes.
"""

from __future__ import annotations

import re
from collections.abc import Callable, Iterable, Mapping
from dataclasses import dataclass, replace
from typing import TYPE_CHECKING, Literal, NamedTuple

if TYPE_CHECKING:
    from tree_sitter import Node


@dataclass(frozen=True)
class Edit:
    """Replace the bytes ``[start, end)`` of the source with *text*."""

    start: int
    end: int
    text: bytes


ReturnUse = Literal["assigned", "returned", "argument", "member", "discarded", "other"]


@dataclass(frozen=True)
class Unproven:
    """A site (1-based *line*) the rule matches but the transform will not rewrite, and why.

    *column* (0-based) pins the site within its line and *return_use* is how the site's call
    result is read, where the transform knows them (see `_return_use`). *function* names the
    function the site is in, or the one a form or ribbon site registers, which *library* (a
    lowercase web resource name) holds. *gives* names what this refusal keeps from being rewritten
    in the file and *waits* the refusals of the same file it only follows from.
    """

    line: int
    reason: str
    return_use: ReturnUse | None = None
    column: int | None = None
    function: str | None = None
    library: str | None = None
    gives: tuple[str, ...] = ()
    waits: tuple[str, ...] = ()

    @classmethod
    def at(cls, node: Node, reason: str, return_use: ReturnUse | None = None) -> Unproven:
        """The site that starts at *node*."""
        return cls(node.start_point.row + 1, reason, return_use, node.start_point.column)


class Used(NamedTuple):
    """An attribute a rewritten call selects, for the OData adapter's table: the Web API entity
    set and entity, the attribute's logical name, the spelling the v2 call used and its type.

    A rewritten write adds every attribute of the entity it writes (*write*), spelled by schema
    name, with whether a date is DateOnly and, for a lookup, each (target entity, navigation
    property, target entity set) it can point at.
    """

    set_name: str
    entity: str
    attribute: str
    v2_name: str
    kind: str
    write: bool = False
    date_only: bool = False
    navs: tuple[tuple[str, str, str], ...] = ()


@dataclass(frozen=True)
class Plan:
    """What a transform proved. *done* names the registered functions a handler transform
    rewrote. *cleared* is how many sites of the rule's detection the edits remove, where that
    is not one per edit. *threaded*, *unreachable* and *boundary* count the helpers it gave a
    ``formContext``, the functions no handler reaches and the helpers a caller outside the
    file keeps from being rewritten. *adapter* lists what the rewritten OData calls select.
    *tables* holds the logical name of every table the file's OData v2 URLs name, rewritten or not.
    *notes* says what a reader of the ledger must know of the calls the plan read.
    """

    edits: tuple[Edit, ...]
    unproven: tuple[Unproven, ...]
    done: tuple[str, ...] = ()
    cleared: int | None = None
    threaded: int = 0
    unreachable: int = 0
    boundary: int = 0
    adapter: tuple[Used, ...] = ()
    tables: frozenset[str] = frozenset()
    notes: tuple[str, ...] = ()


@dataclass(frozen=True)
class Page:
    """What an HTML page tells a context transform about each of its inline scripts.

    *bound* holds the `SCOPE_NAMES` any inline script of the page binds, since they share one
    global scope. *no_xrm*, *no_parent* and *no_getter* say why an unqualified ``Xrm``, a
    ``parent.Xrm`` or a ``GetGlobalContext()`` is not provable in this page; empty when it is.
    """

    bound: frozenset[bytes] = frozenset()
    no_xrm: str = ""
    no_parent: str = ""
    no_getter: str = ""


@dataclass(frozen=True)
class Transform:
    """A registered transform: its grammar, the web resource types it reads, its planner.

    A transform with *needs_handlers* is also given the form handlers that call the file:
    each registered function name, mapped to whether any registration passes it positional
    ``parameters``. It is also given the ribbon command functions (``commands``) that the
    ribbon diffs call. A transform with *needs_target* is given the target inventory's names
    (None when the run has none). A transform with *needs_page* is given the `Page` when it reads
    an HTML page's inline script, and nothing more for a script. A transform with *accounts_all*
    never lets a finding pass silently: where the rule matches but no site is code it can place
    (a comment), the engine records the whole file for review.
    """

    language: str
    web_resource_types: tuple[int, ...]
    plan: Callable[..., Plan]
    needs_handlers: bool = False
    needs_target: bool = False
    accounts_all: bool = False
    needs_page: bool = False


TRANSFORMS: dict[str, Transform] = {}
"""Registered transforms by id. Tests swap entries in to exercise the engine."""


def register(transform_id: str, transform: Transform) -> None:
    if transform_id in TRANSFORMS:
        raise ValueError(f"transform {transform_id!r} is already registered")
    TRANSFORMS[transform_id] = transform


SAME_METHOD = frozenset(
    (
        "getClientUrl",
        "getQueryStringParameters",
        "getVersion",
        "isOutlookClient",
        "isOutlookOnline",
        "prependOrgName",
    )
)
"""Methods `Xrm.Page.context` and `Xrm.Utility.getGlobalContext()` both carry under one name.

A method that moved to a settings property (`getUserName` to `userSettings.userName`) is not
here: the `context-settings` transform owns it, see `CONTEXT_SETTINGS`. `getServerUrl` is not
here either: the `server-url` transform renames it."""
_GET_GLOBAL_CONTEXT = b".Utility.getGlobalContext()"
"""What replaces ``.Page.context`` after the ``Xrm`` of the call, its qualifier kept."""
SCOPE_NAMES = (b"Xrm", b"parent", b"window", b"GetGlobalContext")
"""The globals a context call is proven from: a file that binds one may mean something else."""
PARENT_XRM_NOTE = (
    "Microsoft lists parent.Xrm as deprecated: it works only in an HTML web resource on a form,"
    " so plan its replacement (getContentWindow on the form, or a PCF control)"
)
"""The ledger note of a file with a ``parent.Xrm`` context call or, in a page, form access."""
PAGE_XRM_NOTE = (
    "Microsoft does not support an unqualified Xrm in an HTML web resource, although"
    " ClientGlobalContext.js.aspx sets one: GetGlobalContext() is the documented call"
)
"""The ledger note of a page with a rewritten unqualified ``Xrm`` call."""


def _is_xrm_page_context(node: Node) -> bool:
    """True for the syntax node of exactly ``Xrm.Page.context``, nothing wrapped around it."""
    if node.type != "member_expression":
        return False
    obj, prop = node.child_by_field_name("object"), node.child_by_field_name("property")
    if obj is None or prop is None or prop.text != b"context" or obj.type != "member_expression":
        return False
    root, page = obj.child_by_field_name("object"), obj.child_by_field_name("property")
    return root is not None and page is not None and _is_xrm(root) and page.text == b"Page"


def _is_xrm(root: Node) -> bool:
    """True for ``Xrm`` or a qualified ``<owner>.Xrm`` (``window.Xrm``, ``parent.Xrm``)."""
    if root.type == "member_expression":
        prop = root.child_by_field_name("property")
        return prop is not None and prop.text == b"Xrm"
    return root.type == "identifier" and root.text == b"Xrm"


_DECLARES = frozenset(
    (
        "variable_declarator",
        "function_declaration",
        "function_expression",
        "generator_function_declaration",
        "class_declaration",
    )
)
_PATTERNS = frozenset(
    (
        "formal_parameters",
        "rest_pattern",
        "array_pattern",
        "object_pattern",
        "pair_pattern",
        "import_clause",
        "import_specifier",
        "namespace_import",
    )
)
_ASSIGNS = frozenset(
    (
        "assignment_expression",
        "augmented_assignment_expression",
        "assignment_pattern",
        "object_assignment_pattern",
        "for_in_statement",
    )
)


def _binds_xrm(node: Node) -> bool:
    """True when *node* is an ``Xrm`` identifier that declares or assigns a local name."""
    return _binds_name(node, b"Xrm")


def _binds_name(node: Node, name: bytes) -> bool:
    """True when *node* is an identifier *name* that declares or assigns a local name."""
    if node.type not in ("identifier", "shorthand_property_identifier_pattern"):
        return False
    if node.text != name or node.parent is None:
        return False
    parent = node.parent
    if parent.type in _DECLARES:
        return parent.child_by_field_name("name") == node
    if parent.type in _ASSIGNS:
        return parent.child_by_field_name("left") == node
    if parent.type == "arrow_function":
        return parent.child_by_field_name("parameter") == node
    if parent.type == "catch_clause":
        return parent.child_by_field_name("parameter") == node
    return parent.type in _PATTERNS


def bound_names(nodes: Iterable[Node]) -> frozenset[bytes]:
    """The `SCOPE_NAMES` that *nodes* declare or assign, in any scope. Setting ``window.parent``,
    ``parent.Xrm`` or ``window.GetGlobalContext`` counts; ``window.Xrm`` is `page_bindings`' own.
    """
    names: set[bytes] = set()
    for n in nodes:
        names.update(name for name in SCOPE_NAMES if _binds_name(n, name))
        names |= _set_members(n) - {b"Xrm"}
    return frozenset(names)


def page_bindings(nodes: Iterable[Node]) -> frozenset[bytes]:
    """The `bound_names` of *nodes*, and ``Xrm`` when one sets ``<owner>.Xrm``, which is the
    ``Xrm`` the other scripts of a page read.
    """
    nodes = list(nodes)
    return bound_names(nodes).union(*map(_set_members, nodes))


def _set_members(node: Node) -> frozenset[bytes]:
    """The `SCOPE_NAMES` the assignment *node* sets through a member, written with a dot or a
    string subscript. The owner of an ``Xrm`` may be an alias of ``window``, so any owner counts.
    """
    left = node.child_by_field_name("left") if node.type == "assignment_expression" else None
    owner = left.child_by_field_name("object") if left is not None else None
    if left is None or owner is None:
        return frozenset()
    index = left.child_by_field_name("index")
    name = _prop(left) if index is None else _static_name(index)
    if name == b"Xrm":
        framed = owner.text == b"parent" or _is_window_parent(owner)
        return frozenset((name, b"parent") if framed else (name,))
    if name in (b"parent", b"GetGlobalContext") and owner.text == b"window":
        return frozenset((name,))
    return frozenset()


_OWN_SCOPE = frozenset(
    (
        "function_declaration",
        "function_expression",
        "generator_function",
        "generator_function_declaration",
        "arrow_function",
        "method_definition",
    )
)
"""The nodes whose parameters and body names a page never sees."""


def library_names(root: Node) -> frozenset[bytes]:
    """The `SCOPE_NAMES` the library *root* sets for a page that loads it: a declaration outside
    any function, an assignment to a name no function around it declares, and a member such as
    ``window.Xrm`` set anywhere.
    """
    names: frozenset[bytes] = frozenset()
    pending: list[tuple[Node, frozenset[bytes]]] = [(root, frozenset())]
    while pending:
        scope, outer = pending.pop()
        own, nested = _scope_nodes(scope)
        assigned = [n for n in own if _assigns_bare(n)]
        declared = bound_names(n for n in own if n.type in _NAMES and not _assigns_bare(n))
        names |= page_bindings(n for n in own if n.type == "assignment_expression")
        if scope == root:
            names |= declared
        else:
            outer |= declared
        names |= bound_names(assigned) - outer
        pending += [(fn, outer) for fn in nested]
    return names


def _scope_nodes(scope: Node) -> tuple[list[Node], list[Node]]:
    """The nodes of *scope* outside its nested functions, a nested declaration's name included,
    and those functions.
    """
    own: list[Node] = []
    nested: list[Node] = []
    stack = list(scope.children)
    while stack:
        node = stack.pop()
        if node.type in _OWN_SCOPE:
            nested.append(node)
            name = node.child_by_field_name("name") if node.type.endswith("_declaration") else None
            stack += [name] if name is not None else []
        else:
            own.append(node)
            stack.extend(node.children)
    return own, nested


def _assigns_bare(node: Node) -> bool:
    """True when *node* is a name assigned where it stands, with no declaration."""
    parent = node.parent
    if parent is None or parent.child_by_field_name("left") != node:
        return False
    if parent.type == "for_in_statement":
        return parent.child_by_field_name("kind") is None
    return parent.type in ("assignment_expression", "augmented_assignment_expression")


def _is_window_parent(node: Node) -> bool:
    """True for ``window.parent``."""
    root = node.child_by_field_name("object") if _prop(node) == b"parent" else None
    return root is not None and root.type == "identifier" and root.text == b"window"


def _is_parent_xrm(xrm: Node) -> bool:
    """True for ``parent.Xrm`` or ``window.parent.Xrm``."""
    owner = xrm.child_by_field_name("object") if xrm.type == "member_expression" else None
    if owner is None:
        return False
    if owner.type == "identifier":
        return _prop(xrm) == b"Xrm" and owner.text == b"parent"
    return _prop(xrm) == b"Xrm" and _is_window_parent(owner)


def _context_problem(xrm: Node, bound: frozenset[bytes], page: Page | None) -> str | None:
    """Why the global context read off *xrm* is not proven, else None. *bound* is the file's own
    `bound_names`; a page adds those of its other scripts.
    """
    if page is not None:
        bound |= page.bound
    if _is_parent_xrm(xrm):
        owner = xrm.child_by_field_name("object")
        if b"parent" in bound:
            return "parent is bound in this file, so it may not be the parent frame"
        if owner is not None and owner.type == "member_expression" and b"window" in bound:
            return "window is bound in this file, so window.parent may not be the parent frame"
        if _in_optional_chain(xrm, owner):
            return "an optional chain: the rewrite would drop its short-circuit"
        return page.no_parent or None if page is not None else None
    problem = _xrm_problem(xrm, b"Xrm" in bound)
    return problem or (page.no_xrm or None if page is not None else None)


def _context_notes(plan: Plan, seen: list[Node], rewritten: list[Node], page: Page | None) -> Plan:
    """*plan* with the ledger notes the ``Xrm`` nodes *seen* and those *rewritten* call for."""
    notes: list[str] = []
    if any(_is_parent_xrm(x) for x in seen):
        notes.append(PARENT_XRM_NOTE)
    if page is not None and any(x.type == "identifier" for x in rewritten):
        notes.append(PAGE_XRM_NOTE)
    return replace(plan, notes=tuple(notes))


def _in_optional_chain(*nodes: Node | None) -> bool:
    return any(n is not None and any(c.type == "optional_chain" for c in n.children) for n in nodes)


_PAGE_FORM_ACCESS = (
    "form access from a page has no mechanical rewrite: pass the page the formContext from the"
    " form, through getContentWindow on its web resource control"
)


def _plan_global_context(root: Node, page: Page | None = None) -> Plan:
    """Rewrite ``Xrm.Page.context.<m>(...)`` to ``Xrm.Utility.getGlobalContext().<m>(...)``.

    A ``parent.Xrm`` or ``window.parent.Xrm`` keeps its qualifier. In a *page* no other
    transform reads ``Xrm.Page``, so its form access is listed here, site by site.

    Only a direct call of a `SAME_METHOD` is rewritten. Any other use of the context
    (an alias, an argument, a moved method) is unproven. Strings and comments are
    not syntax nodes of that shape, so they are never matched.
    """
    edits: list[Edit] = []
    unproven: list[Unproven] = []
    nodes = walk(root)
    bound = bound_names(nodes)
    seen: list[Node] = []
    rewritten: list[Node] = []
    for node in nodes if page is not None else ():
        xrm = node.child_by_field_name("object") if _prop(node) == b"Page" else None
        if xrm is None or not _is_xrm(xrm):
            continue
        if node.parent is None or not _is_xrm_page_context(node.parent):
            seen += [xrm] if _is_parent_xrm(xrm) else []
            unproven.append(Unproven.at(node, _PAGE_FORM_ACCESS))
    for node in filter(_is_xrm_page_context, nodes):
        parent = node.parent
        method = (
            parent.child_by_field_name("property")
            if parent is not None
            and parent.type == "member_expression"
            and parent.child_by_field_name("object") == node
            else None
        )
        call = parent.parent if parent is not None else None
        called = (
            call is not None
            and call.type == "call_expression"
            and call.child_by_field_name("function") == parent
        )
        found = _context_receiver(node)
        if found is None:
            continue
        xrm, _ = found
        seen.append(xrm)
        if (problem := _context_problem(xrm, bound, page)) is not None:
            unproven.append(Unproven.at(node, problem))
        elif _in_optional_chain(node, node.child_by_field_name("object"), parent, call):
            unproven.append(
                Unproven.at(node, "an optional chain: the rewrite would drop its short-circuit")
            )
        elif method is None or not called:
            unproven.append(
                Unproven.at(node, "Xrm.Page.context is used other than as a direct call")
            )
        elif method.text is not None and (
            method.text.decode() in CONTEXT_SETTINGS or method.text == b"getServerUrl"
        ):
            continue
        elif method.text is None or method.text.decode() not in SAME_METHOD:
            name = method.text.decode() if method.text else "?"
            unproven.append(
                Unproven.at(node, f"{name} has no same-name method on getGlobalContext()")
            )
        else:
            text = (xrm.text or b"") + _GET_GLOBAL_CONTEXT
            edits.append(Edit(node.start_byte, node.end_byte, text))
            rewritten.append(xrm)
    return _context_notes(_finish(edits, unproven), seen, rewritten, page)


register("global-context", Transform("javascript", (1, 3), _plan_global_context, needs_page=True))


def walk(root: Node) -> list[Node]:
    """Every node of the tree under *root*, itself included."""
    out: list[Node] = []
    stack = [root]
    while stack:
        node = stack.pop()
        out.append(node)
        stack.extend(node.children)
    return out


def _prop(node: Node | None) -> bytes | None:
    """The property name of a member expression, else None."""
    if node is None or node.type != "member_expression":
        return None
    prop = node.child_by_field_name("property")
    return prop.text if prop is not None else None


def _no_args(call: Node) -> bool:
    args = call.child_by_field_name("arguments")
    return args is not None and args.named_child_count == 0


def _called(member: Node) -> Node | None:
    """The call expression whose function is exactly *member*, else None."""
    call = member.parent
    if call is None or call.type != "call_expression":
        return None
    return call if call.child_by_field_name("function") == member else None


def _xrm_problem(xrm: Node, shadowed: bool) -> str | None:
    if xrm.type == "member_expression":
        return "a qualified Xrm may be another frame"
    if shadowed:
        return "Xrm is bound in this file, so it may not be the global"
    return None


def _finish(edits: list[Edit], unproven: list[Unproven]) -> Plan:
    edits.sort(key=lambda e: e.start)
    unproven.sort(key=lambda u: u.line)
    return Plan(tuple(edits), tuple(unproven))


CONTEXT_SETTINGS = {
    "getIsAutoSaveEnabled": b"organizationSettings.isAutoSaveEnabled",
    "getOrgLcid": b"organizationSettings.languageId",
    "getOrgUniqueName": b"organizationSettings.uniqueName",
    "getTimeZoneOffsetMinutes": b"userSettings.getTimeZoneOffsetMinutes()",
    "getUserId": b"userSettings.userId",
    "getUserLcid": b"userSettings.languageId",
    "getUserName": b"userSettings.userName",
    "getUserRoles": b"userSettings.roles",
}
"""Each method of the global context that moved to a settings property or method, with the text
that replaces ``<method>()`` after ``Xrm.Utility.getGlobalContext()``."""


def _context_receiver(node: Node) -> tuple[Node, bool] | None:
    """For ``Xrm.Page.context`` or ``Xrm.Utility.getGlobalContext()`` the ``Xrm`` node and
    whether it is the first form, else None.
    """
    if _is_xrm_page_context(node):
        page = node.child_by_field_name("object")
        xrm = page.child_by_field_name("object") if page is not None else None
        return (xrm, True) if xrm is not None else None
    if node.type == "call_expression" and _no_args(node):
        fn = node.child_by_field_name("function")
        util = fn.child_by_field_name("object") if fn is not None else None
        if _prop(fn) == b"getGlobalContext" and _prop(util) == b"Utility" and util is not None:
            xrm = util.child_by_field_name("object")
            if xrm is not None and _is_xrm(xrm):
                return xrm, False
    return None


def _return_use(call: Node | None) -> ReturnUse:
    """How the value of *call* is read, for a reviewer finishing a rewrite the transform will
    not: ``assigned``, ``returned``, ``argument``, ``member`` (a property, method or index read
    off the result), ``discarded`` or ``other``.
    """
    if call is None:
        return "other"
    node, parent = call, call.parent
    while parent is not None and parent.type == "parenthesized_expression":
        node, parent = parent, parent.parent
    if parent is None:
        return "other"
    if parent.type in ("member_expression", "subscript_expression"):
        return "member" if parent.child_by_field_name("object") == node else "other"
    if parent.type == "variable_declarator":
        return "assigned" if parent.child_by_field_name("value") == node else "other"
    if parent.type in ("assignment_expression", "augmented_assignment_expression"):
        return "assigned" if parent.child_by_field_name("right") == node else "other"
    if parent.type == "return_statement":
        return "returned"
    if parent.type == "arrow_function":
        return "returned" if parent.child_by_field_name("body") == node else "other"
    if parent.type == "arguments":
        return "argument"
    return "discarded" if parent.type == "expression_statement" else "other"


def _plan_context_settings(root: Node, page: Page | None = None) -> Plan:
    """Rewrite ``<context>.getUserName()`` and the other moved methods to the property.

    The context is ``Xrm.Page.context`` or ``Xrm.Utility.getGlobalContext()``, on ``Xrm`` or on
    ``parent.Xrm`` and ``window.parent.Xrm``, whose qualifier stays. Only a
    direct no-argument call is rewritten. ``getUserRoles()`` holds GUID strings and
    ``userSettings.roles`` holds lookup objects, which a callee can read as strings
    whatever the call site shows, so it is always unproven.
    """
    nodes = walk(root)
    bound = bound_names(nodes)
    seen: list[Node] = []
    rewritten: list[Node] = []
    edits: list[Edit] = []
    unproven: list[Unproven] = []
    for m in nodes:
        name = _prop(m)
        recv = m.child_by_field_name("object") if name is not None else None
        found = _context_receiver(recv) if recv is not None else None
        if name is None or recv is None or found is None or name.decode() not in CONTEXT_SETTINGS:
            continue
        xrm, direct = found
        seen.append(xrm)
        call = _called(m)
        fn_node = recv.child_by_field_name("function") if not direct else None
        reason: str | None = _context_problem(xrm, bound, page)
        if reason is None and _in_optional_chain(
            recv, m, call, fn_node, recv.child_by_field_name("object")
        ):
            reason = "an optional chain: the rewrite would drop its short-circuit"
        elif reason is None and (call is None or not _no_args(call)):
            reason = f"{name.decode()} is used other than as a direct no-argument call"
        elif reason is None and call is not None:
            tail = call.text[len(m.text) :] if call.text and m.text else b""
            prop_node = m.child_by_field_name("property")
            dropped = (recv.text if direct and recv.text else b"") + tail
            dropped += prop_node.text if prop_node is not None and prop_node.text else b""
            if b"\n" in dropped:
                reason = "the call spans lines"
            elif name == b"getUserRoles":
                reason = (
                    "getUserRoles() returned GUID strings and userSettings.roles holds"
                    " {id, name} lookups: every read of the list needs review"
                )
        if reason is not None or call is None or recv.text is None or m.text is None:
            use = _return_use(call) if name == b"getUserRoles" else None
            unproven.append(Unproven.at(m, reason or "not a direct call", use))
            continue
        rewritten.append(xrm)
        gap = m.text[len(recv.text) : len(m.text) - len(name)]
        head = (xrm.text or b"") + _GET_GLOBAL_CONTEXT if direct else recv.text
        edits.append(
            Edit(recv.start_byte, call.end_byte, head + gap + CONTEXT_SETTINGS[name.decode()])
        )
    return _context_notes(_finish(edits, unproven), seen, rewritten, page)


register(
    "context-settings", Transform("javascript", (1, 3), _plan_context_settings, needs_page=True)
)


def _is_get_global_context(node: Node) -> bool:
    """True for a bare ``GetGlobalContext()`` call, the form a standalone page gets from
    ``ClientGlobalContext.js.aspx``.
    """
    fn = node.child_by_field_name("function") if node.type == "call_expression" else None
    is_name = fn is not None and fn.type == "identifier" and fn.text == b"GetGlobalContext"
    return is_name and _no_args(node)


def _plan_server_url(root: Node, page: Page | None = None) -> Plan:
    """Rename ``<context>.getServerUrl()`` to ``getClientUrl()``.

    The context is ``Xrm.Page.context``, ``Xrm.Utility.getGlobalContext()`` or
    ``GetGlobalContext()``, the first two also on ``parent.Xrm``. Only the method name is
    edited, so the text around it is untouched. Equivalence of the two methods is the rule's
    judgment, not documented by Microsoft: ``inventory verify`` is the proof. Any other receiver
    is unproven.
    """
    nodes = walk(root)
    bound = bound_names(nodes)
    gc_bound = b"GetGlobalContext" in (bound | page.bound if page is not None else bound)
    seen: list[Node] = []
    rewritten: list[Node] = []
    edits: list[Edit] = []
    unproven: list[Unproven] = []
    for m in nodes:
        name = m.child_by_field_name("property") if m.type == "member_expression" else None
        recv = m.child_by_field_name("object") if name is not None else None
        if name is None or recv is None or name.text != b"getServerUrl":
            continue
        call = _called(m)
        reason: str | None = None
        found = _context_receiver(recv)
        if found is not None:
            seen.append(found[0])
            reason = _context_problem(found[0], bound, page)
        elif _is_get_global_context(recv):
            if gc_bound:
                reason = "GetGlobalContext is bound in this file, so it may not be the global"
            elif page is not None:
                reason = page.no_getter or None
        else:
            reason = "the file does not prove the receiver is the global context"
        chain = (*walk(recv), *m.children, *(call.children if call else ()))
        if reason is None and any(n.type == "optional_chain" for n in chain):
            reason = "an optional chain: the rewrite would drop its short-circuit"
        elif reason is None and (call is None or not _no_args(call)):
            reason = "getServerUrl is used other than as a direct no-argument call"
        elif reason is None and call is not None and b"\n" in (call.text or b""):
            reason = "the call spans lines"
        if reason is not None:
            unproven.append(Unproven.at(m, reason))
            continue
        edits.append(Edit(name.start_byte, name.end_byte, b"getClientUrl"))
        rewritten += [found[0]] if found is not None else []
    return _context_notes(_finish(edits, unproven), seen, rewritten, page)


register("server-url", Transform("javascript", (1, 3), _plan_server_url, needs_page=True))


def _plan_grid_row(root: Node) -> Plan:
    """Rewrite ``<row>.getData().getEntity()`` to ``<row>.data.entity``.

    Only GridRowData has ``getEntity()``, so a ``getEntity()`` on a no-argument
    ``getData()`` is the grid chain whatever the receiver. A ``getData()`` or
    ``getEntity()`` alone has a receiver the file does not prove, so it is unproven.
    """
    nodes = walk(root)
    edits: list[Edit] = []
    unproven: list[Unproven] = []
    in_chain: set[int] = set()
    calls = [n for n in nodes if n.type == "call_expression"]
    for call in calls:
        fn = call.child_by_field_name("function")
        inner = fn.child_by_field_name("object") if fn is not None else None
        data_fn = inner.child_by_field_name("function") if inner is not None else None
        if (
            _prop(fn) != b"getEntity"
            or not _no_args(call)
            or inner is None
            or inner.type != "call_expression"
            or _prop(data_fn) != b"getData"
            or not _no_args(inner)
            or fn is None
            or data_fn is None
        ):
            continue
        in_chain.add(inner.start_byte)
        entity, data = fn.child_by_field_name("property"), data_fn.child_by_field_name("property")
        if entity is None or data is None or fn.text is None or inner.text is None:
            continue
        gap = fn.text[len(inner.text) : len(fn.text) - len(entity.text or b"")]
        tail = inner.text[len(data_fn.text or b"") :]
        dropped = (data.text or b"") + tail + (entity.text or b"")
        dropped += call.text[len(fn.text) :] if call.text else b""
        if _in_optional_chain(call, fn, inner, data_fn):
            unproven.append(
                Unproven.at(call, "an optional chain: the rewrite would drop its short-circuit")
            )
        elif b"\n" in dropped:
            unproven.append(Unproven.at(call, "the chain spans lines"))
        else:
            edits.append(Edit(data.start_byte, call.end_byte, b"data" + gap + b"entity"))
    for call in calls:
        fn = call.child_by_field_name("function")
        name = _prop(fn)
        if name not in (b"getData", b"getEntity") or not _no_args(call):
            continue
        if call.start_byte in in_chain or (fn is not None and _is_chain_member(call, fn)):
            continue
        who = "GridRow" if name == b"getData" else "GridRowData"
        unproven.append(
            Unproven.at(
                call,
                f"{name.decode()}() on a receiver the file does not prove is a {who}",
            )
        )
    return _finish(edits, unproven)


def _is_chain_member(call: Node, fn: Node) -> bool:
    """True for a ``getEntity()`` whose receiver is a no-argument ``getData()`` (a chain)."""
    inner = fn.child_by_field_name("object")
    return (
        _prop(fn) == b"getEntity"
        and inner is not None
        and inner.type == "call_expression"
        and _no_args(inner)
        and _prop(inner.child_by_field_name("function")) == b"getData"
    )


register("grid-row", Transform("javascript", (3,), _plan_grid_row))


_OFFLINE_SAME = frozenset(
    ("createRecord", "deleteRecord", "retrieveMultipleRecords", "retrieveRecord", "updateRecord")
)


def _plan_mobile_offline(root: Node) -> Plan:
    """Rewrite a direct call ``Xrm.Mobile.offline.<m>(...)`` to ``Xrm.WebApi.offline.<m>(...)``.

    Only the five record methods keep their name and arguments. ``isOfflineEnabled`` has no
    namesake (``isAvailableOffline`` asks whether the table is in the user's offline
    profile), and any other use of the namespace is unproven.
    """
    nodes = walk(root)
    shadowed = any(_binds_xrm(n) for n in nodes)
    edits: list[Edit] = []
    unproven: list[Unproven] = []
    for off in nodes:
        mobile = off.child_by_field_name("object") if _prop(off) == b"offline" else None
        xrm = mobile.child_by_field_name("object") if mobile is not None else None
        if mobile is None or xrm is None or _prop(mobile) != b"Mobile" or not _is_xrm(xrm):
            continue
        parent = off.parent
        member = (
            parent
            if parent is not None
            and parent.type == "member_expression"
            and parent.child_by_field_name("object") == off
            else None
        )
        call = _called(member) if member is not None else None
        name = (_prop(member) or b"").decode()
        reason = _xrm_problem(xrm, shadowed)
        if reason is None and _in_optional_chain(off, mobile, member, call):
            reason = "an optional chain: the rewrite would drop its short-circuit"
        elif reason is None and name == "isOfflineEnabled":
            reason = (
                "isOfflineEnabled has no namesake: isAvailableOffline asks a different question"
            )
        elif reason is None and (call is None or name not in _OFFLINE_SAME):
            reason = "Xrm.Mobile.offline is used other than as a direct call of a record method"
        word = mobile.child_by_field_name("property")
        if reason is not None or word is None:
            unproven.append(Unproven.at(off, reason or "not a direct call"))
        else:
            edits.append(Edit(word.start_byte, word.end_byte, b"WebApi"))
    return _finish(edits, unproven)


register("mobile-offline", Transform("javascript", (3,), _plan_mobile_offline))


def _member_object(node: Node | None) -> Node | None:
    return node.child_by_field_name("object") if node is not None else None


def _plan_entity_save(root: Node) -> Plan:
    """Rewrite a no-argument ``<x>.data.entity.save()`` to ``<x>.data.save()``.

    ``entity.save(saveOption)`` takes a string and ``data.save(saveOptions)`` an object, so
    a call with an argument is unproven.
    """
    edits: list[Edit] = []
    unproven: list[Unproven] = []
    nodes = walk(root)
    shadowed = any(_binds_xrm(n) for n in nodes)
    for call in nodes:
        if call.type == "member_expression":
            parent = call.parent
            if (
                _prop(call) == b"save"
                and _prop(call.child_by_field_name("object")) == b"entity"
                and _prop(_member_object(call.child_by_field_name("object"))) == b"data"
                and not (
                    parent is not None
                    and parent.type == "call_expression"
                    and parent.child_by_field_name("function") == call
                )
            ):
                unproven.append(Unproven.at(call, "entity.save is used other than as a call"))
            continue
        if call.type != "call_expression":
            continue
        save = call.child_by_field_name("function")
        entity = save.child_by_field_name("object") if save is not None else None
        data = entity.child_by_field_name("object") if entity is not None else None
        if _prop(save) != b"save" or _prop(entity) != b"entity" or _prop(data) != b"data":
            continue
        if save is None or entity is None:
            continue
        entity_word = entity.child_by_field_name("property")
        save_word = save.child_by_field_name("property")
        if entity_word is None or save_word is None or save.text is None or entity.text is None:
            continue
        between = save.text[len(entity.text) : len(save.text) - len(save_word.text or b"")]
        if _in_optional_chain(call, save, entity, data):
            unproven.append(
                Unproven.at(call, "an optional chain: the rewrite would drop its short-circuit")
            )
        elif (
            _prop(_member_object(data)) == b"Page"
            and (xrm := _member_object(_member_object(data))) is not None
            and (problem := _xrm_problem(xrm, shadowed)) is not None
        ):
            unproven.append(Unproven.at(call, problem))
        elif not _no_args(call):
            unproven.append(
                Unproven.at(
                    call, "save(saveOption) takes a string; data.save takes a saveOptions object"
                )
            )
        elif between.strip(b" \t") != b".":
            unproven.append(Unproven.at(call, "a comment or line break sits inside entity.save"))
        else:
            edits.append(Edit(entity_word.start_byte, save_word.start_byte, b""))
    return _finish(edits, unproven)


register("entity-save", Transform("javascript", (3,), _plan_entity_save))


_UTILITY_REVIEW = {
    "alertDialog": "openAlertDialog takes text and options objects and is asynchronous",
    "confirmDialog": "openConfirmDialog takes text and options objects and is asynchronous",
    "isActivityType": "isActivityType is synchronous, its replacement getEntityMetadata is not",
    "openEntityForm": "Xrm.Navigation.openForm takes entityFormOptions and is asynchronous",
    "openQuickCreate": "Xrm.Navigation.openForm takes entityFormOptions with createFromEntity",
    "openWebResource": "Xrm.Navigation.openWebResource takes (name, windowOptions, data)",
}


def _plan_xrm_utility_review(root: Node) -> Plan:
    """List each ``Xrm.Utility.<method>`` use of the methods that moved to Xrm.Navigation."""
    nodes = walk(root)
    shadowed = any(_binds_xrm(n) for n in nodes)
    unproven: list[Unproven] = []
    for n in nodes:
        name = _prop(n)
        util = n.child_by_field_name("object") if name is not None else None
        xrm = util.child_by_field_name("object") if util is not None else None
        if name is None or xrm is None or _prop(util) != b"Utility" or not _is_xrm(xrm):
            continue
        if name.decode() in _UTILITY_REVIEW:
            reason = _xrm_problem(xrm, shadowed) or _UTILITY_REVIEW[name.decode()]
            unproven.append(Unproven.at(n, reason))
    return _finish([], unproven)


register("xrm-utility-review", Transform("javascript", (3,), _plan_xrm_utility_review))

_KEYPRESS = frozenset(
    ("addOnKeyPress", "fireOnKeyPress", "hideAutoComplete", "removeOnKeyPress", "showAutoComplete")
)


def _plan_keypress_review(root: Node) -> Plan:
    """List each key-press or auto-complete call: the replacement is a custom control."""
    unproven = [
        Unproven.at(
            call,
            f"{(_prop(fn) or b'').decode()} has no API replacement: use a custom control (PCF)",
        )
        for call in walk(root)
        if call.type == "call_expression"
        and (fn := call.child_by_field_name("function")) is not None
        and (_prop(fn) or b"").decode() in _KEYPRESS
    ]
    return _finish([], unproven)


register("keypress-review", Transform("javascript", (3,), _plan_keypress_review))

_SOAP_2011 = re.compile(rb"(?i)/XRMServices/2011/(Organization|Discovery)\.svc")
"""The 2011 SOAP endpoints, matched the way the rule's detection pattern matches them."""


def _plan_soap_2011_review(root: Node) -> Plan:
    """List each string that names a 2011 SOAP endpoint, in code only (a comment is no site).

    A synchronous SOAP call cannot be proved equivalent to an asynchronous Web API call with
    a different response shape, so the script is never rewritten (ADR 0034).

    A string inside a template's substitution is part of the template's own site, so it is
    not listed again.
    """
    named = {
        n.id: m
        for n in walk(root)
        if n.type in ("string", "template_string") and (m := _SOAP_2011.search(n.text or b""))
    }
    sites = [n for n in walk(root) if n.id in named]
    unproven: list[Unproven] = []
    for n in sites:
        parent, nested = n.parent, False
        while parent is not None and not nested:
            nested = parent.id in named
            parent = parent.parent
        if not nested:
            unproven.append(
                Unproven.at(
                    n,
                    f"{named[n.id].group(1).decode()}.svc is the 2011 SOAP endpoint: a synchronous"
                    " SOAP call cannot be proved equivalent to an asynchronous Web API call",
                )
            )
    return _finish([], unproven)


register(
    "soap-2011-review",
    Transform("javascript", (3,), _plan_soap_2011_review, accounts_all=True),
)


ODATA_TRANSFORM = "odata-v2"
"""The transform whose rewritten calls need the generated adapter loaded ahead of them."""
HANDLER_TRANSFORM = "form-handler-context"
"""The id the form registration rule names. Its JS half is `_plan_handler_context`, its form XML
half `inventory_form_handlers.plan_form_handlers`."""

_CONTEXT_PARAM = re.compile(r"(?i)(e|ex|exec|execution)?_?(context|ctx)")
"""A first parameter that already reads as the execution context."""
_FUNCTIONS = frozenset(("function_declaration", "function_expression"))
_NESTED = frozenset(
    (
        "function_declaration",
        "function_expression",
        "generator_function_declaration",
        "generator_function",
        "arrow_function",
        "method_definition",
    )
)
_NAMES = frozenset(("identifier", "property_identifier", "shorthand_property_identifier"))


def _static_name(node: Node | None) -> bytes | None:
    """The name a property key or subscript index spells, None when only a run would tell."""
    if node is None or node.text is None or b"\\" in node.text:
        return None
    if node.type in ("string", "template_string"):
        return None if b"${" in node.text else node.text[1:-1]
    keys = ("property_identifier", "shorthand_property_identifier", "number")
    return node.text if node.type in keys else None


def _literal_name(literal: Node | None) -> bytes | None:
    """The name the object *literal* is assigned to where it is written, else None."""
    up = literal.parent if literal is not None and literal.type == "object" else None
    if up is None:
        return None
    if up.type == "variable_declarator":
        name, value = up.child_by_field_name("name"), up.child_by_field_name("value")
    elif up.type == "assignment_expression":
        name, value = up.child_by_field_name("left"), up.child_by_field_name("right")
    else:
        return None
    if name is None or value != literal or name.type not in ("identifier", "member_expression"):
        return None
    return name.text


def function_around(node: Node) -> Node | None:
    up = node.parent
    while up is not None and up.type not in _NESTED:
        up = up.parent
    return up


def _named_uses(nodes: list[Node]) -> dict[bytes, list[Node]]:
    """Every expression or binding that ends in a name, by that name: ``Ns``, ``window.Ns``,
    ``window["Ns"]``, each with the parentheses around it.
    """
    uses: dict[bytes, list[Node]] = {}
    for n in nodes:
        use, name = n, n.text
        if n.type == "member_expression":
            name = _prop(n)
        elif n.type == "subscript_expression":
            name = _static_name(n.child_by_field_name("index"))
        elif n.type not in (
            "identifier",
            "shorthand_property_identifier",
            "shorthand_property_identifier_pattern",
        ):
            continue
        while use.parent is not None and use.parent.type == "parenthesized_expression":
            use = use.parent
        if name is not None:
            uses.setdefault(name, []).append(use)
    return uses


def _reads_known_member(use: Node) -> bool:
    """True when *use* can only read or set one named member of the object, or its ``typeof``."""
    up = use.parent
    if up is None:
        return False
    if up.type == "unary_expression":
        operator = up.child_by_field_name("operator")
        return operator is not None and operator.type == "typeof"
    if up.child_by_field_name("object") != use:
        return False
    return up.type == "member_expression" or (
        up.type == "subscript_expression"
        and _static_name(up.child_by_field_name("index")) is not None
    )


def _loose_this(nodes: list[Node]) -> list[tuple[Node, list[bytes], Node]]:
    """Each ``this`` that does more than name one member, the names its function is bound to, and
    that function. An arrow function has the ``this`` of the function around it.
    """
    found: list[tuple[Node, list[bytes], Node]] = []
    for n in nodes:
        if n.type != "this" or _reads_known_member(n):
            continue
        fn = function_around(n)
        while fn is not None and fn.type == "arrow_function":
            fn = function_around(fn)
        if fn is None:
            continue
        up = fn.parent
        while up is not None and up.type == "parenthesized_expression":
            up = up.parent
        bound = [fn.child_by_field_name("name")]
        if up is not None and up.type in ("variable_declarator", *_ASSIGNS):
            left = up.child_by_field_name("name") or up.child_by_field_name("left")
            bound.append(left.child_by_field_name("property") or left if left else None)
        found.append((n, [b.text for b in bound if b is not None and b.text], fn))
    return found


def _is_member_value(value: Node, literal: Node, last: bytes) -> bool:
    """True when *value*, wrapped or not, is set as a member of *literal*, the object *last*."""
    node, up = value, value.parent
    while up is not None and up.type not in _NESTED:
        if up == literal:
            return True
        if up.type in ("object", "array", "statement_block", "program"):
            return False
        if up.type in _ASSIGNS and up.child_by_field_name("right") == node:
            left = up.child_by_field_name("left")
            owner = left.child_by_field_name("object") if left is not None else None
            while owner is not None and owner.type == "parenthesized_expression":
                owner = owner.named_child(0)
            if owner is not None:
                name = _prop(owner) or _static_name(owner.child_by_field_name("index"))
                if last in (name, owner.text):
                    return True
        node, up = up, up.parent
    return False


def _literal_problem(
    literal: Node,
    held: bytes,
    uses: Mapping[bytes, list[Node]],
    methods: list[tuple[Node, list[bytes], Node]],
) -> str | None:
    """Why the object *literal* may not be what the name *held* means at run time, else None.

    The proof is an allowlist: past the literal's own assignment, the file may only reach the
    object to read or set a member it names. A write, an alias, an argument (``Object.assign``)
    or a computed key could each put another function under a method's name, and so could the
    ``this`` of its methods (*methods*, from `_loose_this`), those set as members outside the
    literal included, but not of a callback inside one. An object further left in a dotted name
    (``Org`` in ``Org.Acct``) may be set up in any way before a literal at the top level; inside
    a function that name may be a local or a parameter, so it gets no such leave.
    """
    keys: list[bytes | None] = []
    for member in literal.named_children:
        if member.type == "shorthand_property_identifier":
            keys.append(_static_name(member))
        elif member.type != "comment":
            field = "name" if member.type == "method_definition" else "key"
            keys.append(_static_name(member.child_by_field_name(field)))
    if None in keys:
        return "its object literal has a computed key or a spread"
    if len(set(keys)) != len(keys):
        return "its object literal has a duplicate key"
    home, up = function_around(literal), literal.parent
    if home is not None and up is not None and up.type == "variable_declarator":
        return "its object literal is local to a function"
    statement = up.parent if up is not None else None
    while statement is not None and statement.type == "parenthesized_expression":
        statement = statement.parent
    if (
        up is not None
        and up.type == "assignment_expression"
        and (statement is None or statement.type != "expression_statement")
    ):
        return "the assignment of its object literal is also used as a value"
    *owners, last = (part.strip() for part in held.split(b"."))
    for this, names, fn in methods:
        values = [fn, *(use for name in names for use in uses.get(name, []))]
        if any(_is_member_value(value, literal, last) for value in values):
            line = this.start_point.row + 1
            return f"this at line {line} may reach or replace any of its methods"
    for part in (last, *owners):
        for use in uses.get(part, []):
            if _reads_known_member(use) or (use.parent == up and use.end_byte < literal.start_byte):
                continue
            setup = use.start_byte < literal.start_byte and function_around(use) is None
            if part == last or home is not None or not setup:
                line = use.start_point.row + 1
                return f"{part.decode()} at line {line} may replace or change its object"
    return None


def _literal_problems(nodes: list[Node]) -> dict[int, str]:
    """Why each object-literal method of `definitions` that is not proven cannot be, by node id."""
    uses, methods = _named_uses(nodes), _loose_this(nodes)
    problems: dict[int, str] = {}
    for literal in nodes:
        held = _literal_name(literal)
        if held is None:
            continue
        problem = _literal_problem(literal, held, uses, methods)
        for pair in literal.named_children:
            value = pair.child_by_field_name("value")
            if value is None or value.type != "function_expression":
                continue
            name = _static_name(pair.child_by_field_name("key")) or b""
            indexed = [u for u in uses.get(name, []) if u.type == "subscript_expression"]
            if problem is not None:
                problems[value.id] = problem
            elif indexed:
                problems[value.id] = (
                    f"line {indexed[0].start_point.row + 1} names it by a string key"
                )
    return problems


def definitions(nodes: list[Node]) -> dict[bytes, list[tuple[Node, Node]]]:
    """Each named function of the file by name: ``(function node, node naming it)`` pairs.

    A function that is a value in an object literal is named by the object and its key.
    """
    found: dict[bytes, list[tuple[Node, Node]]] = {}
    for n in nodes:
        if n.type == "function_declaration":
            ident = n.child_by_field_name("name")
            if ident is not None and ident.text is not None:
                found.setdefault(ident.text, []).append((n, ident))
        elif n.type in ("assignment_expression", "variable_declarator"):
            assign = n.type == "assignment_expression"
            left = n.child_by_field_name("left" if assign else "name")
            right = n.child_by_field_name("right" if assign else "value")
            if (
                left is not None
                and left.text is not None
                and right is not None
                and right.type == "function_expression"
            ):
                found.setdefault(left.text, []).append(
                    (right, left.child_by_field_name("property") or left)
                )
        elif n.type == "pair":
            key, value = n.child_by_field_name("key"), n.child_by_field_name("value")
            owner, last = _literal_name(n.parent), _static_name(key)
            if (
                key is not None
                and owner is not None
                and last is not None
                and value is not None
                and value.type == "function_expression"
            ):
                found.setdefault(owner + b"." + last, []).append((value, key))
    return found


def _context_sites(
    fn: Node, body: Node, inside: list[Node], shadowed: bool
) -> tuple[list[Edit], list[Unproven]]:
    """The ``Xrm.Page`` sites of function *fn* that become ``formContext``, and those that stay."""
    sites: list[Edit] = []
    problems: list[Unproven] = []
    for page in inside:
        xrm = page.child_by_field_name("object") if _prop(page) == b"Page" else None
        if xrm is None or not _is_xrm(xrm):
            continue
        use = page.parent
        member = _prop(use) if use is not None and _member_object(use) == page else None
        nested, up = False, page.parent
        while up is not None and up != fn:
            nested = nested or up.type in _NESTED
            up = up.parent
        reason = _xrm_problem(xrm, shadowed)
        if reason is None and page.start_byte < body.start_byte:
            reason = "Xrm.Page is in a parameter default: it runs before the body's formContext"
        elif reason is None and _in_optional_chain(page, xrm, use):
            reason = "an optional chain: the rewrite would drop its short-circuit"
        elif reason is None and member is None:
            reason = "Xrm.Page is used other than as a member access"
        elif reason is None and member == b"context":
            continue
        elif reason is None and nested:
            reason = "Xrm.Page is in a nested function: the context is valid only during the event"
        elif reason is None and b"\n" in (page.text or b""):
            reason = "Xrm.Page spans lines"
        if reason is not None:
            problems.append(Unproven.at(page, reason))
        else:
            sites.append(Edit(page.start_byte, page.end_byte, b"formContext"))
    return sites, problems


def _receiver_unsafe(nodes: list[Node], head: bytes) -> bool:
    """True when *head*, the receiver of a dotted helper, may mean something else at a call.

    One top-level binding is the namespace itself. A binding inside a function (a local, a
    parameter, a catch variable) shadows it there, and a second one makes the namespace
    ambiguous, so a call resolved by its text could reach another object.
    """
    count = 0
    for n in nodes:
        if n.text != head or n.type not in ("identifier", "shorthand_property_identifier_pattern"):
            continue
        up = n.parent
        if up is None:
            continue
        if up.type in _DECLARES:
            binds = up.child_by_field_name("name") == n
        elif up.type in _ASSIGNS:
            binds = up.child_by_field_name("left") == n
        elif up.type in ("arrow_function", "catch_clause"):
            binds = up.child_by_field_name("parameter") == n
        elif up.type in ("function_declaration", "generator_function_declaration"):
            binds = up.child_by_field_name("name") == n
        else:
            binds = up.type in _PATTERNS or up.type in ("formal_parameters", "required_parameter")
        if not binds:
            continue
        count += 1
        while up is not None:
            if up.type in _NESTED and up.child_by_field_name("name") != n:
                return True
            up = up.parent
    return count > 1


def _call_name(call: Node) -> tuple[bytes, Node] | None:
    """The dotted name *call* invokes and the node holding its last part, else None."""
    fn = call.child_by_field_name("function")
    if fn is None or fn.text is None:
        return None
    if fn.type == "identifier":
        return fn.text, fn
    prop = fn.child_by_field_name("property") if fn.type == "member_expression" else None
    return (fn.text, prop) if prop is not None else None


def named_owner(node: Node, defined: Mapping[int, bytes]) -> tuple[bytes | None, bool]:
    """The named function holding *node*, and whether an unnamed function sits between."""
    nested, up = False, node.parent
    while up is not None:
        if up.id in defined:
            return defined[up.id], nested
        nested = nested or up.type in _NESTED
        up = up.parent
    return None, nested


VARIABLE_TAG = "variable "


def function_tag(name: str) -> str:
    """The `Unproven.gives` of a function that keeps its signature."""
    return f"function {name}"


def outside_tag(name: str) -> str:
    """The `Unproven.waits` of a function that code or a registration outside the file names."""
    return f"outside {name}"


def variable_tag(name: str, at: int) -> str:
    """The tag of the variable *name* whose value starts at byte *at* of its script."""
    return f"{VARIABLE_TAG}{name} {at}"


def _in_function(sites: list[Unproven], name: str) -> list[Unproven]:
    """*sites* as refusals of the function *name*."""
    return [replace(u, function=name, gives=(function_tag(name),)) for u in sites]


def _thread_helpers(
    nodes: list[Node],
    table: Mapping[bytes, list[tuple[Node, Node]]],
    functions: Mapping[str, bool],
    ready: set[str],
    shadowed: bool,
    outside: frozenset[str] | None,
    unsafe: Mapping[int, str],
) -> Plan:
    """Pass ``formContext`` down the file's call graph from the rewritten handlers.

    *unsafe* is what `_literal_problems` found. *ready* names the handlers that can take a
    ``formContext``; the plan's *done* names those of them that call a threaded helper, which a
    handler with no site of its own needs.

    A helper is threaded when it (or a helper it calls) reads ``Xrm.Page`` and every use of its
    name is a direct, plain call from a rewritten handler or an already threaded helper: it
    gains a first ``formContext`` parameter and each call passes it, so a signature never
    changes without its callers. Anything else leaves the helper whole: a name bound twice or
    used other than as a call (a callback, ``.call``, a property), a call from a nested
    function, top-level code or a function nothing threads, a recursive cycle, and a name the
    rest of the inventory names (another script, a ribbon, a form registration): that is a
    caller this run cannot update. A function (or top-level site) no registered handler reaches
    counts as unreachable, a helper kept back by a name used outside the file as a boundary,
    and each is a manual-review entry.
    """
    handlers = {n.encode() for n in functions}
    live = {n.encode() for n in ready}
    defined = {fn.id: name for name, defs in table.items() for fn, _ in defs}
    accounted = {ident.id for defs in table.values() for _, ident in defs}
    calls: dict[bytes, list[tuple[Node, bytes | None, bool]]] = {}
    for n in nodes:
        named = _call_name(n) if n.type == "call_expression" else None
        if named is not None and named[0] in table:
            owner, nested = named_owner(n, defined)
            calls.setdefault(named[0], []).append((n, owner, nested))
            accounted.add(named[1].id)
    by_last: dict[bytes, list[bytes]] = {}
    for name in table:
        by_last.setdefault(name.rsplit(b".", 1)[-1], []).append(name)
    refs: dict[bytes, list[Node]] = {}
    for n in nodes:
        if n.type in _NAMES and n.text in by_last and n.id not in accounted:
            for name in by_last[n.text or b""]:
                refs.setdefault(name, []).append(n)
        elif n.type == "subscript_expression":
            index = n.child_by_field_name("index")
            if index is not None and index.type in ("string", "template_string"):
                for name in by_last.get((index.text or b"")[1:-1], []):
                    refs.setdefault(name, []).append(n)
    callees: dict[bytes | None, set[bytes]] = {}
    for callee, found in calls.items():
        for _, owner, _ in found:
            callees.setdefault(owner, set()).add(callee)

    units: dict[bytes, tuple[Node, Node, str | None, list[Edit], list[Unproven]]] = {}
    for name, defs in table.items():
        fn = defs[0][0]
        if name in handlers or named_owner(fn, defined)[0] is not None:
            continue
        params, body = fn.child_by_field_name("parameters"), fn.child_by_field_name("body")
        inside = walk(fn)
        sites, problems = _context_sites(fn, body or fn, inside, shadowed)
        reason: str | None = None
        text = name.decode()
        if len(defs) > 1:
            reason = f"{text} is defined more than once in this file"
            for extra, _ in defs[1:]:
                more, left = _context_sites(extra, extra, walk(extra), shadowed)
                if more or left:
                    problems.append(Unproven.at(extra, reason))
        elif params is None or body is None or body.type != "statement_block":
            reason = f"{text} has no block body to take the formContext"
        elif fn.type == "function_expression" and fn.child_by_field_name("name") is not None:
            reason = f"{text} is a named function expression: its inner name is not tracked"
        elif any(c.type == "async" for c in fn.children):
            reason = f"{text} is async: the caller's context is not valid after an await"
        elif any(n.type == "identifier" and n.text == b"arguments" for n in inside):
            reason = f"{text} reads arguments, whose positions formContext would shift"
        elif any(n.type in _NAMES and n.text == b"formContext" for n in inside):
            reason = f"formContext is already used in {text}"
        elif fn.id in unsafe:
            reason = f"{text} cannot be proven: {unsafe[fn.id]}"
        elif b"." in name and _receiver_unsafe(nodes, name.split(b".")[0]):
            reason = f"the receiver of {text} is bound inside a function or twice"
        units[name] = (fn, body or fn, reason, sites, problems)

    def mentioned(name: bytes) -> bool:
        return outside is None or name.rsplit(b".", 1)[-1].decode() in outside

    waits: dict[bytes, tuple[str, ...]] = {}

    def blocked(name: bytes, at: set[bytes]) -> str | None:
        """Why *name* cannot be threaded given the functions in *at* hold a formContext.

        *waits* then says which other refusal that follows from, if one.
        """
        waits.pop(name, None)
        text, reason = name.decode(), units[name][2]
        if reason is not None:
            return reason
        if mentioned(name):
            waits[name] = (outside_tag(text),)
            return f"{text} is also named outside this file: a caller or registration there stays"
        if name in refs:
            line = refs[name][0].start_point.row + 1
            return f"{text} is also referenced at line {line}, other than as a direct call"
        if name not in calls:
            return f"nothing in this file calls {text}"
        for call, owner, nested in calls[name]:
            line = call.start_point.row + 1
            args = call.child_by_field_name("arguments")
            if owner is None:
                return f"{text} is called outside any function at line {line}"
            if nested:
                return f"{text} is called from a nested function at line {line}"
            if owner == name:
                return f"{text} is recursive"
            if owner not in at:
                waits[name] = (function_tag(owner.decode()),)
                return f"{text} is called at line {line} by {owner.decode()}, which gets none"
            if args is None or args.type != "arguments":
                return f"{text} is called at line {line} other than by a plain call"
            if _in_optional_chain(call, call.child_by_field_name("function")):
                return f"an optional chain at line {line}: the rewrite would drop its short-circuit"
            caller_body = table[owner][0][0].child_by_field_name("body")
            if caller_body is not None and call.start_byte < caller_body.start_byte:
                return f"{text} is called from a parameter default at line {line}"
        return None

    threaded: set[bytes] = set()
    changed = True
    while changed:
        changed = False
        for name in sorted(units):
            if name not in threaded and blocked(name, live | threaded) is None:
                threaded.add(name)
                changed = True
    changed = True
    while changed:
        changed = False
        for name in sorted(threaded):
            if not units[name][3] and not callees.get(name, set()) & threaded:
                threaded.discard(name)
                changed = True

    reached: set[bytes] = (handlers & set(table)) | callees.get(None, set())
    queue = list(reached)
    while queue:
        for nxt in callees.get(queue.pop(), set()) - reached:
            reached.add(nxt)
            queue.append(nxt)

    edits: list[Edit] = []
    unproven: list[Unproven] = []
    unreachable = boundary = cleared = 0
    for name, (fn, _body, _, sites, problems) in sorted(units.items()):
        if name in threaded:
            params = fn.child_by_field_name("parameters")
            first = (
                params.named_children[0] if params is not None and params.named_children else None
            )
            lead = (
                first.start_byte if first is not None else (params.start_byte + 1 if params else 0)
            )
            edits.append(Edit(lead, lead, b"formContext" + (b", " if first is not None else b"")))
            edits.extend(sites)
            cleared += len(sites)
            for call, _, _ in calls[name]:
                args = call.child_by_field_name("arguments")
                if args is not None:
                    pad = b", " if args.named_child_count else b""
                    edits.append(
                        Edit(args.start_byte + 1, args.start_byte + 1, b"formContext" + pad)
                    )
            unproven.extend(_in_function(problems, name.decode()))
        elif sites or problems:
            reason = blocked(name, live | threaded) or f"{name.decode()} gets no formContext"
            if mentioned(name):
                boundary += 1
            elif name not in reached:
                unreachable += 1
                reason = f"no registered handler reaches {name.decode()}: {reason}"
            site = replace(Unproven.at(fn, reason), waits=waits.get(name, ()))
            unproven.extend(_in_function([site], name.decode()))
    for page in nodes:
        xrm = page.child_by_field_name("object") if _prop(page) == b"Page" else None
        if xrm is None or not _is_xrm(xrm) or named_owner(page, defined)[0] is not None:
            continue
        if _prop(page.parent) == b"context" and _member_object(page.parent) == page:
            continue
        if named_owner(page, defined)[1]:
            unproven.append(
                Unproven.at(
                    page, "Xrm.Page is in a function this pass does not track (not counted)"
                )
            )
            continue
        unreachable += 1
        unproven.append(
            Unproven.at(page, "Xrm.Page is outside any function: no registered handler reaches it")
        )
    used = tuple(
        sorted(
            owner.decode()
            for name in threaded
            for _, owner, _ in calls[name]
            if owner is not None and owner in live
        )
    )
    return Plan(tuple(edits), tuple(unproven), used, cleared, len(threaded), unreachable, boundary)


def _plan_handler_context(
    root: Node,
    functions: Mapping[str, bool],
    outside: frozenset[str] | None = frozenset(),
    commands: frozenset[str] = frozenset(),
) -> Plan:
    """Give each registered handler in *functions* an ``executionContext`` and a ``formContext``.

    A handler gets the parameter in first position (the platform passes the context before
    any form ``parameters``, so those keep their order behind it), a
    ``var formContext = <context>.getFormContext();`` declaration after its opening brace
    (on the same line, so no line moves), and each ``Xrm.Page.<member>`` in its own body
    becomes ``formContext.<member>``. The Learn page on the execution context says it is
    valid only during the event, so a site in a nested function or in an async handler is
    unproven. So is a function the file defines twice or refers to elsewhere (a caller would
    pass the old positions), one that reads ``arguments`` or already uses ``formContext``,
    and ``Xrm.Page.context``, which `global-context` owns. A handler is rewritten when at least one
    of its sites is, or when it calls a threaded helper.

    A ribbon command function in *commands* is rewritten the same way, except that the platform
    passes ``PrimaryControl`` (the form context itself, per the Learn page on ribbon action
    parameters) as its first argument: it gets a ``primaryControl`` parameter and
    ``var formContext = primaryControl;``. The ribbon patch adds the ``CrmParameter``, so a
    function both a handler and a command, or reading ``primaryControl``, stays whole.

    A helper the handlers and commands reach is threaded too, see `_thread_helpers`; *outside*
    holds the names the rest of the inventory mentions, None where a script could not be read.
    """
    nodes = walk(root)
    table = definitions(nodes)
    unsafe = _literal_problems(nodes)
    shadowed = any(_binds_xrm(n) for n in nodes)
    edits: list[Edit] = []
    unproven: list[Unproven] = []
    done: list[str] = []
    ready: dict[str, tuple[list[Edit], list[Edit]]] = {}
    cleared = 0
    roots = {**dict.fromkeys(commands, False), **functions}
    for name, has_parameters in sorted(roots.items()):
        command = name in commands and name not in functions
        defs = table.get(name.encode(), [])
        if not defs:
            continue
        fn = defs[0][0]
        params, body = fn.child_by_field_name("parameters"), fn.child_by_field_name("body")
        last = name.rsplit(".", 1)[-1].encode()
        inside = walk(fn)
        taken = {n.start_byte for _, n in defs}
        other = [
            n for n in nodes if n.type in _NAMES and n.text == last and n.start_byte not in taken
        ]
        first = params.named_children[0] if params is not None and params.named_children else None
        has_context = (
            not command
            and first is not None
            and first.type == "identifier"
            and _CONTEXT_PARAM.fullmatch((first.text or b"").decode()) is not None
        )
        context = (
            "primaryControl"
            if command
            else (first.text or b"").decode()
            if has_context and first is not None
            else "executionContext"
        )
        reason: str | None = None
        if name in commands and name in functions:
            reason = f"{name} is both a form handler and a ribbon command"
        elif len(defs) > 1:
            reason = f"{name} is defined more than once in this file"
        elif other:
            at = other[0].start_point.row + 1
            reason = f"{name} is also referenced at line {at}: its callers pass the old positions"
        elif fn.id in unsafe:
            reason = f"{name} cannot be proven: {unsafe[fn.id]}"
        elif params is None or body is None or body.type != "statement_block":
            reason = f"{name} has no block body to take the context"
        elif fn.type == "function_expression" and fn.child_by_field_name("name") is not None:
            reason = f"{name} is a named function expression: its inner name is not tracked"
        elif any(c.type == "async" for c in fn.children):
            reason = f"{name} is async: the context is not valid after an await"
        elif any(n.type == "identifier" and n.text == b"arguments" for n in inside):
            reason = f"{name} reads arguments, whose positions the context would shift"
        elif any(n.type in _NAMES and n.text == b"formContext" for n in inside):
            reason = f"formContext is already used in {name}"
        elif command and any(n.type in _NAMES and n.text == b"primaryControl" for n in inside):
            reason = f"primaryControl is already used in {name}"
        elif (
            not command
            and not has_context
            and any(n.type in _NAMES and n.text == b"executionContext" for n in inside)
        ):
            reason = f"executionContext is already used in {name}"
        elif has_context and has_parameters:
            reason = (
                f"{context} may be a positional parameter: {name} is registered with parameters"
            )
        if reason is not None:
            unproven.extend(_in_function([Unproven.at(fn, reason)], name))
            continue
        if params is None or body is None:
            continue
        sites, problems = _context_sites(fn, body, inside, shadowed)
        unproven.extend(_in_function(problems, name))
        own: list[Edit] = []
        if not has_context:
            lead = first.start_byte if first is not None else params.start_byte + 1
            tail = b", " if first is not None else b""
            own.append(Edit(lead, lead, context.encode() + tail))
        brace, glue = body.start_byte + 1, ""
        for stmt in body.named_children:
            if stmt.type == "comment":
                continue
            lead_string = stmt.named_children[0] if stmt.named_children else None
            if stmt.type != "expression_statement" or lead_string is None:
                break
            if lead_string.type != "string":
                break
            brace = stmt.end_byte
            glue = "" if (stmt.text or b"").endswith(b";") else ";"
        source = context if command else f"{context}.getFormContext()"
        own.append(Edit(brace, brace, f"{glue} var formContext = {source};".encode()))
        ready[name] = (sites, own)
    graph = _thread_helpers(nodes, table, roots, set(ready), shadowed, outside, unsafe)
    for name, (sites, own) in ready.items():
        if sites or name in graph.done:
            edits.extend(own + sites)
            done.append(name)
            cleared += len(sites)
    edits.extend(graph.edits)
    unproven.extend(graph.unproven)
    edits.sort(key=lambda e: (e.start, e.end))
    unproven.sort(key=lambda u: u.line)
    return Plan(
        tuple(edits),
        tuple(unproven),
        tuple(done),
        cleared + (graph.cleared or 0),
        graph.threaded,
        graph.unreachable,
        graph.boundary,
    )


register(HANDLER_TRANSFORM, Transform("javascript", (3,), _plan_handler_context, True))

ADAPTER_TRANSFORM = "form-odata-adapter"
"""The form-kind transform that lists the OData v2 adapter in a form's library list. It has no
script half: `inventory_form_libraries` plans its XML edit, so this entry only registers the id
the rule names, and no web resource type selects it."""
register(ADAPTER_TRANSFORM, Transform("javascript", (), lambda *_: Plan((), ())))

PAGE_ADAPTER_TRANSFORM = "html-odata-adapter"
"""The web-resource-kind transform that loads the OData v2 adapter in an HTML page. Like
`ADAPTER_TRANSFORM` it has no script half: `inventory_html` plans its edit."""
register(PAGE_ADAPTER_TRANSFORM, Transform("javascript", (), lambda *_: Plan((), ())))

RIBBON_ADAPTER_TRANSFORM = "ribbon-odata-adapter"
"""The ribbon_diff-kind transform that loads the OData v2 adapter ahead of a command's patched
actions. Like `ADAPTER_TRANSFORM` it has no script half: `inventory_ribbon` plans its edit."""
register(RIBBON_ADAPTER_TRANSFORM, Transform("javascript", (), lambda *_: Plan((), ())))
