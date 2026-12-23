"""Find where C# source uses a listed type, and whether it names a namespace (ADR 0034).

`type_uses` is pure: source bytes in, the (line, column) of each use of a listed type out. A
**use** is an object creation or a member access whose type resolves, through the file's own
``using`` directives, ``using`` aliases, ``using static`` or a fully qualified name, to a listed
full type name. A ``using`` alone, a comment and a string literal are not uses, and a type of the
same simple name declared in the same file (a type, a variable, a parameter, a field or a
property in scope) wins over an import. Only the syntax tree is read, so
nothing is compiled and no type is looked up in another file.

`names_namespace` asks the opposite question, whether a file can do without a namespace, so it
counts any mention in code, a ``using`` alone included.

Preprocessor conditions are not evaluated: code in every branch of an ``#if`` counts. The
branches are split here and not by the grammar, because tree-sitter-c-sharp 0.25 leaves
everything after an ``#elif`` or ``#else`` unparsed and reports no error.
"""

from __future__ import annotations

import re
from collections.abc import Collection
from dataclasses import dataclass
from itertools import pairwise
from math import inf
from typing import TYPE_CHECKING

from crm.core.code_parse import error_count, parse

if TYPE_CHECKING:
    from tree_sitter import Node

_TYPE_DECLARATIONS = frozenset(
    (
        "class_declaration",
        "struct_declaration",
        "interface_declaration",
        "enum_declaration",
        "record_declaration",
        "record_struct_declaration",
        "delegate_declaration",
    )
)
_METHOD_DECLARATIONS = frozenset(("method_declaration", "local_function_statement"))
_MEMBER_DECLARATIONS = frozenset(
    (
        "parameter",
        "variable_declarator",
        "property_declaration",
        "declaration_pattern",
        "declaration_expression",
        "catch_declaration",
        "implicit_parameter",
        "foreach_statement",
        "tuple_pattern",
        "parenthesized_variable_designation",
        "invocation_expression",
        "from_clause",
        "let_clause",
        "join_clause",
        "join_into_clause",
        "query_expression",
    )
)
_SCOPES = frozenset(
    (
        *_TYPE_DECLARATIONS,
        "block",
        "method_declaration",
        "constructor_declaration",
        "local_function_statement",
        "lambda_expression",
        "anonymous_method_expression",
        "accessor_declaration",
        "operator_declaration",
        "for_statement",
        "foreach_statement",
        "using_statement",
        "fixed_statement",
        "query_expression",
        "switch_expression_arm",
    )
)
_VALUE_PARENTS = frozenset(
    (
        "variable_declarator",
        "argument",
        "assignment_expression",
        "binary_expression",
        "conditional_access_expression",
        "conditional_expression",
        "return_statement",
        "arrow_expression_clause",
        "parenthesized_expression",
        "prefix_unary_expression",
        "postfix_unary_expression",
        "await_expression",
        "interpolation",
        "initializer_expression",
        "element_access_expression",
        "cast_expression",
    )
)

_DIRECTIVE_OR_TEXT = re.compile(
    rb"""
      ^(?:\xef\xbb\xbf)?[^\S\r\n]*\#[^\S\r\n]*(?P<directive>\w+)[^\r\n]*
    | //[^\r\n]*
    | /\*.*?\*/
    | @\$?"(?:[^"]|"")*"
    | (?P<raw>"{3,}).*?(?P=raw)
    | "(?:\\[^\r\n]|[^"\\\r\n])*"
    | '(?:\\[^\r\n]|[^'\\\r\n])+'
    """,
    re.VERBOSE | re.MULTILINE | re.DOTALL,
)
_PATTERN_PARTS = frozenset(
    ("argument_list", "argument", "tuple_expression", "identifier", "discard", "comment")
)
_NAMESPACES = frozenset(("namespace_declaration", "file_scoped_namespace_declaration"))
_CONDITIONALS = frozenset(("preproc_if", "preproc_elif", "preproc_else"))
_ERROR_ONLY = re.compile(rb"\s*#[^\S\r\n]*error\b[^\r\n]*\s*")


def _blank(source: bytearray, start: int, end: int) -> None:
    """Overwrite a range with spaces, keeping every offset and line break."""
    source[start:end] = re.sub(rb"[^\r\n]", b" ", source[start:end])


@dataclass
class _Branch:
    """One branch of a conditional: a byte range and the variants that keep it."""

    start: int
    first: int
    last: float
    end: int = 0


def _variants(source: bytes) -> list[bytes] | None:
    """Copies of *source* that together hold every conditional branch as ordinary code.

    Each copy keeps one branch of every ``#if`` and blanks the others and the directives, so a
    byte offset means the same place in all of them. Sibling conditionals advance together, the
    shorter one staying on its last branch: a ``{`` and its ``}`` that sit in the same branch of
    two of them stay paired. A branch that holds only ``#error`` has no code and gets no copy.
    None when the directives do not pair up.
    """
    text = bytearray(source)
    kept: list[_Branch] = []
    opened = [_Branch(0, 0, 0)]
    siblings: list[list[_Branch]] = []
    for match in _DIRECTIVE_OR_TEXT.finditer(source):
        word = match["directive"]
        if word not in (b"if", b"elif", b"else", b"endif"):
            continue
        _blank(text, *match.span())
        if word == b"if":
            first = opened[-1].first
            siblings.append([])
        elif not siblings:
            return None
        else:
            branch = opened.pop()
            branch.end = match.start()
            first = branch.first
            if _ERROR_ONLY.fullmatch(text, branch.start, branch.end):
                _blank(text, branch.start, branch.end)
            else:
                siblings[-1].append(branch)
                first = int(branch.last) + 1
        if word != b"endif":
            opened.append(_Branch(match.end(), first, first))
            continue
        group = siblings.pop()
        if group:
            opened[-1].last = max(opened[-1].last, group[-1].last)
            group[-1].last = inf
            kept.extend(group)
    if siblings:
        return None
    variants: list[bytes] = []
    for number in range(int(opened[0].last) + 1):
        variant = bytearray(text)
        for branch in kept:
            if not branch.first <= number <= branch.last:
                _blank(variant, branch.start, branch.end)
        variants.append(bytes(variant))
    return variants


def _is_var_pattern(node: Node) -> bool:
    """Whether the call *node* is really a ``var (a, b)`` pattern the grammar read as a call.

    Every version reads ``o is var (a, b)`` as a call of ``o is var``, and 0.25 reads
    ``case var (a, b)`` as a call of ``var``. A pattern holds only names, so any other argument
    makes it a call of a method named ``var``.
    """
    function = node.child_by_field_name("function")
    if node.type != "invocation_expression" or function is None:
        return False
    while function.children:
        if function.type == "member_access_expression":
            return False
        function = function.children[-1]
    if function.text != b"var":
        return False
    stack = [node.child_by_field_name("arguments")]
    while stack:
        part = stack.pop()
        if part is None or part.type not in _PATTERN_PARTS:
            return False
        stack.extend(part.named_children)
    return True


def _is_positional_pattern(node: Node) -> bool:
    """Whether the call *node* is really a ``Type(...)`` pattern the grammar read as a call.

    A constant pattern cannot hold a call, so a call in one, nested ones included, names a type.
    """
    parent = node.parent
    while parent is not None and parent.type in (
        "argument",
        "argument_list",
        "invocation_expression",
        "parenthesized_expression",
        "tuple_expression",
    ):
        parent = parent.parent
    return parent is not None and parent.type == "constant_pattern"


def _identifiers(node: Node | None) -> list[Node]:
    """Every identifier in the subtree of *node*."""
    if node is None:
        return []
    if node.type == "identifier":
        return [node]
    return [name for child in node.named_children for name in _identifiers(child)]


def _scope_key(node: Node) -> tuple[str, int]:
    """What identifies the scope *node* in every variant of the source."""
    return node.type, node.start_byte


def _is_value(node: Node) -> bool:
    """Whether the bare identifier *node* is read as a value, not declared, named or typed.

    A member name in an object initializer (``new X { Member = 1 }``) is named, not read.
    """
    parent = node.parent
    if parent is None or parent.type not in _VALUE_PARENTS:
        return False
    grand = parent.parent
    if (
        parent.type == "assignment_expression"
        and grand is not None
        and grand.type == "initializer_expression"
        and (left := parent.child_by_field_name("left")) is not None
        and left.id == node.id
    ):
        return False
    return not any(
        (field := parent.child_by_field_name(f)) is not None and field.id == node.id
        for f in ("name", "type")
    )


def _dotted(node: Node | None) -> str | None:
    """The dotted name *node* spells, or None when it is anything but names and dots.

    ``global::X`` is X; any other alias qualifier is not resolved.
    """
    if node is None:
        return None
    if node.type == "identifier":
        return (node.text or b"").decode()
    if node.type == "alias_qualified_name":
        qualifier, name = node.named_children[0], node.named_children[-1]
        return _dotted(name) if (qualifier.text or b"") == b"global" else None
    if node.type in ("qualified_name", "member_access_expression"):
        names = node.named_children
        left, right = _dotted(names[0]), _dotted(names[-1])
        return None if left is None or right is None else f"{left}.{right}"
    return None


class _Imports:
    """What a file's ``using`` directives and declarations make of a name.

    ``types`` holds the types this file declares: they win over an import everywhere in
    the file. ``scoped`` maps a variable or member name to the keys of the scope nodes it
    wins over an import inside. *roots* are the trees of one file's variants: a declaration
    in one conditional branch counts in all of them.
    """

    def __init__(self, roots: list[Node], listed: Collection[str]) -> None:
        self.listed = listed
        self.namespaces: list[str] = []
        self.aliases: dict[str, str] = {}
        self.static: list[str] = []
        self.types: set[str] = set()
        self.scoped: dict[str, set[tuple[str, int]]] = {}
        self.methods: set[str] = set()
        stack = list(roots)
        while stack:
            node = stack.pop()
            stack.extend(node.children)
            if node.type == "using_directive":
                self._using(node)
            elif node.type in _METHOD_DECLARATIONS:
                self._declared(node, self.methods)
            elif node.type in _TYPE_DECLARATIONS:
                self._declared(node, self.types)
            elif node.type in _MEMBER_DECLARATIONS:
                self._scoped(node)

    @staticmethod
    def _declared(node: Node, into: set[str]) -> None:
        name = node.child_by_field_name("name")
        if name is not None:
            into.add((name.text or b"").decode())

    def _scoped(self, node: Node) -> None:
        """Record the scope *node* declares its names in.

        An implicit lambda parameter is its own name; a foreach variable is its ``left`` field.
        A deconstruction binds its direct identifiers (a nested pattern is its own node), and a
        query clause binds its range variable for the whole query expression. A variable in a
        case label is scoped to its switch section, one in the section's statements is not.
        """
        names = self._bound(node)
        inner = node
        scope = node if node.type in ("foreach_statement", "query_expression") else node.parent
        while scope is not None and scope.type not in _SCOPES:
            if scope.type == "switch_section" and inner.type.endswith(("_pattern", "when_clause")):
                break
            inner, scope = scope, scope.parent
        if scope is not None:
            for name in names:
                self.scoped.setdefault((name.text or b"").decode(), set()).add(_scope_key(scope))

    @staticmethod
    def _bound(node: Node) -> list[Node]:
        """The identifier nodes the declaring *node* binds.

        A let or join binds the identifier before its ``=`` or ``in``, after any type name.
        """
        kind = node.type
        if kind == "implicit_parameter":
            return [node]
        if kind == "invocation_expression":
            arguments = node.child_by_field_name("arguments")
            return _identifiers(arguments) if _is_var_pattern(node) else []
        pairs = pairwise(node.children)
        if kind in ("tuple_pattern", "parenthesized_variable_designation", "join_into_clause"):
            return [c for c in node.children if c.type == "identifier"]
        if kind == "query_expression":
            return [c for p, c in pairs if p.type == "into" and c.type == "identifier"]
        if kind in ("let_clause", "join_clause"):
            marker = "=" if kind == "let_clause" else "in"
            return [p for p, c in pairs if c.type == marker and p.type == "identifier"][:1]
        field = node.child_by_field_name("left" if kind == "foreach_statement" else "name")
        return [] if field is None else [field]

    def _hidden(self, name: str, at: Node) -> bool:
        keys = self.scoped.get(name)
        node = at.parent
        while keys and node is not None:
            if _scope_key(node) in keys:
                return True
            node = node.parent
        return False

    def _using(self, node: Node) -> None:
        names = node.named_children
        if not names:
            return
        target = _dotted(names[-1])
        if target is None:
            return
        if any(c.type == "static" for c in node.children):
            self.static.append(target)
        elif any(c.type == "=" for c in node.children):
            alias = _dotted(names[0])
            if alias is not None:
                self.aliases[alias] = target
        else:
            self.namespaces.append(target)

    def unshadowed(self, name: str, at: Node) -> bool:
        """Whether the bare *name* may be a static member imported by ``using static``."""
        first = name.partition(".")[0]
        return not (
            first in self.types
            or first in self.aliases
            or first in self.methods
            or self._hidden(first, at)
        )

    def resolve(self, name: str, at: Node) -> str | None:
        """The listed full type name *name*, written at node *at*, stands for, or None.

        A using directive imports the types of a namespace, never its child namespaces.
        """
        first, _, rest = name.partition(".")
        if first in self.types or self._hidden(first, at):
            return None
        if first in self.aliases:
            candidates = [self.aliases[first] + (f".{rest}" if rest else "")]
        else:
            candidates = [name] + ([] if rest else [f"{ns}.{name}" for ns in self.namespaces])
        return next((c for c in candidates if c in self.listed), None)


def _declared_type(node: Node) -> Node | None:
    """The declared type a target-typed ``new(...)`` is created as, from its declaration.

    The declaration is at most two parents up: the initializer is a ``variable_declarator``,
    or an ``equals_value_clause`` inside one.
    """
    parent = node.parent
    for _ in range(2):
        if parent is None or parent.type in ("variable_declaration", "property_declaration"):
            break
        parent = parent.parent
    declared = parent.child_by_field_name("type") if parent is not None else None
    if declared is not None and declared.type == "nullable_type":
        return declared.named_children[0]
    return declared


def _position(source: bytes, node: Node) -> tuple[int, int]:
    """The 1-based (line, column) of *node*, the column in characters, not bytes."""
    start = node.start_byte
    line_start = source.rfind(b"\n", 0, start) + 1
    return node.start_point.row + 1, len(source[line_start:start].decode("utf-8")) + 1


def _trees(source: bytes) -> list[Node] | None:
    """The tree of each variant of *source*, or None when one has syntax errors."""
    variants = _variants(source)
    if variants is None:
        return None
    roots = [parse("c_sharp", variant) for variant in variants]
    return None if any(error_count(root) for root in roots) else roots


def _is_unread(node: Node) -> bool:
    """Whether *node* is a syntax error `error_count` does not see.

    An empty identifier is one: 0.25 reads ``*(Foo<T>*)(d)`` as a product with a name missing. So
    is a conditional still in a tree: `_variants` missed it, and 0.25 parses only its first branch.
    """
    return node.type in _CONDITIONALS or (node.type == "identifier" and not node.text)


def type_uses(source: bytes, listed: Collection[str]) -> dict[str, list[tuple[int, int]]] | None:
    """Each listed full type name *source* uses, with the 1-based (line, column) of every use.

    *source* must be valid UTF-8. A bare call, or a bare capitalized name read as a value (a
    static property) that no ``using`` resolves and the file does not declare, is attributed to
    every listed type imported by ``using static``: the syntax tree cannot say which type declares
    the member, so such a name can over-report (``Path.Combine`` next to ``using static
    System.IO.File``). A target-typed ``new(...)`` takes its type from the declaration it
    initializes. A name inside ``nameof(...)`` is not a use: ``nameof(File.Delete)`` never runs
    File. Returns None when the file, or any one branch of its conditionals, has syntax errors,
    since a tree recovered from them proves nothing.
    """
    roots = _trees(source)
    if roots is None:
        return None
    imports = _Imports(roots, listed)
    static_types = [s for s in imports.static if s in listed]
    found: dict[str, set[tuple[int, int]]] = {}

    def add(full: str | None, node: Node) -> None:
        if full is not None:
            found.setdefault(full, set()).add(_position(source, node))

    def add_static(name: str, node: Node) -> None:
        if name[0].isupper() and imports.unshadowed(name, node):
            for owner in static_types:
                add(owner, node)

    stack = roots[::-1]
    while stack:
        node = stack.pop()
        if _is_unread(node):
            return None
        function = node.child_by_field_name("function")
        if (
            node.type == "invocation_expression"
            and (function.text if function else b"") == b"nameof"
        ):
            continue
        if function is not None and _is_var_pattern(node):
            stack.append(function)
            continue
        stack.extend(reversed(node.children))
        if node.type == "object_creation_expression":
            kind = node.child_by_field_name("type")
            name = _dotted(kind)
            if kind is not None and name is not None:
                add(imports.resolve(name, kind), kind)
        elif node.type == "member_access_expression":
            target = node.child_by_field_name("expression")
            name = _dotted(target)
            if target is not None and name is not None:
                full = imports.resolve(name, target)
                if full is not None:
                    add(full, target)
                elif target.type == "identifier":
                    add_static(name, target)
        elif node.type == "implicit_object_creation_expression":
            declared = _declared_type(node)
            name = _dotted(declared)
            if declared is not None and name is not None:
                add(imports.resolve(name, declared), node)
        elif node.type == "identifier" and static_types and _is_value(node):
            name = (node.text or b"").decode()
            if imports.resolve(name, node) is None:
                add_static(name, node)
        elif node.type == "invocation_expression" and static_types:
            if (
                function is not None
                and function.type == "identifier"
                and not _is_positional_pattern(node)
                and imports.unshadowed((function.text or b"").decode(), function)
            ):
                for owner in static_types:
                    add(owner, function)
    return {name: sorted(sites) for name, sites in found.items()}


def names_namespace(source: bytes, namespace: str) -> bool | None:
    """Whether the C# *source* (valid UTF-8) names *namespace* or one below it in code.

    A comment or a string literal does not count. A name is read as written, or completed by a
    namespace the file is inside or by an alias, itself read by the last name of its target. What
    the name could be instead (a member or a namespace that ends alike) is not asked, so this can
    over-report. It misses a name the file does not spell: one with a ``\\u`` escape, or one
    completed by a ``global using`` alias of another file. Every branch of an ``#if`` counts.
    None when the file has syntax errors.
    """
    target = tuple(namespace.split("."))
    if not all(part.encode() in source for part in target[1:]):
        return False
    roots = _trees(source)
    if roots is None:
        return None
    nodes: list[Node] = []
    stack = roots[::-1]
    while stack:
        node = stack.pop()
        if _is_unread(node):
            return None
        nodes.append(node)
        stack.extend(reversed(node.children))
    chains = _chains(nodes)
    starts = _shortened(nodes, target)
    width = len(target)
    return any(
        chain[i : i + width] == target for chain in chains for i in range(len(chain))
    ) or any(chain[: len(start)] == start for chain in chains for start in starts)


def _name(node: Node) -> str:
    """The name the identifier *node* spells, a verbatim ``@`` left out."""
    return (node.text or b"").decode().removeprefix("@")


def _chains(nodes: Collection[Node]) -> set[tuple[str, ...]]:
    """Each run of names joined by ``.`` or ``::`` in *nodes*, a tree in source order."""
    chains: set[tuple[str, ...]] = set()
    chain: list[str] = []
    joined = False
    for node in nodes:
        if node.children or node.type == "comment":
            continue
        if node.type in (".", "::"):
            joined = True
            continue
        if not (joined and node.type == "identifier"):
            chains.add(tuple(chain))
            chain = []
        if node.type == "identifier":
            chain.append(_name(node))
        joined = False
    chains.add(tuple(chain))
    return chains


def _shortened(nodes: Collection[Node], target: tuple[str, ...]) -> set[tuple[str, ...]]:
    """The shorter names the namespaces and aliases declared in *nodes* let *target* go by."""
    found: set[tuple[str, ...]] = set()
    aliases: list[tuple[str, str]] = []
    for node in nodes:
        if node.type in _NAMESPACES:
            inside = _enclosing(node)
            found |= {target[n:] for n in range(1, len(target)) if inside[:n] == target[:n]}
        elif node.type == "using_directive" and node.child_by_field_name("name") is not None:
            names = _identifiers(node)
            aliases.append((_name(names[0]), _name(names[-1])))
    covers = {(part, n) for n, part in enumerate(target[:-1], 1)}
    grown = True
    while grown:
        new = {(alias, n) for alias, last in aliases for name, n in covers if name == last}
        grown = not new <= covers
        covers |= new
    names_of_aliases = {alias for alias, _ in aliases}
    return found | {(name, *target[n:]) for name, n in covers if name in names_of_aliases}


def _enclosing(node: Node) -> tuple[str, ...]:
    """The full name of the namespace the declaration *node* opens, in parts."""
    parts: list[str] = []
    at: Node | None = node
    while at is not None:
        if at.type in _NAMESPACES:
            parts = [_name(n) for n in _identifiers(at.child_by_field_name("name"))] + parts
        at = at.parent
    return tuple(parts)
