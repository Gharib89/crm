"""`type_uses`: where C# source creates or accesses a listed type (#1192, ADR 0034)."""

# pyright: basic

from __future__ import annotations

import pytest

from crm.core.inventory_plugin_source import type_uses

LISTED = frozenset(
    ("System.IO.File", "System.Data.SqlClient.SqlConnection", "Microsoft.Win32.Registry")
)


def _uses(body: str, usings: str = "") -> dict[str, list[tuple[int, int]]]:
    source = f"{usings}\nclass P {{ void M() {{\n{body}\n}} }}\n"
    found = type_uses(source.encode(), LISTED)
    assert found is not None
    return found


def test_an_object_creation_through_an_imported_namespace_is_a_use() -> None:
    found = _uses('var c = new SqlConnection("x");', "using System.Data.SqlClient;")
    assert found == {"System.Data.SqlClient.SqlConnection": [(3, 13)]}


def test_a_member_access_through_an_imported_namespace_is_a_use() -> None:
    assert _uses('var t = File.ReadAllText("p");', "using System.IO;") == {
        "System.IO.File": [(3, 9)]
    }


def test_a_fully_qualified_name_needs_no_using() -> None:
    found = _uses(
        'var t = System.IO.File.Exists("p"); var c = new System.Data.SqlClient.SqlConnection();'
    )
    assert set(found) == {"System.IO.File", "System.Data.SqlClient.SqlConnection"}


def test_a_global_qualified_name_is_a_use() -> None:
    assert set(_uses('var t = global::System.IO.File.Exists("p");')) == {"System.IO.File"}


def test_a_using_imports_types_not_child_namespaces() -> None:
    assert _uses('var t = IO.File.Exists("p");', "using System;") == {}


@pytest.mark.parametrize(
    "declaration",
    ["string File;", "string File { get; set; }"],
    ids=["field", "property"],
)
def test_a_member_named_like_a_type_hides_the_import(declaration: str) -> None:
    source = f"using System.IO;\nclass P {{ {declaration} void M() {{ File.Trim(); }} }}\n"
    assert type_uses(source.encode(), LISTED) == {}


def test_a_parameter_named_like_a_type_hides_the_import_in_its_method_only() -> None:
    source = (
        "using System.IO;\nclass P { void N(string File) { File.Trim(); } "
        'void M() { File.Delete("p"); } }\n'
    )
    found = type_uses(source.encode(), LISTED) or {}
    assert [len(sites) for sites in found.values()] == [1]


def test_a_local_variable_named_like_a_type_hides_the_import() -> None:
    assert _uses('var File = "x"; File.Trim();', "using System.IO;") == {}


def test_nameof_under_using_static_is_not_a_use() -> None:
    assert _uses("var n = nameof(n);", "using static System.IO.File;") == {}


def test_a_type_alias_is_a_use() -> None:
    found = _uses('var t = IOFile.Exists("p");', "using IOFile = System.IO.File;")
    assert found == {"System.IO.File": [(3, 9)]}


def test_a_namespace_alias_is_a_use() -> None:
    found = _uses("var c = new Sql.SqlConnection();", "using Sql = System.Data.SqlClient;")
    assert set(found) == {"System.Data.SqlClient.SqlConnection"}


def test_a_bare_call_under_using_static_is_a_use_of_the_imported_type() -> None:
    found = _uses('var t = ReadAllText("p");', "using static System.IO.File;")
    assert found == {"System.IO.File": [(3, 9)]}


def test_a_bare_call_to_a_method_the_file_declares_is_not_a_use() -> None:
    source = (
        "using static System.IO.File;\n"
        'class P { void ReadAllText(string p) {} void M() { ReadAllText("p"); } }\n'
    )
    assert type_uses(source.encode(), LISTED) == {}


def test_a_nested_member_access_reports_the_type_once() -> None:
    found = _uses('var k = Registry.CurrentUser.OpenSubKey("k");', "using Microsoft.Win32;")
    assert found == {"Microsoft.Win32.Registry": [(3, 9)]}


@pytest.mark.parametrize(
    "source",
    [
        "using System.IO;\nclass P { }\n",
        "using System.IO;\nclass P { void M() { /* File.Delete(p); new SqlConnection(); */ } }\n",
        "using System.IO;\n"
        'class P { string s = "File.Delete(p)"; string t = @"new SqlConnection()"; }\n',
        "using System.IO;\nclass File { public static void Delete(string p) {} }\n"
        'class P { void M() { File.Delete("p"); } }\n',
        "using System.IO;\n"
        'class P { void M() { var m = new MemoryStream(); Path.Combine("a", "b"); } }\n',
        'class P { void M() { File.Delete("p"); } }\n',
    ],
    ids=["unused-using", "comment", "string", "local-class", "unlisted-types", "no-using"],
)
def test_what_is_not_a_use_is_not_reported(source: str) -> None:
    assert type_uses(source.encode(), LISTED) == {}


def test_a_class_declared_locally_beats_the_import_but_not_a_qualified_name() -> None:
    source = (
        "using System.IO;\nclass File { public static void Delete(string p) {} }\n"
        'class P { void M() { File.Delete("p"); System.IO.File.Delete("p"); } }\n'
    )
    assert type_uses(source.encode(), LISTED) == {"System.IO.File": [(3, 40)]}


def test_a_syntax_error_is_none() -> None:
    assert type_uses(b"using System.IO;\nclass P { void M( { File.Delete(p); }\n", LISTED) is None


def test_the_column_counts_characters_not_bytes() -> None:
    source = 'using System.IO;\nclass P { void M() { var s = "é€"; File.Delete(s); } }\n'
    assert type_uses(source.encode(), LISTED) == {"System.IO.File": [(2, 36)]}


def test_a_member_of_one_class_does_not_hide_the_type_in_another() -> None:
    source = (
        'using System.IO;\nclass A { string File; }\nclass B { void M() { File.Delete("p"); } }\n'
    )
    assert set(type_uses(source.encode(), LISTED) or {}) == {"System.IO.File"}


def test_a_local_variable_hides_the_type_only_in_its_block() -> None:
    source = (
        "using System.IO;\n"
        'class P { void M() { { var File = "x"; File.Trim(); } File.Delete("p"); } }\n'
    )
    assert type_uses(source.encode(), LISTED) == {"System.IO.File": [(2, 55)]}


def test_nameof_of_a_type_member_is_not_a_use() -> None:
    assert _uses("var n = nameof(File.Delete);", "using System.IO;") == {}


def test_a_using_statement_variable_hides_the_type_only_in_its_statement() -> None:
    body = 'using (var File = new MemoryStream()) { File.Dispose(); } File.Delete("p");'
    assert _uses(body, "using System.IO;") == {"System.IO.File": [(3, 59)]}


def test_a_bare_static_member_under_using_static_is_a_use() -> None:
    found = _uses('var k = LocalMachine.OpenSubKey("k");', "using static Microsoft.Win32.Registry;")
    assert found == {"Microsoft.Win32.Registry": [(3, 9)]}


def test_every_listed_using_static_type_is_credited() -> None:
    usings = "using static System.IO.File;\nusing static Microsoft.Win32.Registry;"
    found = _uses('var t = ReadAllText("p");', usings)
    assert set(found) == {"System.IO.File", "Microsoft.Win32.Registry"}


@pytest.mark.parametrize(
    "body",
    ['SqlConnection c = new("x");', "System.Data.SqlClient.SqlConnection c = new();"],
    ids=["simple", "qualified"],
)
def test_a_target_typed_new_takes_its_type_from_the_declaration(body: str) -> None:
    found = _uses(body, "using System.Data.SqlClient;")
    assert set(found) == {"System.Data.SqlClient.SqlConnection"}


def test_a_target_typed_new_of_an_unlisted_type_is_not_a_use() -> None:
    assert _uses("MemoryStream m = new();", "using System.IO;") == {}


@pytest.mark.parametrize(
    "body",
    [
        "if (o is int Foo) { Foo.ToString(); }",
        'int.TryParse("1", out var Foo); Foo.ToString();',
        "try { } catch (System.Exception Foo) { Foo.ToString(); }",
        "foreach (var Foo in o) { Foo.ToString(); }",
        "Func<int, int> f = Foo => Foo.GetHashCode();",
    ],
    ids=["pattern", "out-var", "catch", "foreach", "lambda"],
)
def test_a_binding_named_like_a_name_under_using_static_is_not_a_use(body: str) -> None:
    source = f"using static System.IO.File;\nclass P {{ void M(object o) {{ {body} }} }}\n"
    assert type_uses(source.encode(), LISTED) == {}


def test_a_nullable_target_typed_new_is_a_use() -> None:
    assert set(_uses('SqlConnection? c = new("x");', "using System.Data.SqlClient;")) == {
        "System.Data.SqlClient.SqlConnection"
    }


STATIC_REGISTRY = "using static Microsoft.Win32.Registry;"


def test_a_bare_static_property_read_as_a_value_is_a_use() -> None:
    found = _uses("var k = CurrentUser;", STATIC_REGISTRY)
    assert found == {"Microsoft.Win32.Registry": [(3, 9)]}


@pytest.mark.parametrize(
    "body",
    [
        "Use(CurrentUser);",
        "k = CurrentUser;",
        "return CurrentUser;",
        'var s = $"{CurrentUser}";',
        "CurrentUser?.Flush();",
    ],
    ids=["argument", "assignment", "return", "interpolation", "null-conditional"],
)
def test_a_bare_static_property_in_each_value_position_is_a_use(body: str) -> None:
    assert set(_uses(body, STATIC_REGISTRY)) == {"Microsoft.Win32.Registry"}


@pytest.mark.parametrize(
    "body",
    [
        "var CurrentUser = 1; var k = CurrentUser;",
        "var k = x.CurrentUser;",
        "var k = x.Use(arg: 1, CurrentUser: 2);",
        "CurrentUser k = null;",
        "int CurrentUser = 0;",
        "var k = (CurrentUser)o;",
        "var k = new Foo { CurrentUser = 1 };",
    ],
    ids=[
        "local",
        "member-name",
        "named-argument",
        "type-position",
        "declaration",
        "cast-type",
        "initializer-member",
    ],
)
def test_a_name_that_is_not_a_bare_value_is_not_a_use(body: str) -> None:
    source = f"{STATIC_REGISTRY}\nclass P {{ void M(object o, object x) {{ {body} }} }}\n"
    assert type_uses(source.encode(), LISTED) == {}


@pytest.mark.parametrize(
    "member",
    ["object CurrentUser;", "object CurrentUser { get; }", "class CurrentUser { }"],
    ids=["field", "property", "type"],
)
def test_a_member_or_type_named_like_the_property_is_not_a_use(member: str) -> None:
    source = f"{STATIC_REGISTRY}\nclass P {{ {member} object M() => CurrentUser; }}\n"
    assert type_uses(source.encode(), LISTED) == {}


def test_a_parameter_named_like_the_property_is_not_a_use() -> None:
    source = f"{STATIC_REGISTRY}\nclass P {{ object M(object CurrentUser) => CurrentUser; }}\n"
    assert type_uses(source.encode(), LISTED) == {}


@pytest.mark.parametrize(
    "body",
    [
        "var (File, x) = t; File.ToString();",
        "var (a, (File, b)) = t; File.ToString();",
        "foreach (var (File, x) in ts) { File.ToString(); }",
        "var q = from File in fs select File.ToString();",
        "var q = from f in fs let File = f select File.ToString();",
        "var q = from f in fs join File in gs on f equals File select File.ToString();",
        "var q = from f in fs join g in gs on f equals g into File select File.Count();",
        "var q = from f in fs group f by f into File select File.Key;",
    ],
)
def test_a_deconstructed_or_query_variable_named_like_a_type_hides_the_import(body: str) -> None:
    assert _uses(body, "using System.IO;") == {}


@pytest.mark.parametrize(
    "binding",
    [
        "{ var (File, x) = t; File.ToString(); }",
        "foreach (var (File, x) in ts) { File.ToString(); }",
        "var q = from File in fs select File.ToString();",
    ],
)
def test_a_deconstructed_or_query_variable_hides_the_type_only_in_its_scope(binding: str) -> None:
    found = _uses(f'{binding} File.ReadAllText("p");', "using System.IO;")
    assert [len(sites) for sites in found.values()] == [1]
    assert set(found) == {"System.IO.File"}


@pytest.mark.parametrize(
    ("body", "sites"),
    [
        ("#if A\nX();\n#else\nFile.Delete(p);\n#endif", [(6, 1)]),
        ("#if A\nX();\n#elif B\n  File.Delete(p);\n#endif", [(6, 3)]),
        ("#if A\nX();\n#elif B\nY();\n#else\nvar é = 1; File.Delete(p);\n#endif", [(8, 12)]),
        (
            "#if A\nFile.Delete(p);\n#else\nFile.Delete(p);\n#endif\nFile.Delete(p);",
            [(4, 1), (6, 1), (8, 1)],
        ),
        ("#if A\nX();\n#else\n#if B\nY();\n#else\nFile.Delete(p);\n#endif\n#endif", [(9, 1)]),
        (
            "#if A\n#if B\nY();\n#elif C\nFile.Delete(p);\n#endif\n#else\nFile.Delete(p);\n#endif",
            [(7, 1), (10, 1)],
        ),
        ("# if A // else\r\nX();\r\n # else // no\r\nFile.Delete(p);\r\n#endif // A", [(6, 1)]),
        ("#if A\nif (x) {\n#else\nif (File.Exists(p)) {\n#endif\nX(); }", [(6, 5)]),
        ("#if false\nFile.Delete(p);\n#endif", [(4, 1)]),
    ],
    ids=[
        "else",
        "elif",
        "else-after-elif",
        "every-branch",
        "nested-in-else",
        "nested-in-if",
        "spacing-comments-crlf",
        "split-block",
        "if-false",
    ],
)
def test_a_use_in_any_conditional_branch_is_reported_where_it_is(
    body: str, sites: list[tuple[int, int]]
) -> None:
    assert _uses(body, "using System.IO;") == {"System.IO.File": sites}


def test_a_use_in_a_member_level_else_branch_is_reported() -> None:
    source = (
        "using System.IO;\nclass P {\n#if A\nvoid M() { }\n#else\n"
        "void M(string p) { File.Delete(p); }\n#endif\n}\n"
    )
    assert type_uses(source.encode(), LISTED) == {"System.IO.File": [(6, 20)]}


def test_a_byte_order_mark_before_the_first_directive_is_read() -> None:
    source = (
        "\ufeff#if A\nusing System;\n#else\nusing System.IO;\n#endif\n"
        "class P { void M() { File.Delete(p); } }\n"
    )
    assert type_uses(source.encode(), LISTED) == {"System.IO.File": [(6, 22)]}


def test_a_using_in_an_else_branch_imports_for_the_whole_file() -> None:
    source = (
        "#if A\nusing System;\n#else\nusing System.IO;\n#endif\n"
        "class P { void M() {\n#if A\nFile.Delete(p);\n#endif\n} }\n"
    )
    assert type_uses(source.encode(), LISTED) == {"System.IO.File": [(8, 1)]}


@pytest.mark.parametrize(
    "source",
    [
        "using System.IO;\nclass P { void M() {\n"
        "#if A\nFile.Trim();\n#else\nvar File = s;\n#endif\nFile.Trim(); } }\n",
        "using System.IO;\n#if A\nclass P { void M() { File.Trim(); } }\n"
        "#else\nclass File { }\n#endif\n",
        "using static System.IO.File;\nclass P {\n#if A\nvoid M() { Trim(); }\n"
        "#else\nvoid Trim() { }\n#endif\n}\n",
    ],
    ids=["local", "type", "method"],
)
def test_a_declaration_in_one_branch_hides_the_import_in_the_others(source: str) -> None:
    assert type_uses(source.encode(), LISTED) == {}


def test_a_local_in_a_branch_block_hides_the_type_only_in_that_block() -> None:
    body = "#if A\nX();\n#else\n{ var File = s; File.Trim(); }\n#endif\nFile.Delete(p);"
    assert _uses(body, "using System.IO;") == {"System.IO.File": [(8, 1)]}


@pytest.mark.parametrize(
    "body",
    [
        "#if A\nX();\n#else\nvar = = (;\n#endif",
        "#if A\nX();\n#elif B\nvar = = (;\n#else\nY();\n#endif",
        "#if A\nX();\n#else\nFile.Delete(p);",
        "X();\n#else\nFile.Delete(p);\n#endif",
        "#if A\nX();\n#else\n#if B\nvar = = (;\n#endif\n#endif",
    ],
    ids=["else", "elif", "no-endif", "no-if", "nested"],
)
def test_a_branch_that_cannot_be_read_is_none(body: str) -> None:
    source = f"using System.IO;\nclass P {{ void M() {{\n{body}\n}} }}\n"
    assert type_uses(source.encode(), LISTED) is None


@pytest.mark.parametrize(
    "body",
    [
        "var a =\n#if A\nX();\n#elif B\nFile.Open(p);\n#else\n#error Unknown\n#endif",
        "var a =\n#if A\n# error No // A\n#elif B\nFile.Open(p);\n#else\nX();\n#endif",
        "#if A\n#error No\n#endif\n\nFile.Open(p);",
        "var a =\n#if A\nFile.Open(p);\n#else\n#\ferror No\n#endif",
        "#if A\n#if B\n#error No\n#endif\n#endif\nFile.Open(p);",
    ],
    ids=["last", "first", "only", "form-feed", "nested"],
)
def test_a_branch_that_only_raises_an_error_is_skipped(body: str) -> None:
    line = 2 + body[: body.index("File")].count("\n") + 1
    assert _uses(body, "using System.IO;") == {"System.IO.File": [(line, 1)]}


def test_a_pragma_on_an_unterminated_last_line_is_not_a_syntax_error() -> None:
    source = (
        "using System.IO;\nclass P { void M() { File.Delete(p); } }\n#pragma warning restore 618"
    )
    assert type_uses(source.encode(), LISTED) == {"System.IO.File": [(2, 22)]}


@pytest.mark.parametrize(
    "text",
    [
        '@"\n#else\n"',
        '$@"\n#else\n"',
        '@$"\n#endif\n"',
        '"""\n#else\n"""',
        '/*\n#else\n*/ ""',
        '"/*" + \'"\' + "\\"" + @"\\"',
        '"" // /* "\n',
    ],
)
def test_a_directive_inside_a_string_or_comment_is_text(text: str) -> None:
    body = f"#if A\nvar s = {text};\n#else\nFile.Delete(p);\n#endif"
    line = 6 + text.count("\n")
    assert _uses(body, "using System.IO;") == {"System.IO.File": [(line, 1)]}


VAR_PATTERNS = pytest.mark.parametrize(
    "body",
    [
        "var (File, x) = t; File.ToString();",
        "for (var (File, x) = t;;) { File.ToString(); }",
        "foreach (var (File, x) in ts) { File.ToString(); }",
        "var (a, (b, File)) = t; File.ToString();",
        "switch (o) { case var (File, x): File.ToString(); break; }",
        "switch (o) { case var (a, (b, File)) when File.Ok: File.ToString(); break; }",
        "var z = o switch { var (File, x) => File.ToString(), _ => null };",
        "if (o is var (File, x)) { File.ToString(); }",
        "if (o is not var (a, (b, File))) { return; } File.ToString();",
        "if (q && o is var (File, x) && File.Ok) { }",
        "if (o is { Q: var (File, x) }) { File.ToString(); }",
        "(var (a, File), int c) = t; File.ToString();",
    ],
    ids=[
        "local",
        "for",
        "foreach",
        "nested",
        "case",
        "case-nested-when",
        "arm",
        "is",
        "is-not",
        "is-and",
        "property",
        "tuple",
    ],
)


@VAR_PATTERNS
@pytest.mark.parametrize("using", ["using System.IO;", "using static System.IO.File;"])
def test_a_var_pattern_hides_the_import_and_is_not_a_use(body: str, using: str) -> None:
    source = f"{using}\nclass P {{ void M(object o, object t) {{ {body} }} }}\n"
    assert type_uses(source.encode(), LISTED) == {}


@pytest.mark.parametrize(
    "body",
    [
        "switch (o) { case var (File, x): File.ToString(); break; default: File.Delete(p); }",
        "var z = o switch { var (File, x) => File.ToString(), _ => File.ReadAllText(p) };",
        "{ if (o is var (File, x)) { File.ToString(); } } File.Delete(p);",
    ],
    ids=["case", "arm", "is"],
)
def test_a_var_pattern_hides_the_type_only_in_its_scope(body: str) -> None:
    found = _uses(body, "using System.IO;")
    assert [len(sites) for sites in found.values()] == [1]


def test_the_subject_of_a_var_pattern_is_still_read() -> None:
    found = _uses("if (File.Open(p) is var (a, b)) { }", "using System.IO;")
    assert found == {"System.IO.File": [(3, 5)]}


def test_a_pointer_cast_of_a_generic_type_does_not_raise() -> None:
    """The grammars disagree on this one: 0.23.0 and 0.25.0 misread it, 0.24.0 does not."""
    source = "using static System.IO.File;\nclass P { void M() { *(Foo<T>*)(d) = s; } }\n"
    assert type_uses(source.encode(), LISTED) in (None, {})


@pytest.mark.parametrize(
    ("body", "sites"),
    [
        (
            "#if A\nif (x) {\n#else\nX();\n#endif\nFile.Delete(p);\n#if A\n}\n#else\nY();\n#endif",
            [(8, 1)],
        ),
        (
            "#if A\nif (x) {\n#elif B\nif (y) {\n#else\n{\n#endif\nFile.Delete(p);\n"
            "#if A\n}\n#else\n}\n#endif",
            [(10, 1)],
        ),
    ],
    ids=["same-width", "shorter-second"],
)
def test_conditionals_that_split_a_block_stay_paired(
    body: str, sites: list[tuple[int, int]]
) -> None:
    assert _uses(body, "using System.IO;") == {"System.IO.File": sites}


@pytest.mark.parametrize(
    "opener",
    ['var a = "/*";', "X(); // /*", """var q = '"'; var a = "/*";"""],
    ids=["string", "line-comment", "char"],
)
def test_a_comment_opener_inside_text_hides_no_directive(opener: str) -> None:
    body = f'{opener}\n#if A\nX();\n#else\nFile.Delete(p);\n#endif\nvar b = "*/";'
    assert _uses(body, "using System.IO;") == {"System.IO.File": [(7, 1)]}


@pytest.mark.parametrize("indent", ["\f", "\v", "\t "], ids=["form-feed", "vertical-tab", "tab"])
def test_a_directive_may_follow_any_ascii_blank(indent: str) -> None:
    body = f"{indent}#{indent}if A\nX();\n{indent}#{indent}else\nFile.Delete(p);\n{indent}#endif"
    assert _uses(body, "using System.IO;") == {"System.IO.File": [(6, 1)]}


@pytest.mark.parametrize(
    "body",
    [
        "\u00a0#if A\nX();\n\u00a0#else\nFile.Delete(p);\n\u00a0#endif",
        "Y();\r#if A\rX();\r#else\rFile.Delete(p);\r#endif\r",
        'var a = $"{Get("/*")}";\n#if A\nX();\n#else\nFile.Delete(p);\n#endif\nvar b = "*/";',
    ],
    ids=["no-break-space", "bare-cr", "nested-quote"],
)
def test_a_conditional_the_scan_cannot_split_is_never_read_as_clean(body: str) -> None:
    source = f"using System.IO;\nclass P {{ void M() {{\n{body}\n}} }}\n"
    assert type_uses(source.encode(), LISTED) != {}


def test_a_pattern_in_a_when_clause_hides_the_type_only_in_its_section() -> None:
    body = (
        "switch (o) { case int n when q is var (File, x): File.ToString(); break;\n"
        "default: File.Delete(p); break; }"
    )
    assert _uses(body, "using System.IO;") == {"System.IO.File": [(4, 10)]}


def test_a_local_in_a_switch_section_hides_the_type_in_the_other_sections() -> None:
    body = "switch (o) { case 1: var (File, x) = t; break; case 2: File.ToString(); break; }"
    assert _uses(body, "using System.IO;") == {}


@pytest.mark.parametrize(
    "body",
    ["x.var(\nFile.Open(p));", "var(\nFile.Open(p));", "var a = var(1,\nFile.Open(p));"],
    ids=["member", "bare", "value"],
)
def test_the_arguments_of_a_method_named_var_are_read_and_bind_nothing(body: str) -> None:
    found = _uses(f"{body}\nFile.Delete(p);", "using System.IO;")
    assert found == {"System.IO.File": [(4, 1), (5, 1)]}


@pytest.mark.parametrize(
    "pattern", ["Pt(var (a, b), 1)", "Pt(Qt(var (a, b)), 1)", "Pt((Qt(var (a, b)), 3), 2)"]
)
def test_the_type_of_a_positional_pattern_is_not_a_call(pattern: str) -> None:
    body = f"switch (o) {{ case {pattern}: break; }}"
    assert _uses(body, "using static System.IO.File;") == {}
