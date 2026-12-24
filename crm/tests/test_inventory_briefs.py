"""`crm inventory briefs`: the manual-review entries of a convert ledger, grouped by shape (#1448).

One made-up org runs through `assess`, `packages` and the `convert` CLI once. Each test then runs
`crm inventory briefs` on that output and asserts its JSON, its exit code and the files it wrote.
"""

# pyright: basic

from __future__ import annotations

import hashlib
import json
import shutil
from dataclasses import replace
from pathlib import Path

import pytest
from click.testing import CliRunner

from crm.cli import cli
from crm.core.inventory_convert import ConvertResult, Entry
from crm.core.inventory_review import ManualReview
from crm.tests.test_inventory_convert_csproj import World
from crm.tests.test_inventory_convert_handlers import _event, _handler, _xml
from crm.tests.test_inventory_convert_odata import _target_records, _write
from crm.tests.test_inventory_convert_ribbon import LIB, _call, _diff_xml, _pipeline

SVC = "/XRMServices/2011/OrganizationData.svc"
FORM_RULE = "form-handler-no-execution-context"
ODATA_RULE = "web-resource-odata-v2"
ROLES_RULE = "web-resource-context-settings"
OTHER = "new_/scripts/other.js"
PAGE = "new_/pages/start.htm"

ACCOUNT_JS = f"""function onLoad() {{
  Xrm.Page.getAttribute("name").setValue("a");
}}
function onSave() {{
  loadAccounts("x", 1);
}}
function loadAccounts(filter, top) {{
  var accountUrl = base + "{SVC}/AccountSet?$select=Name,PrimaryContactId&$filter=" + filter;
  Xrm.Page.getAttribute("revenue").setValue(ask(accountUrl).Revenue);
}}
function run() {{
  // the lead
  var leadUrl = root + '{SVC}/LeadSet?$filter=' + byLead;
  return ask(leadUrl);
}}
var top_level = Xrm.Page.context.getUserRoles();
"""
OTHER_JS = """function start() {
  run();
  setTimeout("run()", 10);
  window.setTimeout(run, 10);
}
"""
PAGE_HTML = """<html><head>
<script src="../scripts/acct.js"></script>
<script>
function click() { loadAccounts("y", 2); }
</script></head>
<body onclick="loadAccounts('z', 3)"></body></html>
"""
FORM = _xml(
    _event("onload", _handler("onLoad")),
    _event("onsave", _handler("onSave"), _handler("loadAccounts")),
)


@pytest.fixture(scope="module")
def org(tmp_path_factory: pytest.TempPathFactory) -> dict:
    root = tmp_path_factory.mktemp("briefs")
    run = _pipeline(
        root,
        ACCOUNT_JS,
        {"account": _diff_xml({"cmd.run": _call("run", "FirstPrimaryItemId")})},
        forms={"Main": FORM},
        scripts={OTHER: OTHER_JS},
        pages={PAGE: PAGE_HTML},
    )
    kinds = ("entity", "attribute", "relationship")
    _write(root / "target", "onprem", _target_records(), kinds)
    return {**run, "root": root}


def _args(root: Path, out: Path, *more: str) -> list[str]:
    folders = ["--convert", str(root / "out"), "--packages", str(root / "packages")]
    return ["--json", "inventory", "briefs", str(root / "inv"), *folders, "--out", str(out), *more]


def _briefs(root: Path, out: Path, *more: str) -> dict:
    res = CliRunner().invoke(cli, _args(root, out, *more))
    assert res.exit_code == 0, res.output
    body = json.loads(res.stdout)
    data = body["data"]
    written = json.loads((out / "index.json").read_text(encoding="utf-8"))
    assert written == {k: v for k, v in data.items() if k != "out"}
    briefs = [json.loads((out / b["json"]).read_text(encoding="utf-8")) for b in data["briefs"]]
    names = {"index.json", *(b[k] for b in data["briefs"] for k in ("json", "markdown"))}
    assert {p.name for p in out.iterdir()} == names
    return {"index": data, "briefs": briefs, "meta": body.get("meta") or {}}


@pytest.fixture(scope="module")
def result(org: dict) -> dict:
    out = org["root"] / "briefs"
    return _briefs(org["root"], out, "--target-inventory", str(org["root"] / "target"))


def _reviews(org: dict) -> list[dict]:
    return [m for e in org["entries"] for m in e["manual_review"]]


def _sites(result: dict) -> list[dict]:
    return [s for b in result["briefs"] for s in b["sites"]]


def _site(result: dict, function: str, rule: str) -> dict:
    (found,) = [
        s
        for s in _sites(result)
        if s["kind"] == "web_resource"
        and s["rule"] == rule
        and (s["function"] or {}).get("name") == function
    ]
    return found


def test_two_sites_that_differ_only_in_names_and_literals_share_a_brief(result):
    a, b = _site(result, "loadAccounts", ODATA_RULE), _site(result, "run", ODATA_RULE)
    assert a["statement"] != b["statement"] and "accountUrl" in a["statement"]
    (brief,) = [x for x in result["briefs"] if a in x["sites"]]
    assert b in brief["sites"] and brief["shape"] == brief["id"]
    assert "does not mean the same fix" in brief["note"]


def test_the_shape_reads_the_whole_statement_and_not_the_cut_snippet(tmp_path):
    """The two statements agree for far more than a snippet holds, and differ after it."""
    lead = " + ".join(f'"{"x" * 30}"' for _ in range(12))
    js = (
        f"var a = Xrm.Page.context.getUserRoles({lead} + one);\n"
        f"var b = Xrm.Page.context.getUserRoles({lead} + two());\n"
        f"var c = Xrm.Page.context.getUserRoles({lead} + three); // a note\n"
    )
    run = _pipeline(tmp_path, js, {})
    a, b, c = (m for m in _reviews(run) if m["rule"] == ROLES_RULE)
    assert all(m["snippet"].endswith("...") for m in (a, b, c))
    assert a["shape"] == c["shape"] != b["shape"]


def test_a_caused_entry_names_its_cause_and_is_listed_only_under_it(org, result):
    entries = {m["id"]: m for m in _reviews(org)}
    caused = [m for m in entries.values() if "caused_by" in m]
    (form,) = [m for m in caused if m.get("function") == "loadAccounts" and m.get("library") == LIB]
    cause = _site(result, "loadAccounts", FORM_RULE)
    assert form["caused_by"] == cause["id"]
    assert [c["id"] for c in cause["caused"]] == [form["id"]]
    listed = {s["id"] for s in _sites(result)}
    assert listed.isdisjoint(m["id"] for m in caused)
    assert listed | {c["id"] for s in _sites(result) for c in s["caused"]} == set(entries)


def test_a_site_holds_its_whole_function_parameters_and_range(org, result):
    site = _site(result, "loadAccounts", ODATA_RULE)
    fn = site["function"]
    assert fn["parameters"] == ["filter", "top"]
    assert fn["text"].startswith("function loadAccounts(filter, top) {")
    assert fn["text"].endswith("}") and "setValue(ask(accountUrl).Revenue)" in fn["text"]
    edit, scope = site["edit_file"], site["range"]
    assert edit["in"] == "convert" and scope["path"] == edit["path"]
    data = (org["out"] / edit["path"]).read_bytes()
    assert hashlib.sha256(data).hexdigest() == edit["sha256"]
    lines = data.decode().split("\n")[scope["start_line"] - 1 : scope["end_line"]]
    assert "\n".join(lines) == fn["text"]
    assert scope["start_line"] <= site["line"] <= scope["end_line"]


def test_callers_carry_file_line_function_and_how_they_use_it(result):
    callers = _site(result, "loadAccounts", ODATA_RULE)["callers"]
    assert [(c["name"], c["line"], c["function"], c["kind"]) for c in callers] == [
        (LIB, 5, "onSave", "call"),
        (PAGE, 4, "click", "call"),
        (PAGE, 6, None, "markup"),
    ]
    assert all(c["file"].startswith("artifacts/web_resource/") for c in callers)
    others = _site(result, "run", ODATA_RULE)["callers"]
    assert [(c["line"], c["kind"]) for c in others] == [(2, "call"), (3, "text"), (4, "reference")]


def test_a_caller_can_reach_the_function_through_the_page_objects(tmp_path):
    js = f"function run() {{\n  return ask(root + '{SVC}/LeadSet?$filter=' + byLead);\n}}\n"
    page = """<html><body onclick="window.run()">
<a onclick="parent.run()"></a>
<a onclick="window.parent.run()"></a>
<a onclick="helper.run(); mywindow.run(); window.runAll()"></a>
<script>
window.parent.run();
setTimeout("top.run()", 10);
helper.run();
</script></body></html>
"""
    _pipeline(tmp_path, js, {}, pages={PAGE: page})
    (site,) = [s for s in _sites(_briefs(tmp_path, tmp_path / "briefs")) if s["function"]]
    assert [(c["line"], c["kind"]) for c in site["callers"]] == [
        (1, "markup"), (2, "markup"), (3, "markup"), (6, "call"), (7, "text")
    ]  # fmt: skip


def test_registrations_name_the_form_event_and_the_ribbon_command(result):
    (form,) = _site(result, "loadAccounts", ODATA_RULE)["registrations"]
    assert (form["kind"], form["entity"], form["form"], form["event"]) == (
        "form", "account", "Main", "onsave"
    )  # fmt: skip
    assert form["line"] == 4 and form["passes_execution_context"] is False
    (ribbon,) = _site(result, "run", ODATA_RULE)["registrations"]
    assert (ribbon["kind"], ribbon["source"], ribbon["command"]) == (
        "ribbon", "ribbon_diff", "cmd.run"
    )  # fmt: skip
    assert "FirstPrimaryItemId" in ribbon["parameters"]


def test_an_effective_ribbon_is_named_only_where_no_diff_calls_the_function(tmp_path):
    """Its commands repeat every diff's, so it adds a row only for a function no diff calls."""
    xml = _diff_xml({"cmd.stock": _call("onSave")})
    _pipeline(tmp_path, ACCOUNT_JS, {}, effective={"account": xml})
    found = _briefs(tmp_path, tmp_path / "b")
    assert _site(found, "run", ODATA_RULE)["registrations"] == []
    js = ACCOUNT_JS.replace("onSave", "saved").replace("function run", "function onSave")
    root = tmp_path / "called"
    _pipeline(root, js, {}, effective={"account": xml})
    (row,) = _site(_briefs(root, root / "b"), "onSave", ODATA_RULE)["registrations"]
    assert (row["source"], row["command"]) == ("ribbon", "cmd.stock")


def test_target_names_carry_the_web_api_spelling(result):
    found = _site(result, "loadAccounts", ODATA_RULE)["target_names"]
    assert found["status"] == "read"
    names = {n["name"]: n for n in found["names"]}
    assert names["AccountSet"]["web_api_name"] == "accounts"
    assert names["Name"]["web_api_name"] == "name"
    contact = names["PrimaryContactId"]
    assert contact["web_api_name"] == "_primarycontactid_value"
    assert contact["navigation_properties"] == {"lead": "primarycontactid"}
    assert names["revenue"]["table"] == "account"


def test_a_table_the_target_lacks_reads_unknown(tmp_path):
    js = f'function run() {{\n  var u = "{SVC}/new_goneSet?$select=new_x";\n}}\n'
    _pipeline(tmp_path, js, {})
    _write(
        tmp_path / "target", "onprem", _target_records(), ("entity", "attribute", "relationship")
    )
    found = _briefs(tmp_path, tmp_path / "b", "--target-inventory", str(tmp_path / "target"))
    (name,) = _site(found, "run", ODATA_RULE)["target_names"]["names"]
    assert (name["name"], name["state"]) == ("new_goneSet", "unknown")


def test_without_a_target_inventory_the_names_are_not_run(org, tmp_path):
    found = _briefs(org["root"], tmp_path / "b")
    names = _site(found, "run", ODATA_RULE)["target_names"]
    assert names["status"] == "not_run" and "--target-inventory" in names["reason"]


def test_requirements_that_cover_the_function_are_listed(org, result):
    (form,) = _site(result, "loadAccounts", ODATA_RULE)["requirements"]
    assert form["kind"] == "form_script" and form["member"].startswith("form:account")
    package = json.loads(
        (org["root"] / "packages" / f"{form['package']}.json").read_text(encoding="utf-8")
    )
    assert form["id"] in {r["id"] for r in package["verification"]}
    ribbons = _site(result, "run", ODATA_RULE)["requirements"]
    assert {r["kind"] for r in ribbons} == {"ribbon_command"}
    assert sorted(r["member"] for r in ribbons) == ["ribbon:account", "ribbon_diff:account"]


def test_a_form_that_cannot_be_read_keeps_its_requirement(tmp_path):
    """Whether it calls the function is unknown, so the form that does call it hides nothing."""
    other = _xml(_event("onload", _handler("run")))
    run = _pipeline(tmp_path, ACCOUNT_JS, {}, forms={"Main": FORM, "Other": other})

    def members(out: str) -> set[str]:
        site = _site(_briefs(tmp_path, tmp_path / out), "loadAccounts", ODATA_RULE)
        return {r["member"] for r in site["requirements"]}

    keys = {r.fields["name"]: r.key for r in run["records"] if r.kind == "form"}
    assert members("read") == {f"form:{keys['Main']}"}
    (artifact,) = [r.artifacts[0] for r in run["records"] if r.key == keys["Other"]]
    (tmp_path / "inv" / artifact.path).unlink()
    assert members("unread") == {f"form:{k}" for k in keys.values()}


@pytest.mark.parametrize("broken", ["missing", "malformed"])
def test_a_ribbon_that_cannot_be_read_in_full_keeps_its_requirement(tmp_path, broken):
    diffs: dict[str | None, str] = {
        "account": _diff_xml({"cmd.run": _call("run", "FirstPrimaryItemId")}),
        "contact": _diff_xml({"cmd.save": _call("onSave", "FirstPrimaryItemId")}),
    }
    effective = dict(diffs)
    if broken == "malformed":
        effective["contact"] += "<"
    run = _pipeline(tmp_path, ACCOUNT_JS, diffs, effective=effective)
    if broken == "missing":
        (record,) = [r for r in run["records"] if (r.kind, r.key) == ("ribbon", "contact")]
        (tmp_path / "inv" / record.artifacts[0].path).unlink()
    site = _site(_briefs(tmp_path, tmp_path / "b"), "run", ODATA_RULE)
    members = sorted(r["member"] for r in site["requirements"])
    assert members == ["ribbon:account", "ribbon:contact", "ribbon_diff:account"]


def test_a_brief_shows_a_converted_function_with_the_same_registration(result):
    site = _site(result, "loadAccounts", ODATA_RULE)
    (brief,) = [b for b in result["briefs"] if site in b["sites"]]
    example = brief["converted_example"]
    assert example["function"] == "onLoad"
    assert {r["kind"] for r in example["registrations"]} == {"form"}
    assert "Xrm.Page" in example["original"] and "formContext" in example["converted"]
    unregistered = [b for b in result["briefs"] if not any(s["registrations"] for s in b["sites"])]
    assert unregistered and all(b["converted_example"] is None for b in unregistered)


def test_a_function_with_an_entry_inside_it_is_no_converted_example(tmp_path):
    """The entry is in a function of another name, which the registered one holds."""
    ask = f"ask(root + '{SVC}/LeadSet?$filter=' + byLead)"
    js = (
        "function onLoad() {\n"
        '  Xrm.Page.getAttribute("name").setValue("a");\n'
        f"  function inner() {{ return {ask}; }}\n"
        "  inner();\n}\n"
        f"function onSave() {{\n  return {ask};\n}}\n"
    )
    form = _xml(_event("onload", _handler("onLoad")), _event("onsave", _handler("onSave")))
    run = _pipeline(tmp_path, js, {}, forms={"Main": form})
    (patched,) = run["out"].glob("*/*.patched.js")
    assert "formContext" in patched.read_text(encoding="utf-8").split("function inner")[0]
    found = _briefs(tmp_path, tmp_path / "b")
    assert _site(found, "onSave", ODATA_RULE)["registrations"]
    assert all(b["converted_example"] is None for b in found["briefs"])


def test_a_script_with_a_whole_file_entry_gives_no_converted_example(org, tmp_path):
    path = _copy(org, tmp_path)
    ledger = json.loads(path.read_text(encoding="utf-8"))
    (entry,) = [
        e
        for e in ledger["entries"]
        if any(m.get("function") == "loadAccounts" and m["line"] for m in e["manual_review"])
        and e["kind"] == "web_resource"
        and any(m.get("function") == "run" for m in e["manual_review"])
    ]
    whole = {k: v for k, v in entry["manual_review"][0].items() if k in ("file", "rule", "reason")}
    entry["manual_review"].append({**whole, "id": "mr-ffffffffffff", "line": None})
    path.write_text(json.dumps(ledger), encoding="utf-8")
    found = _briefs(tmp_path, tmp_path / "b")
    assert all(b["converted_example"] is None for b in found["briefs"])


def test_the_scripts_of_a_page_do_not_share_a_cause(tmp_path):
    """Two scripts that each hold a shared variable of one name: a call of the second repeats the
    second's refused call, not the first's.
    """
    script = f"""<script>
var base = Xrm.Page.context.getClientUrl() + "{SVC}";
var a = new XMLHttpRequest(), b = new XMLHttpRequest();
a.open("GET", base + "/AccountSet?$select=Name", false);
b.open("GET", base + "/AccountSet?$select=Name&$expand=Account_Contacts", false);
</script>
"""
    run = _pipeline(tmp_path, "", {}, pages={PAGE: f"<html><body>\n{script * 2}</body></html>"})
    kinds = ("entity", "attribute", "relationship")
    _write(tmp_path / "target", "onprem", _target_records(), kinds)
    args = ["--json", "inventory", "convert", str(run["folder"])]
    args += [
        "--findings",
        str(tmp_path / "findings.json"),
        "--packages",
        str(tmp_path / "packages"),
    ]
    args += ["--target-inventory", str(tmp_path / "target"), "--out", str(tmp_path / "again")]
    res = CliRunner().invoke(cli, args)
    assert res.exit_code == 0, res.output
    entries = json.loads((tmp_path / "again/ledger.json").read_text(encoding="utf-8"))["entries"]
    found = {m["line"]: m for m in _reviews({"entries": entries}) if m["rule"] == ODATA_RULE}
    assert sorted(found) == [5, 6, 11, 12]
    assert found[5]["caused_by"] == found[6]["id"]
    assert found[11]["caused_by"] == found[12]["id"]


def test_an_entry_outside_any_function_shows_its_statement(result):
    (site,) = [s for s in _sites(result) if (s["statement"] or "").startswith("var top_level")]
    assert site["function"] is None and site["callers"] == []
    assert site["range"]["start_line"] == site["range"]["end_line"] == site["line"]


def test_briefs_come_by_how_many_entries_each_unblocks(result):
    index = result["index"]
    counts = [b["unblocks"] for b in index["briefs"]]
    assert counts == sorted(counts, reverse=True) and counts[0] > counts[-1]
    for brief in result["briefs"]:
        assert brief["unblocks"] == sum(1 + len(s["caused"]) for s in brief["sites"])
    assert index["entries"] == sum(counts)
    assert index["causes"] == sum(b["sites"] for b in index["briefs"])


def test_the_convert_summary_counts_entries_causes_and_shapes(tmp_path, org, result):
    findings = ["--findings", str(org["root"] / "findings.json")]
    packages = ["--packages", str(org["root"] / "packages")]
    args = ["inventory", "convert", str(org["folder"]), *findings, *packages, "--out"]
    res = CliRunner().invoke(cli, ["--json", *args, str(tmp_path / "again")])
    review = json.loads(res.stdout)["data"]["review"]
    index = result["index"]
    assert review == {k: index[k] for k in ("entries", "causes", "shapes")}
    assert review["entries"] > review["causes"] > review["shapes"] > 0
    shown = CliRunner().invoke(cli, [*args, str(tmp_path / "text")]).output
    assert f"{review['entries']} entries, {review['causes']} causes" in shown


def test_the_output_narrows_to_one_shape_or_one_rule(org, result, tmp_path):
    site = _site(result, "run", ODATA_RULE)
    (brief,) = [b for b in result["briefs"] if site in b["sites"]]
    target = ("--target-inventory", str(org["root"] / "target"))
    one = _briefs(org["root"], tmp_path / "shape", "--shape", brief["id"], *target)
    assert one["briefs"] == [brief]
    ruled = _briefs(org["root"], tmp_path / "rule", "--rule", ODATA_RULE, *target)
    assert ruled["briefs"] == [b for b in result["briefs"] if ODATA_RULE in b["rules"]]
    assert ruled["index"]["narrowed_to"] == {"shape": None, "rule": ODATA_RULE}


@pytest.mark.parametrize("flag", ["--shape", "--rule"])
def test_a_shape_or_rule_no_brief_has_exits_1_and_writes_nothing(org, tmp_path, flag):
    res = CliRunner().invoke(cli, _args(org["root"], tmp_path / "b", flag, "nope"))
    assert res.exit_code == 1 and f"{flag} nope" in json.loads(res.stdout)["error"]
    assert not (tmp_path / "b").exists()


def test_an_xml_entry_gets_a_brief_for_its_component(tmp_path):
    """A form whose handlers cannot be placed has one entry, for the whole file."""
    broken = FORM.replace("<events>", "<!-- <Handler functionName='x' /> --><events>")
    _pipeline(tmp_path, ACCOUNT_JS, {}, forms={"Main": broken})
    found = _briefs(tmp_path, tmp_path / "b")
    (brief,) = [b for b in found["briefs"] if (b["component"] or "").startswith("form:")]
    assert brief["id"].startswith("component-") and brief["shape"] is None
    (site,) = brief["sites"]
    assert site["line"] is None and site["edit_file"]["in"] == "inventory"
    assert {r["kind"] for r in site["requirements"]} == {"form_script"}


def test_a_project_file_entry_gets_a_brief_for_its_assembly(tmp_path):
    World(tmp_path).run()
    found = _briefs(tmp_path, tmp_path / "b")
    (brief,) = [b for b in found["briefs"] if b["component"] == "plugin_assembly:Contoso.Client"]
    paths = {s["edit_file"].get("repo_path") or s["edit_file"]["path"] for s in brief["sites"]}
    assert paths == {"src/Contoso.Client/Contoso.Client.csproj"}


def _copy(org: dict, root: Path) -> Path:
    for name in ("inv", "out", "packages"):
        shutil.copytree(org["root"] / name, root / name)
    return root / "out" / "ledger.json"


def test_an_old_ledger_without_the_new_fields_reads_with_a_warning(org, tmp_path):
    path = _copy(org, tmp_path)
    ledger = json.loads(path.read_text(encoding="utf-8"))
    for entry in ledger["entries"]:
        for m in entry["manual_review"]:
            for new in ("id", "shape", "caused_by", "function", "library"):
                m.pop(new, None)
    path.write_text(json.dumps(ledger), encoding="utf-8")
    found = _briefs(tmp_path, tmp_path / "b")
    assert found["index"]["shapes"] == 0 and found["index"]["components"] > 0
    assert found["index"]["entries"] == sum(len(e["manual_review"]) for e in ledger["entries"])
    assert any("re-run `crm inventory convert`" in w for w in found["meta"]["warnings"])
    assert _site(found, "loadAccounts", ODATA_RULE)["callers"]
    assert all(b["converted_example"] is None for b in found["briefs"])


def test_a_patched_file_changed_by_hand_is_refused(org, tmp_path):
    path = _copy(org, tmp_path)
    for patched in path.parent.glob("*/*.patched.js"):
        patched.write_text("// changed\n", encoding="utf-8")
    res = CliRunner().invoke(cli, _args(tmp_path, tmp_path / "b"))
    assert res.exit_code == 1 and "patched_sha256" in json.loads(res.stdout)["error"]


@pytest.mark.parametrize("name", ["out/ledger.json", "packages/index.json"])
def test_an_input_made_from_another_inventory_is_refused(org, tmp_path, name):
    _copy(org, tmp_path)
    path = tmp_path / name
    data = json.loads(path.read_text(encoding="utf-8"))
    data["inventory"]["manifest_sha256"] = "0" * 64
    path.write_text(json.dumps(data), encoding="utf-8")
    res = CliRunner().invoke(cli, _args(tmp_path, tmp_path / "b"))
    assert res.exit_code == 1 and "another inventory" in json.loads(res.stdout)["error"]


@pytest.mark.parametrize("inside", ["inv", "out", "packages"])
def test_the_briefs_folder_may_not_sit_in_an_input(org, inside):
    res = CliRunner().invoke(cli, _args(org["root"], org["root"] / inside / "b"))
    assert res.exit_code == 1 and "is inside" in json.loads(res.stdout)["error"]


def test_the_markdown_page_holds_what_the_json_does(org, result):
    site = _site(result, "loadAccounts", ODATA_RULE)
    (row,) = [
        b
        for b, full in zip(result["index"]["briefs"], result["briefs"], strict=True)
        if site in full["sites"]
    ]
    page = (org["root"] / "briefs" / row["markdown"]).read_text(encoding="utf-8")
    for text in (
        site["function"]["text"],
        site["id"],
        f"{PAGE}, line 4, in `click` (call)",
        "form account / Main: onsave, without the execution context (line 4)",
        "table `AccountSet`: `accounts`",
        site["requirements"][0]["id"],
        "Already converted: `onLoad`",
    ):
        assert text in page
    assert page.count(site["function"]["text"]) == 1


def test_the_table_output_lists_the_briefs(org, tmp_path):
    args = _args(org["root"], tmp_path / "b")[1:]
    res = CliRunner().invoke(cli, args)
    assert res.exit_code == 0 and "unblocks" in res.output


def test_two_registrations_on_one_line_of_xml_are_two_entries(tmp_path):
    """One function on two events, with the form XML on one line: nothing but the order differs."""
    line = FORM.replace("\n", "").replace("onSave", "gone").replace("loadAccounts", "gone")
    run = _pipeline(tmp_path, ACCOUNT_JS, {}, forms={"Main": line})
    found = [m for m in _reviews(run) if m.get("function") == "gone"]
    first, second = found
    assert first["line"] == second["line"] and first["reason"] == second["reason"]
    assert second["caused_by"] == first["id"] != second["id"]
    assert "caused_by" not in first


def test_an_entry_that_is_a_cause_in_one_package_counts_as_one():
    """The form is in two packages, and only one of them holds the entry its own repeats."""
    root = ManualReview("form.xml", 1, FORM_RULE, "left", shape="shape-000000000000")
    caused = replace(root, caused_by="mr-0")
    entries = [
        Entry(p, "form", "k", FORM_RULE, "handler-context", "manual-review", manual_review=[m])
        for p, m in (("a", root), ("b", caused))
    ]
    counts = {"entries": 1, "causes": 1, "shapes": 1}
    for order in (entries, entries[::-1]):
        assert ConvertResult("0", tuple(order)).review_counts() == counts


def test_a_site_on_a_minified_line_shows_its_own_statement(tmp_path):
    js = "".join(
        f'function {name}(){{var u="{SVC}/{table}Set?$filter="+x;return ask(u)}}'
        for name, table in (("a", "Account"), ("b", "Lead"))
    )
    _pipeline(tmp_path, js, {})
    found = _briefs(tmp_path, tmp_path / "b")
    assert "AccountSet" in _site(found, "a", ODATA_RULE)["statement"]
    assert "LeadSet" in _site(found, "b", ODATA_RULE)["statement"]


@pytest.mark.parametrize(
    ("field", "value"),
    [("shape", "../escaped"), ("shape", 5), ("function", ["x"]), ("library", 5), ("id", 5)],
)
def test_a_malformed_ledger_field_is_refused_and_writes_nothing(org, tmp_path, field, value):
    path = _copy(org, tmp_path)
    ledger = json.loads(path.read_text(encoding="utf-8"))
    (first, *_) = [m for e in ledger["entries"] for m in e["manual_review"]]
    first[field] = value
    path.write_text(json.dumps(ledger), encoding="utf-8")
    before = {p.name for p in tmp_path.iterdir()}
    res = CliRunner().invoke(cli, _args(tmp_path, tmp_path / "b"))
    assert res.exit_code == 1 and "malformed" in json.loads(res.stdout)["error"]
    assert {p.name for p in tmp_path.iterdir()} == before


def test_a_handler_that_cannot_be_placed_leaves_its_flags_unknown(tmp_path):
    broken = FORM.replace("<events>", "<!-- <Handler functionName='x' /> --><events>")
    _pipeline(tmp_path, ACCOUNT_JS, {}, forms={"Main": broken})
    found = _briefs(tmp_path, tmp_path / "b")
    site = _site(found, "loadAccounts", ODATA_RULE)
    (row,) = site["registrations"]
    assert row["passes_execution_context"] is None and row["enabled"] is None
    (brief,) = [b for b in found["briefs"] if site in b["sites"]]
    page = (tmp_path / "b" / f"{brief['id']}.md").read_text(encoding="utf-8")
    assert "execution context not known" in page and "without the execution context" not in page


def _against_target(tmp_path: Path) -> dict:
    kinds = ("entity", "attribute", "relationship")
    _write(tmp_path / "target", "onprem", _target_records(), kinds)
    return _briefs(tmp_path, tmp_path / "b", "--target-inventory", str(tmp_path / "target"))


@pytest.mark.parametrize("before", ["?", "?$filter=x eq 1&", "(guid'1')?"])
def test_a_selected_column_the_target_lacks_is_listed(tmp_path, before):
    """``not_answered`` and not ``unknown``: the made-up target does not hold all of `account`."""
    js = f'function helper() {{\n  var u = "{SVC}/AccountSet{before}$select=Name,new_Gone";\n}}\n'
    _pipeline(tmp_path, js, {})
    rows = _site(_against_target(tmp_path), "helper", ODATA_RULE)["target_names"]["names"]
    assert {n["name"]: n["state"] for n in rows} == {
        "AccountSet": "found", "Name": "found", "new_Gone": "not_answered"
    }  # fmt: skip


@pytest.mark.parametrize(
    "code",
    [
        'get("/api/data/v9.0/contacts?$select=fullname"); open("account");',
        'Xrm.WebApi.retrieveRecord("account", id, "?$expand=primarycontactid($select=fullname)");',
        f'get("{SVC}/AccountSet?$select=new_nav/FullName&$expand=new_nav");',
        f'get("{SVC}/AccountSet?$select=Name,new_nav&$expand=new_nav");',
    ],
)
def test_a_name_of_another_table_is_not_reported_against_this_one(tmp_path, code):
    js = f"function helper() {{\n  {code}\n  return Xrm.Page.context.getUserRoles();\n}}\n"
    _pipeline(tmp_path, js, {})
    found = _against_target(tmp_path)
    rows = _site(found, "helper", ROLES_RULE)["target_names"]["names"]
    assert "account" in {n.get("logical_name") for n in rows}
    assert {n["name"].lower() for n in rows}.isdisjoint({"fullname", "new_nav"})


@pytest.mark.parametrize(
    ("diffs", "table"),
    [
        ({}, "account"),
        ({"lead": _diff_xml({"cmd.act": _call("act", "FirstPrimaryItemId")})}, "lead"),
    ],
)
def test_a_form_column_is_looked_up_in_the_table_of_its_registration(tmp_path, diffs, table):
    """A helper no event names takes the table of its library's forms; a ribbon's is its own."""
    js = (
        "function onLoad() { Xrm.Page.getAttribute('name'); }\n"
        "function act() {\n"
        "  Xrm.Page.getAttribute('new_missing').setValue(1);\n"
        "  return Xrm.Page.context.getUserRoles();\n}\n"
    )
    forms = {"Main": _xml(_event("onload", _handler("onLoad")))}
    _pipeline(tmp_path, js, diffs, forms=forms)
    found = _against_target(tmp_path)
    (row,) = _site(found, "act", ROLES_RULE)["target_names"]["names"]
    assert (row["name"], row["table"]) == ("new_missing", table)


def test_a_helper_of_a_library_two_tables_register_gets_no_guessed_table(tmp_path):
    js = (
        "function onLoad() { Xrm.Page.getAttribute('name'); }\n"
        "function onLead() { act(); }\n"
        "function act() {\n"
        "  Xrm.Page.getAttribute('new_missing').setValue(1);\n"
        "  return Xrm.Page.context.getUserRoles();\n}\n"
    )
    forms = {"Main": _xml(_event("onload", _handler("onLoad")))}
    ribbon: dict[str | None, str] = {
        "lead": _diff_xml({"cmd.lead": _call("onLead", "FirstPrimaryItemId")})
    }
    _pipeline(tmp_path, js, ribbon, forms=forms)
    site = _site(_against_target(tmp_path), "act", ROLES_RULE)
    assert site["target_names"] == {"status": "read", "names": []}


def test_a_form_site_names_the_script_that_holds_its_function(tmp_path):
    js = ACCOUNT_JS.replace('loadAccounts("x", 1);', "go();")
    diff: dict[str | None, str] = {
        "account": _diff_xml({"cmd.save": _call("onSave", "PrimaryControl")})
    }
    _pipeline(tmp_path, js, diff, forms={"Main": FORM})
    found = _briefs(tmp_path, tmp_path / "b")
    sites = [s for s in _sites(found) if s["kind"] != "web_resource" and s["range"]]
    assert sites
    site = sites[0]
    (brief,) = [b for b in found["briefs"] if site in b["sites"]]
    page = (tmp_path / "b" / f"{brief['id']}.md").read_text(encoding="utf-8")
    assert f"file of the function: `{site['range']['path']}`" in page


def test_an_assembly_lists_only_the_steps_that_run_it(tmp_path):
    """A process that runs both assemblies puts them, and so both their steps, in one package."""
    types = [f"Contoso.{name}|Contoso.{name}.Create" for name in ("Client", "Plugins")]
    step = {"primary_entity": "account", "stage": 20, "mode": 0, "message": "Create"}
    process = {"category": 0, "primary_entity": "account", "name": "Both", "activities": types}
    steps = [("step", {**step, "plugin_type": t, "name": t}) for t in types]
    World(tmp_path, more=[*steps, ("process", process)]).run()
    found = _briefs(tmp_path, tmp_path / "b")
    (brief,) = [b for b in found["briefs"] if b["component"] == "plugin_assembly:Contoso.Client"]
    members = {r["member"] for s in brief["sites"] for r in s["requirements"]}
    assert len(members) == 1 and "Contoso.Client" in members.pop()
