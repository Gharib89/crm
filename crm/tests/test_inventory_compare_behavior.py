"""`crm inventory compare-behavior`: the original and the edited script run side by side.

Every case goes through the command over fixture files and asserts on its JSON output, its exit
code and the files it wrote. The cases that run the harness skip when Node is not installed.
"""

# pyright: basic

from __future__ import annotations

import hashlib
import json
import shutil
import subprocess
import sys
from pathlib import Path

import pytest
from click.testing import CliRunner

from crm.cli import cli
from crm.tests.test_inventory_convert import _record
from crm.tests.test_inventory_convert_adapter_registration import READ, _pipeline
from crm.tests.test_inventory_convert_odata import _write

NODE = shutil.which("node")
needs_node = pytest.mark.skipif(NODE is None, reason="node is not installed")

ORIGINAL = """\
function onLoad() {
  Xrm.Page.getAttribute("name").setValue("Contoso");
}
function untouched() {
  var a = 1;
}
"""
EDITED = """\
function onLoad(executionContext) {
  var formContext = executionContext.getFormContext();
  formContext.getAttribute("name").setValue("Contoso");
}
function untouched() {
  var a = 1;
}
"""


def _run(root: Path, original: str, edited: str, *flags: str, json_mode: bool = True):
    (root / "a.js").write_bytes(original.encode())
    (root / "b.js").write_bytes(edited.encode())
    args = ["--json"] if json_mode else []
    args += ["inventory", "compare-behavior", "--original", str(root / "a.js")]
    args += ["--edited", str(root / "b.js"), "--out", str(root / "out"), *flags]
    return CliRunner().invoke(cli, args)


def _script(res) -> dict:
    (script,) = json.loads(res.stdout)["data"]["scripts"]
    return script


def _functions(res) -> dict[str, dict]:
    return {f["name"]: f for f in _script(res)["functions"]}


@needs_node
def test_a_converted_handler_reads_equal_and_one_with_no_effect_not_exercised(tmp_path):
    res = _run(tmp_path, ORIGINAL, EDITED)
    assert res.exit_code == 0, res.output
    found = _functions(res)
    assert found["onLoad"]["state"] == "equal" and found["onLoad"]["effects"] >= 1
    assert found["untouched"]["state"] == "not_exercised"
    assert found["untouched"]["effects"] == 0 and found["untouched"]["reason"]


@needs_node
def test_a_broken_edit_reads_different_with_its_first_difference_and_exits_1(tmp_path):
    original = (
        "function onLoad() {\n"
        '  Xrm.Page.getAttribute("name").setValue("Contoso");\n'
        '  Xrm.Page.getAttribute("city").setValue("Cairo");\n'
        "}\n"
    )
    res = _run(tmp_path, original, original.replace('"Cairo"', '"Giza"'))
    assert res.exit_code == 1
    body = json.loads(res.stdout)
    assert body["ok"] is False and body["data"]["counts"]["different"] == 1
    first = _functions(res)["onLoad"]["first_difference"]
    assert first["index"] == 1
    assert first["original"] == {
        "kind": "write",
        "what": "attribute city",
        "args": ["Cairo"],
    }
    assert first["edited"]["args"] == ["Giza"]


@needs_node
def test_the_table_shows_both_sides_of_a_difference_and_what_equal_means(tmp_path):
    res = _run(tmp_path, 'function f() { alert("a"); }', "function f() { }", json_mode=False)
    assert res.exit_code == 1
    text = " ".join(res.output.split())
    assert "different" in text and "no further effect" in text
    assert "not that a conversion is complete" in text


SAVE = "function f() { Xrm.Page.data.entity.save(); }"
SENDS = (
    'function f() { var r = new XMLHttpRequest(); r.open("GET", "/a", false); r.send(); return 1; }'
)


@needs_node
@pytest.mark.parametrize(
    ("original", "edited"),
    [
        (SAVE, "function f() { }"),
        ('function f() { alert("a"); }', 'function f() { alert("b"); }'),
        ("function f() { return 1; }", 'function f() { return "1"; }'),
        (SENDS, SENDS.replace("/a", "/b")),
        (SENDS, SENDS.replace("false", "true")),
        ("function f() { return 1; }", "function g() { return 1; }"),
        ("function f() { return 1; }", "function f( { return 1; }"),
        (
            "function f() { Common.log(1); }",
            "function f() { Common.log(1); Missing.log(1); }",
        ),
        (
            'function f() { var a = Xrm.Page.getAttribute("x"); if (a) { a.setValue(1); } }',
            'function f() { Xrm.Page.getAttribute("x").setValue(1); }',
        ),
        (
            'function f() { Xrm.Page.getControl("x").setDisabled(true); }',
            'function f() { Xrm.Page.getControl("y").setDisabled(true); }',
        ),
        (
            'function f() { setTimeout(function () { alert("a"); }, 5); }',
            'function f() { setTimeout(function () { alert("b"); }, 5); }',
        ),
    ],
    ids=[
        *("save", "dialog", "return", "request", "async", "gone", "syntax", "undeclared"),
        *("null-guard", "control", "callback"),
    ],
)
def test_each_kind_of_effect_is_compared(tmp_path, original, edited):
    res = _run(tmp_path, original, edited)
    assert res.exit_code == 1, res.output
    states = [f["state"] for f in _functions(res).values()]
    assert "different" in states and "equal" not in states


@needs_node
@pytest.mark.parametrize(
    ("original", "edited"),
    [
        (SAVE, "function f() { Xrm.Page.data.save(); }"),
        (
            "function f() { return Xrm.Page.context.getUserName(); }",
            "function f() { return Xrm.Utility.getGlobalContext().userSettings.userName; }",
        ),
        (
            "function f(first) { alert(first); Xrm.Page.ui.close(); }",
            "function f(executionContext, first) {\n"
            "  var formContext = executionContext.getFormContext();\n"
            "  alert(first); formContext.ui.close(); }",
        ),
        (
            "function f(id) { alert(id); Xrm.Page.ui.close(); }",
            "function f(primaryControl, id) {\n"
            "  var formContext = primaryControl; alert(id); formContext.ui.close(); }",
        ),
        (
            "function f() { alert(1); Xrm.Page.getAttribute('a').nope(); }",
            "function f(executionContext) { var formContext = executionContext.getFormContext();"
            " alert(1); formContext.getAttribute('a').nope(); }",
        ),
        (
            "function f() { try { Xrm.Page.data.nope(); } catch (e) { alert(e.message); } }",
            "function f(executionContext) { var formContext = executionContext.getFormContext();"
            " try { formContext.data.nope(); } catch (e) { alert(e.message); } }",
        ),
    ],
    ids=["save", "settings", "handler", "command", "throws", "caught"],
)
def test_the_rewrites_convert_makes_read_equal(tmp_path, original, edited):
    res = _run(tmp_path, original, edited)
    assert res.exit_code == 0, res.output
    assert _functions(res)["f"]["state"] == "equal"


def _f(body: str) -> str:
    return "function f() { " + body + " }"


FETCH = 'Xrm.WebApi.retrieveRecord("account", "1").then(function (r) { alert(1); });'
GONE = 'var c = Xrm.Page.getControl("x"); c.setVisible(false); '
PREVENT = "e.getEventArgs().preventDefault(); "
VALUE = 'var v = Xrm.Page.getAttribute("a").getValue(); '


@needs_node
@pytest.mark.parametrize(
    ("original", "edited"),
    [
        (_f('window.returnValue = "ok"; close();'), _f('window.returnValue = "no"; close();')),
        ("String.prototype.pad = function () { alert(1); };",) * 2,
        ("String.format = function () { alert(1); };",) * 2,
        ("Date.prototype.addDays = function () { alert(1); };",) * 2,
        ("Date.addDays = function () { alert(1); };",) * 2,
        ("Math.half = function () { alert(1); };",) * 2,
        ("XMLHttpRequest.prototype.go = function () { alert(1); };",) * 2,
        ("Xrm.Page.ui.go = function () { alert(1); };",) * 2,
        (_f("window.status = 1;"),) * 2,
        (_f("window.name = 1;"),) * 2,
        ("function name() { alert(1); }",) * 2,
        ("Xrm.My = { go: function () { alert(1); } };",) * 2,
        ("Xrm.Page.go = function () { alert(1); };",) * 2,
        (_f("setTimeout('go(1)', 5);"),) * 2,
        (_f("alert(1); while (true) {}"),) * 2,
        (
            "if (Xrm.Page.ui.getFormType() === 2) { g = function () { alert(1); }; }",
            "function g() { alert(1); }",
        ),
        (
            _f('for (var i = 0; i < 1000; i++) alert(i); alert("a");'),
            _f('for (var i = 0; i < 1000; i++) alert(i); alert("b");'),
        ),
        (
            _f(
                VALUE + "if (v.trim) alert(1); else if (v.length === 1) while (1) {} else alert(2);"
            ),
            _f(
                VALUE + "if (v.trim) alert(1); else if (v.length === 1) while (1) {} else alert(3);"
            ),
        ),
        ("function T() {} T.prototype.go = function () { alert(1); };",) * 2,
        ("class T { go() { alert(1); } }",) * 2,
        ("class T { static go() { alert(1); } }",) * 2,
        ("var A = { B: { C: { D: { E: { go: function () { alert(1); } } } } } };",) * 2,
        ("function close() { alert(1); }",) * 2,
        ("function f(a, b) { alert(a); }", "function f(b, a) { alert(a); }"),
        (_f(VALUE + "alert(0);"), _f(VALUE + "alert(0); if (v === 5) Xrm.Page.data.save();")),
        (_f("return new Set([1]);"),) * 2,
        (_f('Common.go(Xrm.Page.getControl("1").getGrid());'),) * 2,
        (_f("Common.go(Xrm.Page.data.entity.attributes);"), _f("Common.go(Xrm.Page.ui.controls);")),
        (_f('location.search = "?1";'),) * 2,
        (_f('alert(+document.getElementById("1").value);'),) * 2,
        (
            _f('var r = new XMLHttpRequest(); r.open("GET", "/a"); r.timeout = 1; r.send();'),
            _f('var r = new XMLHttpRequest(); r.open("GET", "/a"); r.timeout = 2; r.send();'),
        ),
        (
            "function a() {} function b() {} "
            + _f('Xrm.Page.getAttribute("x").removeOnChange(a);'),
            "function a() {} function b() {} "
            + _f('Xrm.Page.getAttribute("x").removeOnChange(b);'),
        ),
        (_f(FETCH), _f(FETCH.replace("alert(1);", "alert(1); gone.x();"))),
        (_f(FETCH), _f(FETCH.replace("alert(1)", "alert(2)"))),
        (_f('alert("1 is not a function");'),) * 2,
        ("const { a, b: [c = 0, ...d], ...e } = { a() { alert(1); }, b: [] };",) * 2,
        ("const { a: { b = function () { alert(1); } } } = { a: {} };",) * 2,
        (
            _f(
                'localStorage.setItem("x", "y"); localStorage.clear();'
                ' if (localStorage.getItem("x") === null) alert(1);'
            ),
        )
        * 2,
        (_f(GONE + "if (!c.isVisible()) alert(1);"),) * 2,
        ("function f(e) { " + PREVENT + "if (e.getEventArgs().isDefaultPrevented()) alert(1); }",)
        * 2,
        (_f("alert(0); setInterval(f, 5);"), _f("alert(0); setTimeout(f, 5);")),
        (_f("alert(0); setTimeout(g, 1);") + "function g() {}",) * 2,
        (_f("var i = setInterval(function () { clearInterval(i); alert(0); }, 5);"),)
        + (_f("var i = setInterval(function () { alert(0); }, 5);"),),
        ("function f(e) { alert(0); e.setSharedVariable('skip', 1); }",) * 2,
        (_f("alert(0); window.scrollTo(0, 1);"),) * 2,
        (_f("alert(0); window.removeEventListener('1', f);"),) * 2,
        (
            "var A = { f: function () { alert(1); } }; var B = A;",
            "var A = { f: function () { alert(1); } }; var B = { f: function () { alert(2); } };",
        ),
    ],
    ids=[
        *("dialog-result", "string-prototype", "string-static", "date-prototype", "date-static"),
        *("math", "request-prototype", "form-ui", "window-status", "window-name-value"),
        *("function-called-name", "xrm-member", "page-member"),
        *(
            "timer-code",
            "before-a-hang",
            "function-missing-in-one-input",
            "past-the-cap",
            "after-a-hang",
        ),
        *("prototype", "class", "static", "deep-namespace", "window-name", "swapped-parameters"),
        *("literal-of-the-edit", "set", "grid", "collections", "location", "element-number"),
        *("request-settings", "removed-handler", "callback-throws", "no-rejection-handler"),
        *("text-like-an-error", "destructured", "destructured-default", "storage-cleared"),
        *("hidden-control", "prevented-save", "timer-kind", "timer-delay", "timer-cleared"),
        *("shared-variable", "scroll", "listener-removed", "alias-that-splits"),
    ],
)
def test_an_effect_that_is_easy_to_miss_is_compared(tmp_path, original, edited):
    edited = edited if edited != original else original.replace("1", "2")
    res = _run(tmp_path, original, edited)
    assert res.exit_code == 1, res.output
    assert "different" in {f["state"] for f in _functions(res).values()}


@needs_node
@pytest.mark.parametrize(
    ("original", "edited"),
    [
        (_f(FETCH), _f(FETCH)),
        (_f("return { a: 1, b: 2 };"), _f("return { b: 2, a: 1 };")),
        (
            "function f(a) { alert(a); }",
            "function f(executionContext, b) { alert(b); }",
        ),
        (
            "function f(id) { alert(id); }",
            "function f(exec, id) { alert(id); }",
        ),
        (
            "function f(econtext, a) { alert(a); }",
            "function f(executionContext, b, formContext) { alert(b); }",
        ),
        (
            _f("Xrm.Page.ui.close();"),
            "var formContext; function f(executionContext) {"
            " formContext = executionContext.getFormContext(); formContext.ui.close(); }",
        ),
        (
            _f("var o = {}; try { o.a(); } catch (e) { alert(1); Common.log(e); }"),
            _f("var p = {}; try { p.a(); } catch (e) { alert(1); Common.log(e); }"),
        ),
    ],
    ids=[
        *("no-rejection-handler", "key-order", "renamed", "exec", "renamed-context"),
        *("kept-context", "engine-error-text"),
    ],
)
def test_an_edit_that_changes_no_effect_reads_equal(tmp_path, original, edited):
    res = _run(tmp_path, original, edited)
    assert res.exit_code == 0, res.output
    assert _functions(res)["f"]["state"] == "equal"


@needs_node
def test_a_namespace_with_two_names_is_found_under_both(tmp_path):
    original = "var A = { f: function () { alert(1); } }; var B = A;"
    edited = "var B = { f: function () { alert(1); } }; var A = B;"
    res = _run(tmp_path, original, edited)
    assert res.exit_code == 0, res.output
    assert {n: f["state"] for n, f in _functions(res).items()} == {"A.f": "equal", "B.f": "equal"}
    assert _script(res)["only_in_edited"] == []


@needs_node
def test_a_timer_left_from_loading_is_not_an_effect_of_a_function(tmp_path):
    source = "function poll() { alert(1); setTimeout(poll, 9); } poll(); function f() {}"
    found = _functions(_run(tmp_path, source, source))
    assert found["f"]["state"] == "not_exercised"
    assert "delayed calls" in found["poll"]["stopped"]


@needs_node
def test_a_result_that_holds_only_functions_proves_nothing(tmp_path):
    source = _f("return { go: function () { alert(1); } };")
    assert _functions(_run(tmp_path, source, source))["f"]["state"] == "not_exercised"
    beside = source.replace("return", "alert(0); return")
    (tmp_path / "beside").mkdir()
    row = _functions(_run(tmp_path / "beside", beside, beside))["f"]
    assert row["state"] == "equal" and "returned function was not called" in row["stopped"]


@needs_node
def test_a_change_in_the_scripts_own_variables_is_named_as_not_compared(tmp_path):
    source = "var S = {}; " + _f("S.on = 1; alert(0);")
    res = _run(tmp_path, source, source.replace("1", "2"))
    assert _functions(res)["f"]["state"] == "equal"
    assert "own variables is not compared" in json.loads(res.stdout)["data"]["note"]


@needs_node
def test_an_equal_function_that_stopped_in_some_input_sets_says_so(tmp_path):
    source = _f('alert(1); Xrm.Page.getAttribute("a").getValue();')
    row = _functions(_run(tmp_path, source, source))["f"]
    assert row["state"] == "equal" and "TypeError" in row["stopped"]
    assert "1 of 8 input sets" in row["stopped"]


@needs_node
def test_the_table_names_what_was_not_compared(tmp_path):
    source = _f("Common.log(1);")
    res = _run(tmp_path, source, source + " function added() {}", json_mode=False)
    text = " ".join(res.output.split())
    assert "added" in text and "only_in_edited" in text and "stubbed: Common" in text


@needs_node
def test_a_leftover_xrm_page_site_reads_equal_and_the_output_says_what_that_proves(tmp_path):
    res = _run(tmp_path, ORIGINAL, ORIGINAL)
    assert _functions(res)["onLoad"]["state"] == "equal"
    assert "leftover Xrm.Page site reads equal" in json.loads(res.stdout)["data"]["note"]


@needs_node
def test_functions_in_namespaces_and_lexical_bindings_are_found(tmp_path):
    source = (
        "var A = { B: { go: function () { alert(1); } } };\n"
        "const c = () => alert(2);\n"
        "(function () { function hidden() { alert(3); } })();\n"
    )
    res = _run(tmp_path, source, source + "function added() {}\n")
    assert set(_functions(res)) == {"A.B.go", "c"}
    assert _script(res)["only_in_edited"] == ["added"]


@needs_node
def test_a_script_reports_the_share_of_its_statements_that_ran(tmp_path):
    source = (
        "/* \u00e9\U0001f600 */\n"
        "function f() {\n  alert(1);\n}\n"
        "function g() {\n  return;\n  alert(2);\n  alert(3);\n}\n"
    )
    res = _run(tmp_path, source, source)
    assert _script(res)["share_run"] == {"original": 0.5, "edited": 0.5}
    assert len(_functions(res)) == 2


@needs_node
def test_a_function_that_never_returns_ends_the_wait_not_the_run(tmp_path):
    source = "function spin() { while (true) {} }\nfunction f() { alert(1); }\n"
    found = _functions(_run(tmp_path, source, source))
    assert found["spin"]["state"] == "not_exercised" and "finish" in found["spin"]["reason"]
    assert found["f"]["state"] == "equal"


@needs_node
def test_a_throw_alone_is_no_effect(tmp_path):
    source = 'function f() { throw new Error("no"); }'
    row = _functions(_run(tmp_path, source, source))["f"]
    assert row["state"] == "not_exercised" and "no" in row["reason"]


@needs_node
def test_an_output_folder_inside_an_es_module_project_works(tmp_path):
    (tmp_path / "package.json").write_text('{"type": "module"}', encoding="utf-8")
    assert _functions(_run(tmp_path, SAVE, SAVE))["f"]["state"] == "equal"


def test_a_harness_that_does_not_start_is_refused_with_its_error(tmp_path, monkeypatch):
    monkeypatch.setattr("crm.core.inventory_behavior.shutil.which", lambda _name: sys.executable)
    res = _run(tmp_path, SAVE, SAVE)
    assert res.exit_code == 1 and "SyntaxError" in res.output


@needs_node
def test_a_node_that_does_not_start_is_refused_with_the_reason_it_prints_first(
    tmp_path, monkeypatch
):
    monkeypatch.setenv("NODE_OPTIONS", "--require ./missing-module.js")
    res = _run(tmp_path, SAVE, SAVE)
    assert res.exit_code == 1 and "Cannot find module" in res.output


@needs_node
def test_a_timer_alone_is_no_effect(tmp_path):
    source = _f("setTimeout(function () {}, 5);")
    assert _functions(_run(tmp_path, source, source))["f"]["state"] == "not_exercised"


@needs_node
def test_a_name_another_script_defines_is_stubbed_and_named(tmp_path):
    source = "function f() { try { Common.log(1); } catch (e) { alert(e.message); } }"
    row = _functions(_run(tmp_path, source, source))["f"]
    assert row["state"] == "equal" and row["stubbed"] == ["Common"]


@needs_node
def test_an_original_that_does_not_parse_is_not_run(tmp_path):
    res = _run(tmp_path, "function f( {", "function f() {}")
    assert _script(res)["status"] == "not_run" and _script(res)["functions"] == []
    assert res.exit_code == 0 and "proves nothing" in res.stderr


@needs_node
def test_evidence_is_a_hashed_file_a_verification_result_can_cite(tmp_path):
    from crm.core.inventory_verify import (
        _evidence,  # pyright: ignore[reportPrivateUsage]
    )

    script = _script(_run(tmp_path, ORIGINAL, EDITED))
    cited = _evidence(script["evidence"], "evidence")
    path = tmp_path / "out" / cited.path
    assert hashlib.sha256(path.read_bytes()).hexdigest() == cited.sha256
    held = json.loads(path.read_text(encoding="utf-8"))
    edited = (tmp_path / "b.js").read_bytes()
    assert held["edited_sha256"] == hashlib.sha256(edited).hexdigest()
    assert held["functions"] == script["functions"] and held["note"]


def test_without_node_the_harness_is_written_and_no_function_reads_equal(tmp_path, monkeypatch):
    monkeypatch.setattr("crm.core.inventory_behavior.shutil.which", lambda _name: None)
    res = _run(tmp_path, ORIGINAL, EDITED)
    assert res.exit_code == 0, res.output
    data = json.loads(res.stdout)["data"]
    assert data["ran"] is False and data["counts"]["equal"] == 0
    assert _script(res)["status"] == "not_run" and _script(res)["functions"] == []
    assert str(tmp_path / "out" / "harness.cjs") in data["command"]
    assert "nothing was compared" in res.stderr
    assert (tmp_path / "out" / "harness.cjs").is_file()
    if NODE is None:
        return
    moved = tmp_path / "moved"
    shutil.copytree(tmp_path / "out", moved)
    done = subprocess.run([NODE, str(moved / "harness.cjs")], check=False, capture_output=True)
    assert done.returncode == 0, done.stderr
    report = json.loads((moved / "behavior.json").read_text(encoding="utf-8"))
    assert report["counts"] == {"equal": 1, "different": 0, "not_exercised": 1}


V2 = '"/XRMServices/2011/OrganizationData.svc/AccountSet"'


@pytest.mark.parametrize(
    "edited",
    ['CrmODataV2.open(r, "GET", "/a");', 'r.open("GET", "/api/data/v9.2/accounts");'],
    ids=["adapter", "by-hand"],
)
def test_a_script_with_an_odata_edit_is_not_covered_yet(tmp_path, edited):
    body = "function f() { var r = new XMLHttpRequest(); %s r.send(); }"
    res = _run(tmp_path, body % f'r.open("GET", {V2});', body % edited)
    script = _script(res)
    assert script["status"] == "not_covered" and "OData" in script["reason"]
    assert script["functions"] == []


@pytest.mark.parametrize(
    "args",
    [[], ["inv"], ["--original", "{a}"], ["inv", "--edited", "{a}"]],
    ids=["nothing", "no-convert", "no-edited", "mixed"],
)
def test_a_wrong_mix_of_inputs_is_a_usage_error(tmp_path, args):
    (tmp_path / "a.js").write_text("", encoding="utf-8")
    args = [a.format(a=tmp_path / "a.js") for a in args]
    command = ["inventory", "compare-behavior", *args, "--out", str(tmp_path / "out")]
    res = CliRunner().invoke(cli, command)
    assert res.exit_code == 2 and not (tmp_path / "out").exists()


def test_a_used_output_folder_is_refused(tmp_path):
    (tmp_path / "out").mkdir()
    (tmp_path / "out" / "keep.txt").write_text("x", encoding="utf-8")
    res = _run(tmp_path, ORIGINAL, EDITED)
    assert res.exit_code == 1 and "not empty" in json.loads(res.stdout)["error"]


PLAIN, ODATA, CRLF = "new_/a.js", "new_/odata.js", "new_/crlf.js"
CONTEXT = "function g() {\n  return Xrm.Page.context.getVersion();\n}\n"


@pytest.fixture(scope="module")
def converted(tmp_path_factory: pytest.TempPathFactory) -> dict:
    """The output of the real `assess`, `packages` and `convert` pipeline."""
    scripts = {PLAIN: CONTEXT, ODATA: READ, CRLF: CONTEXT.replace("\n", "\r\r\n")}
    run = _pipeline(tmp_path_factory.mktemp("behavior"), {}, scripts=scripts)
    assert run["res"].exit_code == 0, run["res"].output
    return run


def _compare(run: dict, out: Path, convert_out: Path | None = None):
    args = ["--json", "inventory", "compare-behavior", str(run["folder"])]
    args += ["--convert", str(convert_out or run["out"]), "--out", str(out)]
    return CliRunner().invoke(cli, args)


def _compare_by_hand(root: Path, scripts: list[tuple[str, str, str]], code: int = 3):
    """Compare the (name, original, edited) web resources of a ledger written here."""
    folder, out = root / "inv", root / "convert"
    folder.mkdir()
    out.mkdir()
    records = [_record(name, before, folder, code=code) for name, before, _ in scripts]
    _write(folder, "crm2011", records, ("web_resource",))
    entries = []
    for n, (record, (_, before, after)) in enumerate(zip(records, scripts, strict=True)):
        (out / f"{n}.txt").write_bytes(after.encode())
        entry = {"kind": "web_resource", "key": record.key, "status": "patched"}
        entry |= {"files": {"patched": f"{n}.txt"}}
        entry |= {"original_sha256": hashlib.sha256(before.encode()).hexdigest()}
        entry |= {"patched_sha256": hashlib.sha256(after.encode()).hexdigest()}
        entries.append(entry)
    manifest = hashlib.sha256((folder / "manifest.json").read_bytes()).hexdigest()
    ledger = {"schema_version": 1, "inventory": {"manifest_sha256": manifest}, "entries": entries}
    (out / "ledger.json").write_text(json.dumps(ledger), encoding="utf-8")
    return _compare({"folder": folder, "out": out}, root / "out")


@needs_node
def test_every_script_a_convert_output_patched_is_compared(converted, tmp_path):
    res = _compare(converted, tmp_path / "out")
    assert res.exit_code == 0, res.output
    scripts = {s["name"]: s for s in json.loads(res.stdout)["data"]["scripts"]}
    assert set(scripts) == {PLAIN, ODATA, CRLF}
    assert scripts[ODATA]["status"] == "not_covered"
    for name in (PLAIN, CRLF):
        assert [(f["name"], f["state"]) for f in scripts[name]["functions"]] == [("g", "equal")]


@needs_node
def test_a_script_that_did_not_run_beside_others_is_warned_about(tmp_path):
    good, bad = _f("alert(1);"), "function f( {"
    res = _compare_by_hand(tmp_path, [("new_/a.js", good, good), ("new_/b.js", bad, bad)])
    assert res.exit_code == 0 and "1 of 2 scripts did not run" in res.stderr


def test_a_changed_patched_file_is_refused(converted, tmp_path):
    copy = tmp_path / "convert"
    shutil.copytree(converted["out"], copy)
    entry = next(e for e in converted["ledger"]["entries"] if e["name"] == PLAIN)
    (copy / entry["files"]["patched"]).write_text("changed", encoding="utf-8")
    res = _compare(converted, tmp_path / "out", copy)
    assert res.exit_code == 1 and "patched_sha256" in json.loads(res.stdout)["error"]
    assert not (tmp_path / "out").exists()


def test_a_convert_output_of_another_inventory_is_refused(converted, tmp_path):
    copy = tmp_path / "convert"
    shutil.copytree(converted["out"], copy)
    ledger = json.loads((copy / "ledger.json").read_text(encoding="utf-8"))
    ledger["inventory"]["manifest_sha256"] = "0" * 64
    (copy / "ledger.json").write_text(json.dumps(ledger), encoding="utf-8")
    res = _compare(converted, tmp_path / "out", copy)
    assert res.exit_code == 1 and "another inventory" in json.loads(res.stdout)["error"]


def test_an_output_folder_inside_an_input_is_refused(converted):
    for source in (converted["folder"], converted["out"]):
        res = _compare(converted, source / "behavior")
        assert res.exit_code == 1 and "is inside" in json.loads(res.stdout)["error"]
        assert not (source / "behavior").exists()


def test_an_html_page_is_not_covered(tmp_path):
    page = "<script>Xrm.Page.context.getUserId()</script>"
    res = _compare_by_hand(tmp_path, [("new_/p.htm", page, "<script>1</script>")], code=1)
    script = _script(res)
    assert script["status"] == "not_covered" and "HTML page" in script["reason"]


@needs_node
@pytest.mark.parametrize("literal", ["894330001", "'Gold'", "false"])
def test_a_branch_on_a_literal_the_script_compares_with_is_tried(tmp_path, literal):
    source = (
        'function f() { alert("start");\n'
        f'  if (Xrm.Page.getAttribute("a").getValue() === {literal}) {{ alert("in"); }} }}'
    )
    res = _run(tmp_path, source, source.replace('"in"', '"out"'))
    assert res.exit_code == 1, res.output
    assert _functions(res)["f"]["first_difference"]["original"]["args"] == ["in"]
