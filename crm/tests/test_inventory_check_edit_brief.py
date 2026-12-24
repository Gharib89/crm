"""`crm inventory check-edit --brief`: a finished edit judged against its review brief.

Every test goes through the CLI: the file the edit started from, the edited file, a brief and
(where a check needs one) a target inventory in, the envelope and the exit code out.
"""

# pyright: basic

from __future__ import annotations

import hashlib
import json
import shutil
from pathlib import Path

import pytest
from click.testing import CliRunner

from crm.cli import cli
from crm.tests.test_inventory_briefs import ODATA_RULE, _briefs, _site
from crm.tests.test_inventory_briefs import org as org
from crm.tests.test_inventory_check_edit import KINDS, RELATIONS, TABLES
from crm.tests.test_inventory_convert_odata import _target_records, _write

needs_node = pytest.mark.skipif(shutil.which("node") is None, reason="node is not installed")
PAGE_RULE = "web-resource-xrm-page"
CHECKS = [
    "parses",
    "finding_gone",
    "no_new_finding",
    "in_range",
    "no_dropped_code",
    "web_api_names",
    "same_behavior",
]
ORIGINAL = """\
function onLoad() {
  Xrm.Page.getAttribute("name").setValue("Contoso");
  Xrm.Page.getAttribute("city").setValue("Cairo");
}
function other() {
  alert("other");
}
"""
EDITED = """\
function onLoad(executionContext) {
  var formContext = executionContext.getFormContext();
  formContext.getAttribute("name").setValue("Contoso");
  formContext.getAttribute("city").setValue("Cairo");
}
function other() {
  alert("other");
}
"""


def _location(text: str, **more) -> dict:
    sha = hashlib.sha256(text.encode()).hexdigest()
    return {"in": "convert", "path": "pkg/a.patched.js", "sha256": sha, **more}


def _made_site(original: str, function: str, name: str, statement: str, n: int = 1, **more) -> dict:
    """The site of *statement* in *function*, each a text *original* holds once."""
    start = original.count("\n", 0, original.index(function)) + 1
    lines = {"start_line": start, "end_line": start + function.count("\n")}
    return {
        "id": f"mr-{n:012}",
        "kind": "web_resource",
        "key": "a",
        "name": "new_/a.js",
        "rule": PAGE_RULE,
        "file": "web_resources/a.js",
        "line": original.count("\n", 0, original.index(statement)) + 1,
        "reason": "made up",
        "snippet": statement,
        "edit_file": _location(original),
        "statement": statement,
        "function": {"name": name, "parameters": [], **lines, "text": function},
        "range": {**_location(original), **lines},
        "intended_change": None,
        "caused": [],
        **more,
    }


ON_LOAD = ORIGINAL[: ORIGINAL.index("}") + 1]
NAME_CALL = 'Xrm.Page.getAttribute("name").setValue("Contoso");'
CITY_CALL = 'Xrm.Page.getAttribute("city").setValue("Cairo");'


def _on_load_sites(**more) -> list[dict]:
    calls = (NAME_CALL, CITY_CALL)
    return [
        _made_site(ORIGINAL, ON_LOAD, "onLoad", call, n, **more) for n, call in enumerate(calls, 1)
    ]


class Judge:
    def __init__(self, root: Path) -> None:
        self.root = root

    def brief(self, sites: list[dict], name: str = "brief.json") -> Path:
        path = self.root / name
        body = {"schema_version": 1, "id": "shape-000000000000", "sites": sites}
        path.write_text(json.dumps(body), encoding="utf-8")
        return path

    def run(self, original: str, edited: str, sites: list[dict], *flags: str, json_mode=True):
        (self.root / "original.js").write_bytes(original.encode())
        (self.root / "edited.js").write_bytes(edited.encode())
        args = ["--json"] if json_mode else []
        args += ["inventory", "check-edit", str(self.root / "edited.js")]
        args += ["--original", str(self.root / "original.js")]
        return CliRunner().invoke(cli, [*args, "--brief", str(self.brief(sites)), *flags])

    def target(self) -> str:
        _write(self.root / "target", "cloud", TABLES + RELATIONS, KINDS, None)
        return str(self.root / "target")


@pytest.fixture
def judge(tmp_path: Path) -> Judge:
    return Judge(tmp_path)


def _checks(res) -> dict[str, dict]:
    return {c["check"]: c for c in json.loads(res.stdout)["data"]["checks"]}


def _statuses(res) -> dict[str, str]:
    return {name: c["status"] for name, c in _checks(res).items()}


@needs_node
def test_a_good_edit_passes_every_check(judge):
    api = '  fetch("/api/data/v9.2/accounts?$select=name");\n}\nfunction other'
    original = ORIGINAL.replace("}\nfunction other", api, 1)
    edited = EDITED.replace("}\nfunction other", api, 1)
    function = original[: original.index("}\nfunction other") + 1]
    sites = [_made_site(original, function, "onLoad", c, n) for n, c in enumerate(
        (NAME_CALL, CITY_CALL), 1)]  # fmt: skip
    res = judge.run(original, edited, sites, "--target-inventory", judge.target())
    assert res.exit_code == 0, res.output
    assert _statuses(res) == dict.fromkeys(CHECKS, "pass")
    data = json.loads(res.stdout)["data"]
    assert (data["result"], data["not_run"]) == ("pass", [])
    assert "not `complete`" in data["note"] and "score" not in data


def test_an_edit_that_deletes_the_legacy_call_fails(judge):
    edited = ORIGINAL.replace(f"  {NAME_CALL}\n", "").replace(
        CITY_CALL, 'formContext.getAttribute("city").setValue("Cairo");'
    )
    edited = edited.replace(
        "onLoad() {", "onLoad(ctx) {\n  var formContext = ctx.getFormContext();"
    )
    res = judge.run(ORIGINAL, edited, _on_load_sites(), "--no-run")
    assert res.exit_code == 1
    assert _statuses(res)["finding_gone"] == "pass"
    dropped = _checks(res)["no_dropped_code"]
    assert dropped["status"] == "fail"
    assert dropped["failures"][0]["line"] == 2 and dropped["failures"][0]["in"] == "original"
    assert "name" in dropped["failures"][0]["reason"]


def _failures(res, check: str) -> list[tuple]:
    return [(f["in"], f["line"]) for f in _checks(res)[check]["failures"]]


def _one(original: str, edited: str) -> tuple[str, str, list[dict]]:
    """An *original* whose one function is the brief's, its site the first line of the body."""
    end = original.index("\n}\n") + 2
    name = original.split("(")[0].removeprefix("function ")
    statement = original.split("\n")[1].strip()
    return original, edited, [_made_site(original, original[:end], name, statement)]


ONE = f"function go() {{\n  {NAME_CALL}\n}}\n"


def _go(body: str) -> tuple[str, str, list[dict]]:
    return _one(ONE, f"function go(formContext) {{\n{body}}}\n")


def test_a_file_that_does_not_parse_fails_and_stops_the_checks_that_read_code(judge):
    res = judge.run(ORIGINAL, EDITED.replace('"Cairo");', '"Cairo";'), _on_load_sites())
    assert res.exit_code == 1
    assert _statuses(res) == {
        **dict.fromkeys(CHECKS, "not_run"),
        "parses": "fail",
        "in_range": "pass",
    }
    assert _failures(res, "parses") == [("edited", 4)]
    assert "does not parse" in _checks(res)["finding_gone"]["reasons"][0]
    assert "parses: line 4" in json.loads(res.stdout)["error"]


def test_an_unchanged_file_still_has_the_finding(judge):
    res = judge.run(ORIGINAL, ORIGINAL, _on_load_sites(), "--no-run")
    assert res.exit_code == 1
    assert _failures(res, "finding_gone") == [("edited", 2), ("edited", 3)]


def test_a_site_reads_alone_when_it_is_named(judge):
    half = EDITED.replace('formContext.getAttribute("city")', 'Xrm.Page.getAttribute("city")')
    sites = _on_load_sites()
    res = judge.run(ORIGINAL, half, sites, "--no-run")
    assert _failures(res, "finding_gone") == [("edited", 4)]
    res = judge.run(ORIGINAL, half, sites, "--no-run", "--site", sites[0]["id"])
    assert (res.exit_code, _statuses(res)["finding_gone"]) == (0, "pass")
    res = judge.run(ORIGINAL, half, sites, "--no-run", "--site", sites[1]["id"])
    assert _statuses(res)["finding_gone"] == "fail"


def test_fixing_another_site_does_not_settle_the_named_one(judge):
    half = EDITED.replace('formContext.getAttribute("name")', 'Xrm.Page.getAttribute("name")')
    sites = _on_load_sites()
    res = judge.run(ORIGINAL, half, sites, "--no-run", "--site", sites[0]["id"])
    assert _failures(res, "finding_gone") == [("edited", 3)]


def test_a_legacy_call_that_moves_to_another_line_is_still_found(judge):
    body = '  var a = Xrm.Page\n    .getAttribute("name");\n  a.setValue("Contoso");\n'
    res = judge.run(*_go(body), "--no-run")
    assert _failures(res, "finding_gone") == [("edited", 2)]


def test_a_new_finding_fails_with_its_line(judge):
    body = (
        '  formContext.getAttribute("name").setValue("Contoso");\n'
        '  Xrm.Utility.alertDialog("saved");\n'
    )
    res = judge.run(*_go(body), "--no-run")
    assert res.exit_code == 1
    assert _failures(res, "no_new_finding") == [("edited", 3)]
    reason = _checks(res)["no_new_finding"]["failures"][0]["reason"]
    assert "web-resource-xrm-utility" in reason


@pytest.mark.parametrize(
    ("old", "new", "line"),
    [
        ('alert("other")', 'alert("changed")', 7),
        ("function onLoad", "var added;\nfunction onLoad", 1),
        ('alert("other");\n}\n', 'alert("other");\n}\nvar added;\n', 9),
    ],
)
def test_a_change_outside_the_range_fails_with_its_line(judge, old, new, line):
    res = judge.run(ORIGINAL, EDITED.replace(old, new), _on_load_sites(), "--no-run")
    assert res.exit_code == 1
    assert _failures(res, "in_range") == [("edited", line)]
    assert "lines 1 to 4" in _checks(res)["in_range"]["failures"][0]["reason"]


def test_a_range_on_a_minified_line_is_the_function_and_not_the_line(judge):
    function = 'function a(){Xrm.Page.getAttribute("n").setValue(1)}'
    original = f"{function}function b(){{return 1}}"
    site = _made_site(original, function, "a", 'Xrm.Page.getAttribute("n").setValue(1)')
    good = original.replace("a(){Xrm.Page", "a(c){c")
    assert _statuses(judge.run(original, good, [site], "--no-run"))["in_range"] == "pass"
    bad = good.replace("return 1", "return 2")
    assert _statuses(judge.run(original, bad, [site], "--no-run"))["in_range"] == "fail"


def test_two_briefs_of_one_file_are_judged_together(judge):
    original = ORIGINAL.replace('alert("other")', 'Xrm.Page.getAttribute("x").setValue(1)')
    edited = EDITED.replace('alert("other")', 'top.form.getAttribute("x").setValue(1)')
    other = original[original.index("function other") : original.rindex("}") + 1]
    first = [
        _made_site(original, ON_LOAD, "onLoad", call, n)
        for n, call in enumerate((NAME_CALL, CITY_CALL), 1)
    ]
    second = _made_site(original, other, "other", 'Xrm.Page.getAttribute("x").setValue(1);', 3)
    alone = judge.run(original, edited, first, "--no-run")
    assert _statuses(alone)["in_range"] == "fail"
    both = judge.run(
        original, edited, first, "--no-run", "--brief", str(judge.brief([second], "two.json"))
    )
    assert both.exit_code == 0, both.output
    assert _statuses(both)["in_range"] == _statuses(both)["finding_gone"] == "pass"


@pytest.mark.parametrize(
    "body",
    [
        "",
        "  return;\n",
        "  var fc = context.getFormContext();\n",
        "  var name = null;\n",
        '  console.log("name");\n',
        "  if (true) {\n  }\n",
        "  formContext;\n",
        "  if (!formContext) { return; }\n",
        "  var context = formContext;\n",
        "  var later = (e) => {};\n",
    ],
)
def test_a_removed_call_with_nothing_real_in_its_place_fails(judge, body):
    res = judge.run(*_go(body), "--no-run")
    assert res.exit_code == 1
    assert _failures(res, "no_dropped_code") == [("original", 2)]


@pytest.mark.parametrize(
    "comment",
    [
        f"  // {NAME_CALL}\n",
        '  /* Xrm.Page.getAttribute("name")\n       .setValue("Contoso") */\n',
    ],
)
@pytest.mark.parametrize("replaced", [True, False])
def test_legacy_code_left_in_a_comment_fails(judge, comment, replaced):
    good = '  formContext.getAttribute("name").setValue("Contoso");\n' if replaced else ""
    res = judge.run(*_go(comment + good), "--no-run")
    assert res.exit_code == 1
    assert ("edited", 2) in _failures(res, "no_dropped_code")
    assert (("original", 2) in _failures(res, "no_dropped_code")) is not replaced


def test_statements_joined_into_one_call_are_not_dropped_code(judge):
    original = (
        "function go() {\n  var id = Xrm.Page.data.entity.getId();\n"
        "  var name = Xrm.Page.data.entity.getEntityName();\n  open({ id: id, name: name });\n}\n"
    )
    edited = (
        "function go(c) {\n"
        "  open({ id: c.data.entity.getId(), name: c.data.entity.getEntityName() });\n}\n"
    )
    res = judge.run(*_one(original, edited), "--no-run")
    assert _statuses(res)["no_dropped_code"] == "pass", res.output


def test_a_relative_address_can_replace_a_server_url_call(judge):
    original = (
        "function go() {\n"
        '  var url = Xrm.Page.context.getServerUrl() + "/api/data/v9.2/accounts";\n'
        "  return url;\n}\n"
    )
    edited = 'function go() {\n  var url = "/api/data/v9.2/accounts";\n  return url;\n}\n'
    res = judge.run(*_one(original, edited), "--no-run")
    assert _statuses(res)["no_dropped_code"] == "pass", res.output


def test_a_name_the_target_lacks_fails(judge):
    api = 'fetch("/api/data/v9.2/accounts?$select=nope")'
    body = f'  formContext.getAttribute("name").setValue({api});\n'
    res = judge.run(*_go(body), "--no-run", "--target-inventory", judge.target())
    assert res.exit_code == 1
    assert _failures(res, "web_api_names") == [("edited", 2)]
    assert "lacks 1 name" in json.loads(res.stdout)["error"]


def test_without_node_or_a_target_those_checks_are_not_run_and_the_others_are(judge, monkeypatch):
    monkeypatch.setattr("crm.core.inventory_behavior.shutil.which", lambda _: None)
    res = judge.run(ORIGINAL, EDITED, _on_load_sites())
    assert res.exit_code == 0, res.output
    skipped = {"web_api_names": "not_run", "same_behavior": "not_run"}
    assert _statuses(res) == {**dict.fromkeys(CHECKS, "pass"), **skipped}
    data = json.loads(res.stdout)["data"]
    assert data["not_run"] == list(skipped) and data["result"] == "pass"
    assert "--target-inventory" in _checks(res)["web_api_names"]["reasons"][0]
    assert "Node.js" in _checks(res)["same_behavior"]["reasons"][0]


CHANGED = EDITED.replace('"Cairo"', '"Giza"')


@needs_node
def test_a_function_that_behaves_differently_fails(judge):
    res = judge.run(ORIGINAL, CHANGED, _on_load_sites())
    assert res.exit_code == 1
    assert _failures(res, "same_behavior") == [("edited", 1)]
    reason = _checks(res)["same_behavior"]["failures"][0]["reason"]
    assert "onLoad" in reason and "Cairo" in reason and "Giza" in reason


@needs_node
def test_an_intended_change_lets_only_its_own_function_differ(judge):
    sites = _on_load_sites(intended_change="the city moved")
    res = judge.run(ORIGINAL, CHANGED, sites)
    assert res.exit_code == 0, res.output
    assert "the city moved" in _checks(res)["same_behavior"]["reasons"][0]
    res = judge.run(ORIGINAL, CHANGED.replace('alert("other")', 'alert("x")'), sites)
    assert res.exit_code == 1
    (failure,) = _checks(res)["same_behavior"]["failures"]
    assert failure["reason"].startswith("other reads different")


@needs_node
def test_a_blank_intended_change_allows_nothing(judge):
    res = judge.run(ORIGINAL, CHANGED, _on_load_sites(intended_change=" "))
    assert _statuses(res)["same_behavior"] == "fail"


@needs_node
def test_a_function_the_run_did_not_exercise_is_no_pass(judge):
    original = "(function () {\n  function go() {\n    Xrm.Page.ui.close();\n  }\n}());\n"
    function = "function go() {\n    Xrm.Page.ui.close();\n  }"
    site = _made_site(original, function, "go", "Xrm.Page.ui.close();")
    edited = original.replace("go() {", "go(c) {").replace("Xrm.Page", "c")
    res = judge.run(original, edited, [site])
    assert _statuses(res)["same_behavior"] == "not_run"
    assert "go" in _checks(res)["same_behavior"]["reasons"][0]


@needs_node
def test_an_odata_edit_is_not_run_and_never_a_pass(judge):
    svc = "/XRMServices/2011/OrganizationData.svc/AccountSet?$select=Name"
    original = f'function go() {{\n  ask("{svc}");\n}}\n'
    edited = 'function go() {\n  ask("/api/data/v9.2/accounts?$select=name");\n}\n'
    site = _made_site(original, original[:-1], "go", f'ask("{svc}");', rule=ODATA_RULE)
    res = judge.run(original, edited, [site])
    assert res.exit_code == 0, res.output
    assert _statuses(res)["finding_gone"] == "pass"
    assert _statuses(res)["same_behavior"] == "not_run"
    assert "OData" in _checks(res)["same_behavior"]["reasons"][0]


def test_a_form_site_is_judged_in_its_script_and_its_xml_is_not_run(judge):
    form = {"in": "inventory", "path": "forms/f.xml", "sha256": "0" * 64}
    more = {"kind": "form", "key": "f", "name": "Main", "statement": None, "line": 40}
    site = _made_site(ORIGINAL, ON_LOAD, "onLoad", NAME_CALL) | more
    site |= {"rule": "form-handler-no-execution-context", "edit_file": form}
    res = judge.run(ORIGINAL, EDITED, [site], "--no-run")
    assert _statuses(res)["in_range"] == "pass"
    assert _statuses(res)["finding_gone"] == "not_run"
    assert "XML of form Main" in _checks(res)["finding_gone"]["reasons"][0]
    res = judge.run(ORIGINAL, ORIGINAL, [site], "--no-run")
    assert _failures(res, "finding_gone") == [("edited", 2), ("edited", 3)]


def test_a_site_with_no_range_or_function_reads_not_run(judge):
    whole = {"line": None, "statement": None, "function": None, "range": None, "snippet": None}
    site = _made_site(ORIGINAL, ON_LOAD, "onLoad", NAME_CALL) | whole
    res = judge.run(ORIGINAL, EDITED, [site], "--no-run")
    assert _statuses(res)["in_range"] == "not_run"
    assert site["id"] in _checks(res)["in_range"]["reasons"][0]
    assert _statuses(res)["finding_gone"] == "pass"


def test_a_site_its_rule_does_not_match_is_not_run(judge):
    site = _made_site(ORIGINAL, ORIGINAL[ORIGINAL.index("function other") : -1], "other",
                      'alert("other");')  # fmt: skip
    edited = ORIGINAL.replace('alert("other")', 'alert("x")')
    res = judge.run(ORIGINAL, edited, [site], "--no-run")
    assert _statuses(res)["finding_gone"] == "not_run"


def test_a_page_is_read_and_the_checks_for_scripts_only_are_not_run(judge):
    head, tail = "<html><head><script>\n", "</script></head><body></body></html>\n"
    original, edited = head + ORIGINAL + tail, head + EDITED + tail
    site = _made_site(original, ON_LOAD, "onLoad", NAME_CALL)
    site["range"]["web_resource_type"] = 1
    other = _made_site(original, ON_LOAD, "onLoad", CITY_CALL, 2)
    res = judge.run(original, edited, [site, other], "--target-inventory", judge.target())
    assert res.exit_code == 0, res.output
    skipped = {"web_api_names": "not_run", "same_behavior": "not_run"}
    assert _statuses(res) == {**dict.fromkeys(CHECKS, "pass"), **skipped}


def test_an_original_the_brief_was_not_made_from_is_refused(judge):
    res = judge.run(ORIGINAL + "\nvar x;", EDITED, _on_load_sites())
    assert res.exit_code == 1
    assert "sha256" in json.loads(res.stdout)["error"]


def test_the_xml_of_a_form_site_is_refused(judge):
    site = _made_site(ORIGINAL, ON_LOAD, "onLoad", NAME_CALL) | {
        "kind": "form",
        "edit_file": _location("<form/>"),
    }
    res = judge.run("<form/>", "<form/>", [site])
    assert res.exit_code == 1
    assert "XML" in json.loads(res.stdout)["error"]


@pytest.mark.parametrize(
    "body", ["[", "[]", "{}", '{"schema_version": 1, "sites": [{}]}', '{"schema_version": 9}']
)
def test_a_file_that_is_no_brief_is_refused(judge, body):
    judge.run(ORIGINAL, EDITED, [])
    path = judge.root / "bad.json"
    path.write_text(body, encoding="utf-8")
    args = ["--json", "inventory", "check-edit", str(judge.root / "edited.js"), "--original"]
    res = CliRunner().invoke(cli, [*args, str(judge.root / "original.js"), "--brief", str(path)])
    assert res.exit_code == 1, res.output
    assert "brief" in json.loads(res.stdout)["error"] or "bad.json" in res.stdout


def test_an_unknown_site_is_refused(judge):
    res = judge.run(ORIGINAL, EDITED, _on_load_sites(), "--site", "mr-x")
    assert res.exit_code == 1
    assert "mr-x" in json.loads(res.stdout)["error"]


@pytest.mark.parametrize("flags", [[], ["--original", "a.js"], ["--brief", "a.js"], ["--no-run"]])
def test_a_wrong_mix_of_inputs_is_a_usage_error(judge, flags):
    script = judge.root / "a.js"
    script.write_text("x();", encoding="utf-8")
    flags = [str(script) if f == "a.js" else f for f in flags]
    res = CliRunner().invoke(cli, ["inventory", "check-edit", str(script), *flags])
    assert res.exit_code == 2


def test_the_terminal_output_shows_each_check_and_the_answer(judge):
    res = judge.run(ORIGINAL, ORIGINAL, _on_load_sites(), "--no-run", json_mode=False)
    assert res.exit_code == 1
    assert all(c in res.output for c in CHECKS)
    text = " ".join(res.output.split())
    assert "not `complete`" in text and "fail" in text


@needs_node
def test_the_terminal_output_shows_a_reason_in_full(judge):
    res = judge.run(ORIGINAL, EDITED, _on_load_sites())
    (reason,) = _checks(res)["same_behavior"]["reasons"]
    res = judge.run(ORIGINAL, EDITED, _on_load_sites(), json_mode=False)
    assert len(reason) > 40 and reason in res.output


def test_nothing_is_written(judge):
    judge.run(ORIGINAL, EDITED, _on_load_sites())
    before = {p.name for p in judge.root.iterdir()}
    assert before == {"brief.json", "original.js", "edited.js"}


def test_a_brief_that_briefs_wrote_is_judged(org, tmp_path):
    result = _briefs(org["root"], tmp_path / "briefs")
    site = _site(result, "run", ODATA_RULE)
    assert site["intended_change"] is None and site["range"]["web_resource_type"] == 3
    (index,) = [b for b in result["briefs"] if any(s["id"] == site["id"] for s in b["sites"])]
    original = org["out"] / site["range"]["path"]
    text = original.read_text(encoding="utf-8")
    line = text.split("\n")[site["line"] - 1]
    edited = tmp_path / "edited.js"
    edited.write_text(
        text.replace(line, "  var leadUrl = root + '/api/data/v9.2/leads?$filter=' + byLead;"),
        encoding="utf-8",
    )
    args = ["--json", "inventory", "check-edit", str(edited), "--original", str(original)]
    args += ["--brief", str(tmp_path / "briefs" / f"{index['id']}.json"), "--site", site["id"]]
    res = CliRunner().invoke(cli, args)
    assert res.exit_code == 0, res.output
    found = _statuses(res)
    assert [found[c] for c in CHECKS[:5]] == ["pass"] * 5
    assert found["same_behavior"] == "not_run"


def test_an_unmodified_file_never_passes_for_any_site_that_briefs_wrote(org, tmp_path):
    result = _briefs(org["root"], tmp_path / "briefs")
    read = {}
    for brief in result["briefs"]:
        path = str(tmp_path / "briefs" / f"{brief['id']}.json")
        for site in brief["sites"]:
            place = site["range"] or site["edit_file"]
            file = str(org["out"] / place["path"])
            args = ["--json", "inventory", "check-edit", file, "--original", file, "--no-run"]
            res = CliRunner().invoke(cli, [*args, "--brief", path, "--site", site["id"]])
            assert res.exit_code in (0, 1), res.output
            read[site["id"]] = _statuses(res)["finding_gone"]
    assert set(read.values()) == {"fail", "not_run"}


P_ALIAS = "  var p = Xrm.Page;\n  p.getAttribute("

FALSE_FIXES = [
    pytest.param(
        ONE.replace("{\n", "{\n  // Xrm.Page is old\n", 1),
        ONE.replace("  Xrm.Page.getAttribute(", P_ALIAS),
        NAME_CALL,
        "go",
        id="a comment went and the call was reworded",
    ),
    pytest.param(
        ORIGINAL,
        ORIGINAL.replace(CITY_CALL, 'formContext.getAttribute("city").setValue("Cairo");').replace(
            "  Xrm.Page.getAttribute(", P_ALIAS
        ),
        NAME_CALL,
        "onLoad",
        id="another site was fixed and this one reworded",
    ),
]


@pytest.mark.parametrize(("original", "edited", "call", "name"), FALSE_FIXES)
def test_a_reworded_legacy_call_is_still_found(judge, original, edited, call, name):
    site = _made_site(original, original[: original.index("\n}") + 2], name, call)
    res = judge.run(original, edited, [site], "--no-run")
    assert _statuses(res)["finding_gone"] == "fail", res.output


def test_a_new_match_that_another_one_pays_for_is_named(judge):
    original = f"function go() {{\n  {NAME_CALL}\n  Xrm.Utility.alertDialog('a');\n}}\n"
    edited = original.replace("alertDialog", "openEntityForm").replace("Xrm.Page", "form")
    res = judge.run(*_one(original, edited), "--no-run")
    found = _checks(res)["no_new_finding"]
    assert found["status"] == "pass" and found["reasons"][0].startswith("line 3: ")


BROKEN = f"function go() {{\n  {NAME_CALL}\n}}\nfunction bad() {{\n  foo(\n"


@pytest.mark.parametrize(
    ("edited", "status"),
    [
        (BROKEN.replace("Xrm.Page", "form"), "pass"),
        (BROKEN.replace("Xrm.Page", "form").replace("}\n", "", 1), "not_run"),
    ],
)
def test_a_syntax_error_of_the_original_never_hides_a_new_one(judge, edited, status):
    site = _made_site(BROKEN, BROKEN[: BROKEN.index("}") + 1], "go", NAME_CALL)
    assert _statuses(judge.run(BROKEN, edited, [site], "--no-run"))["parses"] == status


def test_legacy_code_dropped_from_markup_is_not_run(judge):
    head = "<html><head><script>\n"
    button = '<button onclick="Xrm.Page.ui.close();">x</button>'
    original = f"{head}{ORIGINAL}</script></head><body>\n{button}\n</body></html>\n"
    edited = original.replace(button, "<button>x</button>")
    site = _made_site(original, button, "x", button)
    site["function"] = None
    site["range"]["web_resource_type"] = 1
    found = _checks(judge.run(original, edited, [site], "--no-run"))["no_dropped_code"]
    assert found["status"] == "not_run" and "line 10" in found["reasons"][0]


def test_a_page_whose_scripts_cannot_be_placed_is_not_run(judge):
    page = f"<html><script>\n{ORIGINAL}"
    site = _made_site(page, ON_LOAD, "onLoad", NAME_CALL)
    site["range"]["web_resource_type"] = 1
    found = _statuses(judge.run(page, page + " ", [site]))
    assert found == {**dict.fromkeys(CHECKS, "not_run"), "in_range": "fail"}


def test_a_named_site_of_another_file_is_refused(judge):
    here, there = _on_load_sites()
    there["range"] = {**there["range"], "sha256": "0" * 64}
    res = judge.run(ORIGINAL, EDITED, [here, there], "--site", here["id"], "--site", there["id"])
    assert res.exit_code == 1
    assert there["id"] in json.loads(res.stdout)["error"]


@pytest.mark.parametrize(
    ("change", "word"),
    [
        ({"intended_change": 5}, "intended_change"),
        ({"line": 0}, "line"),
        ({"range": {**_location(ORIGINAL), "start_line": 1e999, "end_line": 4}}, "start_line"),
        ({"function": {"name": "onLoad", "text": "\ud800"}}, "surrogate"),
    ],
)
def test_a_malformed_field_is_named(judge, change, word):
    res = judge.run(ORIGINAL, EDITED, [_on_load_sites()[0] | change], "--no-run")
    assert res.exit_code == 1 and isinstance(res.exception, SystemExit)
    assert word in json.loads(res.stdout)["error"]


EVIL = 'nope.nope.getAttribute("name").setValue("Evil");'
EARLY = "if (!window.never || window.never.length !== 7319) { return; }"


@needs_node
@pytest.mark.parametrize(
    ("before", "after", "name"),
    [
        (f'function go(c) {{\n  alert("x");\n  {EARLY}\n  ', "\n}", "go"),
        ('(function () {\n  alert("x");\n  var all = [];\n  all.push(function () {\n    ',
         "\n  });\n}());", None),
        ('function go(c) {\n  alert("x");\n  window.never && ', ";\n}", "go"),
        ('function go(c) {\n  alert("x");\n  var q = window.never ? ', " : 1;\n}", "go"),
        ('function go(c) {\n  alert("x");\n  var all = [() => ', "];\n}", "go"),
        ("var hidden = function () {\n  var x = 1;\n  if (window.no === 7319.5 && window.never) ",
         '\n};\nalert("x");', None),
    ],
)  # fmt: skip
def test_changed_code_that_never_ran_is_not_run(judge, before, after, name):
    call, evil = (NAME_CALL, EVIL) if after.startswith("\n") else (NAME_CALL[:-1], EVIL[:-1])
    original = f"{before}{call}{after}\n"
    site = _made_site(original, original[:-1], name, call)
    if name is None:
        site["function"] = None
    found = _checks(judge.run(original, original.replace(call, evil), [site]))
    assert found["same_behavior"]["status"] == "not_run", found


@needs_node
def test_a_partly_converted_odata_script_is_not_run(judge):
    original = """function go() {
  var base = "/XRMServices/2011/OrganizationData.svc";
  var r = new XMLHttpRequest();
  r.open("GET", base + "/AccountSet", true);
  r.send();
}
"""
    edited = original.replace('base + "/AccountSet"', '"/api/data/v9.2/accounts"')
    res = judge.run(*_one(original, edited))
    found = _checks(res)["same_behavior"]
    assert found["status"] == "not_run" and "OData v2 request" in found["reasons"][0]


@needs_node
def test_a_callback_of_the_adapter_is_not_run(judge):
    original = """function go() {
  alert("x");
  CrmODataV2.retrieveRecord("1", "Account", null, null, function (d) {
    Xrm.Page.getAttribute("name").setValue(d.Name);
  });
}
"""
    call = 'Xrm.Page.getAttribute("name").setValue(d.Name);'
    site = _made_site(original, original[:-1], "go", call)
    edited = original.replace(call, 'Xrm.Page.getAttribute("WRONG").setValue(d.Other);')
    found = _checks(judge.run(original, edited, [site]))["same_behavior"]
    assert found["status"] == "not_run" and "adapter" in found["reasons"][0]


@needs_node
def test_a_guard_and_a_function_only_the_edit_has_do_not_block_a_pass(judge):
    body = "  if (!formContext) {\n    return;\n  }\n"
    body += '  formContext.getAttribute("name").setValue("Contoso");\n'
    found = _checks(judge.run(*_go(body)))["same_behavior"]
    assert found["status"] == "pass", found


@needs_node
def test_a_changed_call_with_a_callback_that_never_ran_is_not_run(judge):
    call = 'Xrm.Utility.alertDialog("Saved", function () { });'
    original = f'function go(c) {{\n  alert("x");\n  {EARLY}\n  {call}\n}}\n'
    edited = original.replace(call, 'nope.openAlertDialog({ text: "x" }).then(function () { });')
    site = _made_site(original, original[:-1], "go", call, rule="web-resource-xrm-utility")
    found = _checks(judge.run(original, edited, [site]))["same_behavior"]
    assert found["status"] == "not_run" and "line 4 (original)" in found["reasons"][0]


CONTEXT = "  var form = executionContext.getFormContext();\n"


@needs_node
@pytest.mark.parametrize(
    ("before", "after"),
    [
        ("  if (Xrm.Page) {\n    Xrm.Page.ui.close();\n  }\n",
         f"{CONTEXT}  if (form) {{\n    form.ui.close();\n  }}\n"),
        ("  if (Xrm.Page && window.x !== 1) {\n    Xrm.Page.ui.close();\n  }\n",
         f"{CONTEXT}  if (form && window.x !== 1) {{\n    form.ui.close();\n  }}\n"),
        ("  var form = Xrm.Page;\n  form.ui.close();\n", f"{CONTEXT}  form.ui.close();\n"),
        ("  var a = Xrm.Page.getAttribute('a').getValue();\n  if (a) { alert(a); }\n",
         f"{CONTEXT}  var a = form.getAttribute('a').getValue();\n  if (a) {{ alert(a); }}\n"),
        ("  Xrm.Utility.alertDialog('a');\n  Xrm.Page.ui.close();\n",
         f"{CONTEXT}  Xrm.Utility.alertDialog('a');\n  form.ui.close();\n"),
        ("  function f() { return Xrm.Page; }\n  f().ui.close();\n",
         "  function f() { return executionContext.getFormContext(); }\n  f().ui.close();\n"),
        ("  var form = window.Xrm && Xrm.Page;\n  form.ui.close();\n",
         f"{CONTEXT}  form.ui.close();\n"),
        ("  var o = { form: Xrm.Page };\n  o.form.ui.close();\n",
         "  var o = { form: executionContext.getFormContext() };\n  o.form.ui.close();\n"),
        ("  var form = /* the form */ (Xrm.Page);\n  form.ui.close();\n",
         f"{CONTEXT}  form.ui.close();\n"),
    ],
)  # fmt: skip
def test_an_ordinary_correct_edit_passes(judge, before, after):
    original = f"function go() {{\n{before}}}\n"
    edited = f"function go(executionContext) {{\n{after}}}\n"
    found = _checks(judge.run(*_one(original, edited)))
    for name in ("parses", "no_new_finding", "in_range", "no_dropped_code", "same_behavior"):
        assert found[name]["status"] == "pass", found[name]


V2_REQUEST = f"""function go(c) {{
  {NAME_CALL}
  var r = new XMLHttpRequest();
  r.open("GET", "/XRMServices/2011/OrganizationData.svc/AccountSet", true);
  r.send();
}}
"""


@needs_node
@pytest.mark.parametrize(
    ("old", "new"),
    [
        ("  r.send();\n", ""),
        ("  r.open(", '  alert("evil");\n  r.open('),
        ("  r.open(", "  if (!r) r.open("),
    ],
)
def test_a_broken_odata_request_fails(judge, old, new):
    edited = V2_REQUEST.replace(old, new)
    assert _statuses(judge.run(*_one(V2_REQUEST, edited)))["same_behavior"] == "fail"


@needs_node
def test_an_intended_change_holds_for_a_function_that_sends_odata(judge):
    original, edited, (site,) = _one(V2_REQUEST, V2_REQUEST.replace('"GET"', '"GET" + ""'))
    edited = edited.replace("  r.open(", '  alert("asked for");\n  r.open(')
    res = judge.run(original, edited, [site | {"intended_change": "the user wants a message"}])
    found = _checks(res)["same_behavior"]
    assert found["status"] == "pass" and "the user wants a message" in found["reasons"][0]


def test_untouched_markup_on_the_line_of_the_script_is_not_a_match(judge):
    original = f"<html><head><script>function go(c) {{ {NAME_CALL} }}</script></head>"
    original += '<body><i onclick="Xrm.Page.ui.close()">x</i></body></html>'
    function = original[original.index("function") : original.index("</script>")]
    site = _made_site(original, function, "go", NAME_CALL)
    site["range"]["web_resource_type"] = 1
    edited = original.replace("Xrm.Page.get", "c.getFormContext().get")
    found = _statuses(judge.run(original, edited, [site], "--no-run"))
    assert [found[c] for c in CHECKS[:5]] == ["pass"] * 5


@needs_node
def test_an_odata_request_moved_to_the_client_api_is_not_run(judge):
    original = """function go(c) {
  var base = "/XRMServices/2011/OrganizationData.svc";
  var r = new XMLHttpRequest();
  r.open("GET", base + "/AccountSet", true);
  r.send();
}
"""
    call = '  r.open("GET", base + "/AccountSet", true);\n  r.send();\n'
    edited = original.replace(call, '  Xrm.WebApi.retrieveMultipleRecords("account", "");\n')
    found = _checks(judge.run(*_one(original, edited)))["same_behavior"]
    assert found["status"] == "not_run", found


FORM_TYPE = "var t = Xrm.Page.ui.getFormType();"
UNSEEN = "if (window.never && window.never.length === 7319 && t === 2) { alert(t); }"


@pytest.mark.parametrize(
    ("before", "after"),
    [
        (f"  if (!Xrm.Page) {{ return; }}\n  {FORM_TYPE}\n  Xrm.Page.ui.close();\n",
         f"  if (!executionContext) {{ return; }}\n{CONTEXT}  if (!form) {{ return; }}\n"
         "  form.ui.close();\n"),
        (f"  var form = Xrm.Page;\n  {FORM_TYPE}\n  form.ui.close();\n",
         "  var fc = executionContext.getFormContext();\n  var form = fc;\n  form.ui.close();\n"),
        (f"  var has = !Xrm.Page;\n  {FORM_TYPE}\n",
         f"{CONTEXT}  var t = form.ui.getFormType();\n"),
    ],
)  # fmt: skip
def test_a_guard_or_an_alias_never_stands_for_a_dropped_value(judge, before, after):
    original = f"function go() {{\n{before}  {UNSEEN}\n}}\n"
    edited = f"function go(executionContext) {{\n{after}  {UNSEEN}\n}}\n"
    found = _checks(judge.run(*_one(original, edited), "--no-run"))["no_dropped_code"]
    assert found["status"] == "fail", found


@needs_node
@pytest.mark.parametrize(
    ("old", "new"),
    [
        ("var q = window.never ? Xrm.Page.x : 1;", "var q = window.never ? nope.nope.y : 1;"),
        ("window.never && (Xrm.Page.x = 1);", "window.never && (nope.nope.x = 99);"),
        ("window.later = () => Xrm.Page.x = 1;", "window.later = () => nope.nope.x = 99;"),
    ],
)
def test_a_changed_part_with_no_call_that_never_ran_is_not_run(judge, old, new):
    original = f'function go(c) {{\n  alert("x");\n  {old}\n}}\n'
    site = _made_site(original, original[:-1], "go", old)
    found = _checks(judge.run(original, original.replace(old, new), [site]))["same_behavior"]
    assert found["status"] == "not_run" and "line 3" in found["reasons"][0], found


@needs_node
def test_changed_code_that_stands_elsewhere_in_the_file_still_has_to_run(judge):
    original = f'function go(c) {{\n  alert("b");\n  var all = [() => {NAME_CALL[:-1]}];\n}}\n'
    original += f"function twin(c) {{\n  {NAME_CALL}\n}}\n"
    edited = original.replace(f"() => {NAME_CALL[:-1]}", '() => alert("b")')
    function = original[: original.index("\n}") + 2]
    found = _checks(judge.run(original, edited, [_made_site(original, function, "go", NAME_CALL)]))
    assert found["same_behavior"]["status"] == "not_run", found["same_behavior"]


@needs_node
def test_every_reason_the_run_proves_nothing_is_given(judge):
    request = """function ask(c) {
  var base = "/XRMServices/2011/OrganizationData.svc";
  var r = new XMLHttpRequest();
  r.open("GET", base + "/AccountSet", true);
  r.send();
}
"""
    hidden = f'function go(c) {{\n  alert("x");\n  if (window.never) {{ {NAME_CALL} }}\n}}\n'
    original = request + hidden
    sent = request[request.index("  r.open") : request.index("}\n")]
    edited = original.replace(sent, '  Xrm.WebApi.retrieveMultipleRecords("account", "");\n')
    edited = edited.replace(NAME_CALL, EVIL)
    site = _made_site(original, hidden[:-1], "go", NAME_CALL)
    found = _checks(judge.run(original, edited, [site]))["same_behavior"]
    reasons = " ".join(found["reasons"])
    assert found["status"] == "not_run"
    assert "ask sends an OData v2 request" in reasons
    assert "did not compare: line 9 (original)" in reasons


@needs_node
def test_a_message_that_names_the_client_api_is_no_request(judge):
    edited = V2_REQUEST.replace("  r.open(", '  throw new Error("/api/data/ WebApi");\n  r.open(')
    assert _statuses(judge.run(*_one(V2_REQUEST, edited)))["same_behavior"] == "fail"


def test_a_fallback_for_the_page_object_is_replaced_by_the_form_context(judge):
    original = "function go() {\n  var form = window.Xrm ? Xrm.Page : parent.Xrm.Page;\n}\n"
    edited = f"function go(executionContext) {{\n{CONTEXT}}}\n"
    found = _statuses(judge.run(*_one(original, edited), "--no-run"))
    assert found["no_dropped_code"] == "pass"


ASK = """function ask(id) {
  var r = new XMLHttpRequest();
  r.open("GET",
    "/XRMServices/2011/OrganizationData.svc/AccountSet(guid'" + id + "')?$select=Name", true);
  r.setRequestHeader("Accept", "application/json");
  r.onreadystatechange = function () {
    if (r.readyState === 4) { alert(JSON.parse(r.responseText).d.Name); }
  };
  r.send();
}
"""
ASK_CLIENT_API = """function ask(id) {
  Xrm.WebApi.retrieveRecord("account", id, "?$select=name").then(
    function (row) { alert(row.name); }, function (e) { alert(undefined); });
}
"""
ASK_ADAPTER = ASK.replace("r.open(", "CrmODataV2.open(r, ").replace(
    "/XRMServices/2011/OrganizationData.svc/AccountSet(guid'\" + id + \"')?$select=Name",
    '/api/data/v9.0/accounts(" + id + ")?$select=name',
)


def _asked(judge, original: str, edited: str, *flags: str) -> dict:
    target = judge.root / "target"
    _write(target, "cloud", _target_records(), KINDS, None)
    res = judge.run(*_one(original, edited), "--target-inventory", str(target), *flags)
    return _checks(res)["same_behavior"]


@needs_node
@pytest.mark.parametrize("edited", [ASK_CLIENT_API, ASK_ADAPTER], ids=["client-api", "adapter"])
def test_a_right_odata_edit_passes_with_a_target_inventory(judge, edited):
    original = ASK.replace(
        "alert(JSON.parse(r.responseText).d.Name)",
        "alert(r.status === 200 ? JSON.parse(r.responseText).d.Name : undefined)",
    )
    if edited is ASK_ADAPTER:
        edited = edited.replace(
            "alert(JSON.parse(r.responseText).d.Name)",
            "alert(r.status === 200 ? JSON.parse(r.responseText).d.Name : undefined)",
        )
    found = _asked(judge, original, edited)
    assert found["status"] == "pass", found


@needs_node
@pytest.mark.parametrize(
    ("edited", "old", "new"),
    [
        (ASK_CLIENT_API, "=name", "=nam"),
        (ASK_CLIENT_API, "row.name", "row.Name"),
        (ASK_ADAPTER, "=name", "=nam"),
        (ASK_ADAPTER, "accounts(", "account("),
    ],
    ids=["column", "row", "adapter-column", "adapter-set"],
)
def test_a_wrong_name_in_a_converted_odata_call_fails_with_a_target_inventory(
    judge, edited, old, new
):
    assert old in edited
    found = _asked(judge, ASK, edited.replace(old, new))
    assert found["status"] == "fail" and "ask reads different" in found["failures"][0]["reason"]


@needs_node
def test_a_site_in_a_function_that_calls_the_adapter_is_judged_with_a_target_inventory(judge):
    """The adapter beside --original answers it, so its callback runs."""
    right = ASK_ADAPTER.replace("  var r", "  Xrm.Page.ui.close();\n  var r")
    edited = right.replace("ask(id)", "ask(id, formContext)").replace("Xrm.Page", "formContext")
    assert _asked(judge, right, edited)["status"] == "pass"
    wrong = _asked(judge, right, edited.replace("d.Name", "d.Other"))
    assert wrong["status"] == "fail", wrong


@needs_node
def test_an_odata_request_the_run_cannot_read_is_not_run_with_the_reason(judge):
    original = ASK.replace("$select=Name", "$expand=Account_Contacts")
    found = _asked(judge, original, ASK_CLIENT_API)
    assert found["status"] == "not_run" and "$expand" in found["reasons"][0], found


@needs_node
def test_an_intended_change_does_not_cover_a_request_the_run_cannot_judge(judge):
    """The declaration allows a difference the run saw, and this run saw none it can judge."""
    original = ASK.replace("$select=Name", "$expand=Account_Contacts")
    original, edited, (site,) = _one(original, ASK_CLIENT_API)
    target = judge.root / "target"
    _write(target, "cloud", _target_records(), KINDS, None)
    sites = [site | {"intended_change": "it moves to the client API"}]
    found = _checks(judge.run(original, edited, sites, "--target-inventory", str(target)))
    reasons = " ".join(found["same_behavior"]["reasons"])
    assert found["same_behavior"]["status"] == "not_run" and "cannot judge" in reasons, found
    assert "reads different" not in reasons


@needs_node
def test_the_ranges_that_never_ran_do_not_move_when_the_adapter_loads(judge):
    """The adapter is a script of its own: a shifted offset would name another line."""
    hidden = "  if (window.never) { alert(1); }\n"
    right = ASK_ADAPTER.replace("  r.send();\n", "  r.send();\n" + hidden)
    found = _asked(judge, right, right.replace("alert(1)", "alert(nope.nope)"))
    assert found["status"] == "not_run"
    line = right[: right.index("window.never")].count("\n") + 1
    assert f"did not compare: line {line} (original)" in " ".join(found["reasons"]), found


@needs_node
@pytest.mark.parametrize("change", [("  r.send();\n", ""), ("  r.open(", "  if (!r) r.open(")])
def test_a_broken_odata_request_fails_with_a_target_inventory(judge, change):
    assert _asked(judge, V2_REQUEST, V2_REQUEST.replace(*change))["status"] == "fail"
