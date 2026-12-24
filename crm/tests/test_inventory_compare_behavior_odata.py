"""`crm inventory compare-behavior` over converted OData v2 calls, and its planted faults.

The scripts are made up. The converted ones come from the real `assess`, `packages` and `convert`
pipeline, so the harness loads the adapter convert wrote. Every case asserts on the command's
JSON output and on the files it wrote.
"""

# pyright: basic

from __future__ import annotations

import hashlib
import json
import shutil
import subprocess
from pathlib import Path

import pytest
from click.testing import CliRunner

from crm.cli import cli
from crm.core import inventory_assess as assess
from crm.core.inventory_packages import build_packages, write_packages
from crm.core.inventory_source_map import map_source
from crm.tests.test_inventory_convert import _record
from crm.tests.test_inventory_convert_odata import SVC, _target_records, _write

needs_node = pytest.mark.skipif(shutil.which("node") is None, reason="node is not installed")
KINDS = ("entity", "attribute", "relationship")
API = "/api/data/v9.0"
READ = f"""function load() {{
  var req = new XMLHttpRequest();
  req.open("GET", "{SVC}/AccountSet?$select=Name,Revenue,StatusCode,ParentCustomerId,CreatedOn"
    + "&$filter=substringof('a', Name) and StatusCode/Value eq 1&$orderby=Name desc&$top=2", false);
  req.setRequestHeader("Accept", "application/json");
  req.send();
  var rows = JSON.parse(req.responseText).d.results;
  for (var i = 0; i < rows.length; i++) {{
    alert(rows[i].Name + rows[i].Revenue.Value + rows[i].StatusCode.Value + rows[i].CreatedOn);
    if (rows[i].ParentCustomerId.Id) {{ alert(rows[i].ParentCustomerId.Name); }}
  }}
}}
"""
BY_KEY = f"""function one() {{
  var id = Xrm.Page.data.entity.getId();
  var req = new XMLHttpRequest();
  req.open("GET", "{SVC}/AccountSet(guid'" + id + "')?$select=Name", true);
  req.onreadystatechange = function () {{
    if (req.readyState !== 4 || req.status !== 200) {{ return; }}
    alert(JSON.parse(req.responseText).d.Name);
  }};
  req.send();
}}
"""
WRITES = f"""var body = {{ Name: "Acme", Revenue: {{ Value: "10.5" }}, StatusCode: {{ Value: 2 }},
  ParentCustomerId: {{ Id: "11111111-1111-1111-1111-111111111111", LogicalName: "account" }},
  new_OpenDate: "/Date(1577836800000)/" }};
function add() {{
  var req = new XMLHttpRequest();
  req.open("POST", "{SVC}/AccountSet", false);
  req.setRequestHeader("Accept", "application/json");
  req.send(JSON.stringify(body));
  if (req.status === 201) {{ alert(JSON.parse(req.responseText).d.AccountId); }}
}}
function change() {{
  var req = new XMLHttpRequest();
  req.open("POST", "{SVC}/AccountSet(guid'" + Xrm.Page.data.entity.getId() + "')", false);
  req.setRequestHeader("X-HTTP-Method", "MERGE");
  req.send(JSON.stringify(body));
  if (req.status === 204) {{ alert("changed"); }}
}}
function remove() {{
  var req = new XMLHttpRequest();
  req.open("POST", "{SVC}/AccountSet(guid'" + Xrm.Page.data.entity.getId() + "')", false);
  req.setRequestHeader("X-HTTP-Method", "DELETE");
  req.send();
  alert(req.status);
}}
"""
SCRIPTS = {"new_/read.js": READ, "new_/one.js": BY_KEY, "new_/writes.js": WRITES}


def _target(folder: Path, platform: str = "cloud", records=None) -> str:
    _write(folder, platform, _target_records() if records is None else records, KINDS)
    return str(folder)


@pytest.fixture(scope="module")
def run(tmp_path_factory: pytest.TempPathFactory) -> dict:
    """The output of the real pipeline over `SCRIPTS`."""
    root = tmp_path_factory.mktemp("odata-behavior")
    folder = root / "inv"
    folder.mkdir()
    records = [_record(name, text, folder) for name, text in SCRIPTS.items()]
    _write(folder, "crm2011", records, ("web_resource",))
    target = _target(root / "target")
    (root / "findings.json").write_text(
        assess.dump_findings(assess.assess(folder, "online")), encoding="utf-8"
    )
    (root / "repo").mkdir()
    findings = assess.read_findings(root / "findings.json")
    built = build_packages(folder, map_source(folder, root / "repo"), None, findings)
    write_packages(built, root / "packages")
    args = ["--json", "inventory", "convert", str(folder), "--target-inventory", target]
    args += ["--findings", str(root / "findings.json"), "--packages", str(root / "packages")]
    res = CliRunner().invoke(cli, [*args, "--out", str(root / "out")])
    assert res.exit_code == 0, res.output
    ledger = json.loads((root / "out" / "ledger.json").read_text(encoding="utf-8"))
    assert {e["status"] for e in ledger["entries"]} == {"patched"}
    return {"root": root, "folder": folder, "out": root / "out", "target": target, "ledger": ledger}


def _compare(run: dict, out: Path, *flags: str, convert_out: Path | None = None):
    args = ["--json", "inventory", "compare-behavior", str(run["folder"])]
    args += ["--convert", str(convert_out or run["out"]), "--out", str(out), *flags]
    return CliRunner().invoke(cli, args)


def _scripts(res) -> dict[str, dict]:
    return {s["name"]: s for s in json.loads(res.stdout)["data"]["scripts"]}


def _states(script: dict) -> dict[str, str]:
    return {f["name"]: f["state"] for f in script["functions"]}


def _by_hand(root: Path, original: str, edited: str, *flags: str, target: str | None = "cloud"):
    """Compare two texts; *target* is the platform of the made-up target inventory."""
    (root / "a.js").write_text(original, encoding="utf-8")
    (root / "b.js").write_text(edited, encoding="utf-8")
    args = ["--json", "inventory", "compare-behavior", "--original", str(root / "a.js")]
    args += ["--edited", str(root / "b.js"), "--out", str(root / "out")]
    if target is not None:
        args += ["--target-inventory", _target(root / "target", target)]
    return CliRunner().invoke(cli, [*args, *flags])


def _one(res) -> dict:
    (script,) = _scripts(res).values()
    return script


@needs_node
def test_a_converted_read_whose_caller_sees_the_same_shape_reads_equal(run, tmp_path):
    res = _compare(run, tmp_path / "out", "--target-inventory", run["target"])
    assert res.exit_code == 0, res.output
    scripts = _scripts(res)
    assert _states(scripts["new_/read.js"]) == {"load": "equal"}, scripts["new_/read.js"]
    assert _states(scripts["new_/one.js"]) == {"one": "equal"}, scripts["new_/one.js"]


@needs_node
def test_converted_writes_are_compared_by_the_record_change(run, tmp_path):
    res = _compare(run, tmp_path / "out", "--target-inventory", run["target"])
    script = _scripts(res)["new_/writes.js"]
    assert _states(script) == {"add": "equal", "change": "equal", "remove": "equal"}, script
    evidence = json.loads((tmp_path / "out" / script["evidence"]["path"]).read_text("utf-8"))
    runs = {t["name"]: t["runs"][0] for t in evidence["traces"]}
    changes = {"name": "Acme", "revenue": 10.5, "statuscode": 2, "new_opendate": "2020-01-01"}
    for name, what in (("add", "OData create of account"), ("change", "OData update of account")):
        for side in ("original", "edited"):
            effect = runs[name][side][0]
            assert effect["what"] == what
            assert effect["args"][0]["change"].items() >= changes.items()
    assert runs["remove"]["edited"][0]["what"] == "OData delete of account"


@needs_node
@pytest.mark.parametrize(
    ("old", "new"),
    [
        ("$select=name,", "$select=nam,"),
        ("$select=name,revenue", "$select=name"),
        ("contains(name", "contains(createdon"),
        ("$orderby=name desc", "$orderby=name asc"),
        ("statuscode eq 1", "statuscode eq 2"),
        ("$top=2", "$top=1"),
        ("/accounts?", "/leads?"),
        ("/accounts?", "/account?"),
        ("CrmODataV2.open(req, ", "req.open("),
        ("rows[i].Name +", "rows[i].name +"),
    ],
)
def test_a_wrong_name_or_option_in_the_converted_read_reads_different(run, tmp_path, old, new):
    entry = next(e for e in run["ledger"]["entries"] if e["name"] == "new_/read.js")
    patched = run["out"] / entry["files"]["patched"]
    text = patched.read_text(encoding="utf-8")
    assert old in text
    shutil.copy(patched.parent / "crm-odata-v2-adapter.js", tmp_path)
    res = _by_hand(tmp_path, READ, text.replace(old, new))
    assert res.exit_code == 1, res.output
    assert _states(_one(res)) == {"load": "different"}


@needs_node
@pytest.mark.parametrize(
    ("old", "new"),
    [
        ('Name: "Acme"', 'Name: "Acne"'),
        ('"10.5"', '"10.6"'),
        ("Value: 2", "Value: 3"),
        ("111111111111", "111111111112"),
        ('LogicalName: "account"', 'LogicalName: "lead"'),
        ("1577836800000", "1577923200000"),
        ("  Name:", "  Bogus:"),
        ('"PATCH"', '"POST"'),
    ],
)
def test_a_wrong_change_in_the_converted_write_reads_different(run, tmp_path, old, new):
    entry = next(e for e in run["ledger"]["entries"] if e["name"] == "new_/writes.js")
    patched = run["out"] / entry["files"]["patched"]
    text = patched.read_text(encoding="utf-8").replace("{ Name:", "{\n  Name:")
    assert old in text
    shutil.copy(patched.parent / "crm-odata-v2-adapter.js", tmp_path)
    res = _by_hand(tmp_path, WRITES, text.replace(old, new))
    assert res.exit_code == 1, res.output
    assert "different" in _states(_one(res)).values()


def test_without_a_target_inventory_an_odata_edit_is_not_covered(run, tmp_path):
    scripts = _scripts(_compare(run, tmp_path / "out"))
    for script in scripts.values():
        assert script["status"] == "not_covered" and script["functions"] == []
        assert "OData" in script["reason"] and "--target-inventory" in script["reason"]


def test_a_target_with_no_entity_set_names_leaves_an_odata_edit_not_covered(tmp_path):
    records = _target_records()
    for r in records:
        r.fields.pop("entity_set_name", None)
    target = _target(tmp_path / "bare", records=records)
    edited = READ.replace("req.open(", "CrmODataV2.open(req, ")
    res = _by_hand(tmp_path, READ, edited, "--target-inventory", target, target=None)
    script = _one(res)
    assert script["status"] == "not_covered" and "no entity set names" in script["reason"]


KEYED = f"{SVC}/AccountSet(guid'\" + id + \"')?$select=Name"
XHR = f"""function f(id) {{
  var r = new XMLHttpRequest();
  r.open("GET", "{KEYED}", true);
  r.onreadystatechange = function () {{
    if (r.readyState === 4 && r.status === 200) {{ alert(JSON.parse(r.responseText).d.Name); }}
  }};
  r.send();
}}"""
CLIENT_API = """function f(id) {
  Xrm.WebApi.retrieveRecord("account", id, "?$select=name").then(
    function (row) { alert(row.name); }, function () {});
}"""
FETCH = f"""function f(id) {{
  fetch("https://internalcrm.contoso.local/Contoso{API}/accounts(" + id + ")?$select=name")
    .then(function (r) {{ if (!r.ok) {{ throw r; }} return r.json(); }})
    .then(function (row) {{ alert(row.name); }}, function () {{}});
}}"""


@needs_node
@pytest.mark.parametrize("edited", [CLIENT_API, FETCH.replace("+ id", "+ id.slice(1, -1)")])
def test_a_request_moved_by_hand_to_another_api_is_compared(tmp_path, edited):
    script = _one(_by_hand(tmp_path, XHR, edited))
    assert _states(script) == {"f": "equal"}, script


@needs_node
@pytest.mark.parametrize(
    ("old", "new"),
    [("=name", "=nam"), ("row.name", "row.Name"), ('"account"', '"accounts"'), (" id,", ' "1",')],
)
def test_a_wrong_name_in_a_client_api_call_reads_different(tmp_path, old, new):
    assert old in CLIENT_API
    res = _by_hand(tmp_path, XHR, CLIENT_API.replace(old, new))
    assert res.exit_code == 1 and _states(_one(res)) == {"f": "different"}


@needs_node
def test_an_address_that_loses_the_organization_reads_different(tmp_path):
    """On-premises the path before the endpoint names it."""
    server = XHR.replace(f'"{SVC}', f'Xrm.Page.context.getClientUrl() + "{SVC}')
    kept = server.replace("r.open(", "CrmODataV2.open(r, ").replace(
        KEYED, f'{API}/accounts(" + id + ")?$select=name'
    )
    assert server != XHR and kept != server
    (tmp_path / "kept").mkdir()
    assert _states(_one(_by_hand(tmp_path / "kept", server, kept))) == {"f": "equal"}
    lost = kept.replace("Xrm.Page.context.getClientUrl() + ", "")
    assert _states(_one(_by_hand(tmp_path, server, lost))) == {"f": "different"}


AJAX = f"""function f(id) {{
  $.ajax({{ url: "{KEYED}", success: function (d) {{ alert("done"); }} }});
}}"""
AJAX_NOW = AJAX.replace(
    KEYED, f'{API}/accounts(" + String(id).replace(/[{{}}]/g, "") + ")?$select=name'
)
FROM_ELSEWHERE = f"""function f() {{
  var r = new XMLHttpRequest();
  r.open("POST", "{SVC}/AccountSet", true);
  r.send(JSON.stringify(theBodyOfAnotherScript));
}}"""
FROM_ELSEWHERE_NOW = FROM_ELSEWHERE.replace(
    f'r.open("POST", "{SVC}/AccountSet"', f'CrmODataV2.open(r, "POST", "{API}/accounts"'
)
EXPAND = XHR.replace("=Name", "=Name&$expand=Account_Contacts")


@needs_node
@pytest.mark.parametrize(
    ("original", "edited", "why"),
    [
        (FROM_ELSEWHERE, FROM_ELSEWHERE_NOW, "the body is not a JSON object"),
        (AJAX, AJAX_NOW, "to other code, whose answer the run does not give"),
        (EXPAND, CLIENT_API, "the query option $expand is not one this run reads"),
        (XHR.replace("=Name", "=Bogus"), CLIENT_API, "Bogus is not a column of account"),
        (XHR.replace("AccountSet", "FooSet"), CLIENT_API, "FooSet is not a table"),
        (
            XHR.replace("AccountSet(guid'\" + id", "AccountSet(guid'x\" + id"),
            CLIENT_API,
            "holds no id",
        ),
    ],
    ids=["unknown-body", "other-code", "option", "column", "table", "never-valid"],
)
def test_a_request_the_run_cannot_judge_is_not_exercised_with_the_reason(
    tmp_path, original, edited, why
):
    res = _by_hand(tmp_path, original, edited)
    (row,) = _one(res)["functions"]
    assert res.exit_code == 0 and row["state"] == "not_exercised", row
    assert why in row["reason"]


@needs_node
def test_a_wrong_name_in_an_address_other_code_gets_reads_different(tmp_path):
    res = _by_hand(tmp_path, AJAX, AJAX_NOW.replace("=name", "=nam"))
    assert res.exit_code == 1 and _states(_one(res)) == {"f": "different"}


FORM_WRITE = f"""function save() {{
  var form = Xrm.Page;
  var body = {{
    Name: form.getAttribute("name").getValue(),
    StatusCode: {{ Value: form.getAttribute("statuscode").getValue() }}
  }};
  var r = new XMLHttpRequest();
  r.open("POST", "{SVC}/AccountSet", false);
  r.send(JSON.stringify(body));
  alert(r.status);
}}"""


@needs_node
def test_a_write_of_form_values_is_compared_with_values_of_each_columns_type(tmp_path):
    """The input sets that give every column one kind of value never make a body v2 accepts."""
    edited = FORM_WRITE.replace(
        f'r.open("POST", "{SVC}/AccountSet"', f'CrmODataV2.open(r, "POST", "{API}/accounts"'
    )
    (row,) = _one(_by_hand(tmp_path, FORM_WRITE, edited))["functions"]
    assert row["state"] == "equal" and "is no status" in row["stopped"], row


@needs_node
def test_the_adapter_shifts_no_offset_of_the_code_that_never_ran(run, tmp_path):
    script = _scripts(_compare(run, tmp_path / "out", "--target-inventory", run["target"]))
    evidence = tmp_path / "out" / script["new_/read.js"]["evidence"]["path"]
    never = json.loads(evidence.read_text(encoding="utf-8"))["unreached"]
    assert never == {"original": [], "edited": []}


def _tree(folder: Path) -> dict[str, str]:
    files = (p for p in sorted(folder.rglob("*")) if p.is_file())
    return {str(p): hashlib.sha256(p.read_bytes()).hexdigest() for p in files}


@needs_node
def test_planted_faults_are_counted_per_script_and_never_written(run, tmp_path):
    before = _tree(run["out"])
    out = tmp_path / "out"
    res = _compare(run, out, "--target-inventory", run["target"], "--plant-faults")
    assert res.exit_code == 0, res.output
    scripts = _scripts(res)
    for script in scripts.values():
        faults = script["faults"]
        assert faults["planted"] == faults["caught"] + len(faults["missed"]) > 5
        assert faults["share"] == round(faults["caught"] / faults["planted"], 3)
        for missed in faults["missed"]:
            assert missed["line"] and missed["kind"] and missed["code"] and missed["why"]
        assert "equal" in _states(script).values()
    total = json.loads(res.stdout)["data"]["faults"]
    assert total["planted"] == sum(s["faults"]["planted"] for s in scripts.values())
    assert _tree(run["out"]) == before
    for edited in out.rglob("edited.js"):
        assert hashlib.sha256(edited.read_bytes()).hexdigest() in {
            s["edited_sha256"] for s in scripts.values()
        }
    kinds = {f["kind"] for c in json.loads((out / "cases.json").read_text("utf-8"))["scripts"]
             for f in c["faults"]}  # fmt: skip
    assert {"wrong name", "changed text", "changed number", "call left out"} <= kinds


@needs_node
def test_a_missed_fault_is_listed_with_its_line_and_the_reason(tmp_path):
    text = """function f() {
  alert("said");
  if (window.never === "é𝒳") { alert("unsaid"); }
  var unused = 5;
  console.log("quiet");
}"""
    res = _by_hand(tmp_path, text, text, "--plant-faults", target=None)
    faults = _one(res)["faults"]
    assert res.exit_code == 0 and faults["not_tried"] == 0
    missed = {(m["line"], m["kind"], m["code"]): m["why"] for m in faults["missed"]}
    assert missed == {
        (3, "changed text", '"é𝒳"'): "no recorded effect changed",
        (3, "changed text", '"unsaid"'): "this code never ran",
        (3, "call left out", 'alert("unsaid")'): "this code never ran",
        (4, "changed number", "5"): "no recorded effect changed",
    }
    assert faults["caught"] == 3


@needs_node
def test_no_fault_is_planted_where_a_function_already_reads_different(tmp_path):
    res = _by_hand(tmp_path, "function f() { alert(1); }", "function f() { alert(2); }",
                   "--plant-faults", target=None)  # fmt: skip
    faults = _one(res)["faults"]
    assert res.exit_code == 1 and faults["planted"] == 0 and faults["not_tried"] == 2
    assert "reads different" in faults["reason"]


@needs_node
def test_the_table_lists_the_missed_faults(tmp_path):
    (tmp_path / "a.js").write_text("function f() { alert(1); var b = 5; }", encoding="utf-8")
    args = ["inventory", "compare-behavior", "--original", str(tmp_path / "a.js")]
    args += ["--edited", str(tmp_path / "a.js"), "--out", str(tmp_path / "out"), "--plant-faults"]
    res = CliRunner().invoke(cli, args, env={"COLUMNS": "300"})
    assert res.exit_code == 0 and "missed_fault" in res.output
    assert "2 of 3" in res.output and "now (5 + 1): no recorded effect changed" in res.output


def test_an_adapter_call_on_a_table_with_no_schema_names_is_not_covered(tmp_path):
    """Made up from such a target, the adapter would answer with names no caller reads."""
    original = READ.replace("AccountSet", "LeadSet")
    edited = f'function load() {{ CrmODataV2.open(req, "GET", "{API}/leads?$select=subject"); }}'
    script = _one(_by_hand(tmp_path, original, edited))
    assert script["status"] == "not_covered" and "schema names" in script["reason"]


def test_a_changed_adapter_is_refused(run, tmp_path):
    copy = tmp_path / "convert"
    shutil.copytree(run["out"], copy)
    next(copy.rglob("crm-odata-v2-adapter.js")).write_text("changed", encoding="utf-8")
    out = tmp_path / "out"
    res = _compare(run, out, "--target-inventory", run["target"], convert_out=copy)
    assert res.exit_code == 1 and not out.exists()
    assert "crm-odata-v2-adapter.js does not match" in json.loads(res.stdout)["error"]


@pytest.mark.parametrize("package", [[], {}, None, "other"])
def test_a_ledger_entry_with_no_usable_package_is_refused(run, tmp_path, package):
    out = tmp_path / "convert"
    shutil.copytree(run["out"], out)
    ledger = json.loads((out / "ledger.json").read_text(encoding="utf-8"))
    for entry in ledger["entries"]:
        entry["package"] = package
    (out / "ledger.json").write_text(json.dumps(ledger), encoding="utf-8")
    flags = ("--target-inventory", run["target"])
    res = _compare(run, tmp_path / "out", *flags, convert_out=out)
    assert res.exit_code == 1, res.output
    assert "no adapter for the package" in json.loads(res.stdout)["error"]


@needs_node
def test_the_folder_runs_on_another_machine_with_its_target_and_adapter(run, tmp_path):
    _compare(run, tmp_path / "out", "--target-inventory", run["target"])
    first = json.loads((tmp_path / "out" / "behavior.json").read_text(encoding="utf-8"))
    (tmp_path / "out").rename(tmp_path / "moved")
    argv = ["node", str(tmp_path / "moved" / "harness.cjs")]
    done = subprocess.run(argv, check=False, capture_output=True)
    assert done.returncode == 0, done.stderr
    assert json.loads((tmp_path / "moved" / "behavior.json").read_text(encoding="utf-8")) == first


GUID = "11111111-1111-1111-1111-111111111111"


def _sent(method: str, address: str, *headers: str, body: str = "", call: str = "r.open(") -> str:
    """A function that sends one synchronous request and shows its status."""
    lines = [f"  r.setRequestHeader({h});" for h in headers]
    return "\n".join(
        [
            "function f() {",
            "  var r = new XMLHttpRequest();",
            f'  {call}"{method}", "{address}", false);',
            *lines,
            f"  r.send({body});",
            "  alert(r.status);",
            "}",
        ]
    )


LIST = f"""function f() {{
  var r = new XMLHttpRequest();
  r.open("GET", "{SVC}/AccountSet?$select=Name", true);
  r.onload = function () {{
    if (r.status === 200) {{ alert(JSON.parse(r.responseText).d.results.length); }}
  }};
  r.send();
}}"""
BIND = f'"pc_account@odata.bind": "/accounts({GUID})"'
BINDS = f'"pc_lead@odata.bind": "/leads({GUID})", {BIND}'


def _many(rest: str = "", api: str = "WebApi") -> str:
    call = f'Xrm.{api}.retrieveMultipleRecords("account", "?$select=name"{rest})'
    done = "function (r) { alert(r.entities.length); }, function () {}"
    return f"function f() {{ {call}.then({done}); }}"


@needs_node
@pytest.mark.parametrize(
    ("original", "edited"),
    [
        (_many(", 50"), _many(", 1")),
        (_many(), _many(api="WebApi.offline")),
        (_sent("GET", f"{API}/accounts"), _sent("GET", "/api/data/v9.2/accounts")),
        (
            _sent("POST", f"{API}/accounts", body=f"'{{{BINDS}}}'"),
            _sent("POST", f"{API}/accounts", body=f"'{{{BIND}}}'"),
        ),
        (
            _sent("POST", f"{API}/accounts", body='\'{"name": "a"}\''),
            _sent("POST", f"{API}/accounts", body='\'{"name": "a", "name@odata.type": "x"}\''),
        ),
    ],
    ids=["page-size", "offline", "version", "bind", "annotation"],
)
def test_a_change_between_two_web_api_requests_reads_different(tmp_path, original, edited):
    """A target inventory hides nothing that the run sees without one."""
    res = _by_hand(tmp_path, original, edited)
    assert res.exit_code == 1 and _states(_one(res)) == {"f": "different"}, res.output


@needs_node
@pytest.mark.parametrize(
    ("original", "edited"),
    [
        (
            _sent("GET", f"{SVC}/AccountSet?$select=Name"),
            _sent("GET", f"{API}/accounts?$select=name", '"Prefer", "odata.maxpagesize=1"'),
        ),
        (
            _sent("GET", f"{SVC}/AccountSet?$select=Name"),
            _sent("GET", "/api/data/v1.0/accounts?$select=name"),
        ),
        (
            LIST,
            _many(", 1"),
        ),
        (
            _sent("GET", f"{SVC}/AccountSet?$top=2"),
            _sent("GET", f"{API}/accounts?$top=2&$select=name"),
        ),
        (
            _sent("GET", f"{SVC}/AccountSet(guid'{{{GUID}}}')?$select=Name"),
            _sent("GET", f"{API}/accounts({{{GUID}}})?$select=name"),
        ),
        (
            _sent(
                "POST",
                f"{SVC}/AccountSet(guid'{GUID}')",
                '"X-HTTP-Method", "MERGE"',
                body='\'{"Name": "a"}\'',
            ),
            _sent(
                "PATCH",
                f"{API}/accounts({GUID})",
                '"If-Match", "*"',
                '"X-HTTP-Method", "DELETE"',
                body='\'{"name": "a"}\'',
            ),
        ),
        (
            _sent(
                "POST",
                f"{SVC}/AccountSet",
                body=f'\'{{"ParentCustomerId": {{"Id": "{GUID}", "LogicalName": "account"}}}}\'',
            ),
            _sent(
                "POST",
                f"{API}/accounts",
                '"Prefer", "return=representation"',
                body=f"'{{{BINDS}}}'",
            ),
        ),
    ],
    ids=["page-size", "version", "client-api-page", "narrower", "braces", "method", "two-binds"],
)
def test_a_converted_request_that_asks_for_something_else_reads_different(
    tmp_path, original, edited
):
    res = _by_hand(tmp_path, original, edited)
    assert res.exit_code == 1 and _states(_one(res)) == {"f": "different"}, res.output


@needs_node
@pytest.mark.parametrize(
    ("original", "edited"),
    [
        (LIST, _many()),
        (
            _sent(
                "POST",
                f"{SVC}/AccountSet",
                body=f'\'{{"ParentCustomerId": {{"Id": "{GUID}", "LogicalName": "account"}}}}\'',
            ),
            _sent(
                "POST",
                f"{API}/accounts",
                '"Prefer", "return=representation"',
                body=f"'{{{BIND}}}'",
            ),
        ),
    ],
    ids=["client-api-page", "two-binds"],
)
def test_the_right_twin_of_those_requests_reads_equal(tmp_path, original, edited):
    """Without it, a wrong twin could read `different` for another reason."""
    assert _states(_one(_by_hand(tmp_path, original, edited))) == {"f": "equal"}


@needs_node
def test_a_braced_id_is_sent_without_its_braces_by_the_adapter(tmp_path):
    """`getId()` returns braces, v2 took them, and the Web API answers 400 to a braced key."""
    original = _sent("GET", f"{SVC}/AccountSet(guid'{{{GUID}}}')?$select=Name")
    edited = _sent("GET", f"{API}/accounts({{{GUID}}})?$select=name", call="CrmODataV2.open(r, ")
    assert _states(_one(_by_hand(tmp_path, original, edited))) == {"f": "equal"}


TWICE = f"""function f() {{
  var a = new XMLHttpRequest();
  a.open("GET", "{SVC}/AccountSet?$select=Name", false);
  a.send();
  var b = new XMLHttpRequest();
  b.open("GET", "{SVC}/AccountSet(guid'" + window.name + "')?$select=Name", false);
  b.send();
  alert("saved");
}}"""


@needs_node
def test_a_refused_request_is_not_hidden_by_another_one_to_the_same_table(tmp_path):
    edited = (
        TWICE.replace(f"{SVC}/AccountSet?$select=Name", f"{API}/accounts?$select=name")
        .replace(f"{SVC}/AccountSet(guid'", f"{API}/accounts(")
        .replace("')?$select=Name", ")?$select=nam")
        .replace("saved", "deleted")
    )
    (row,) = _one(_by_hand(tmp_path, TWICE, edited))["functions"]
    assert row["state"] == "not_exercised" and "holds no id" in row["reason"], row


@needs_node
def test_a_wrong_write_made_from_parameters_reads_different(tmp_path):
    """The typed inputs give a parameter named like a column a value of that column's type."""
    body = "JSON.stringify({ Name: name, StatusCode: { Value: statuscode } })"
    original = _sent("POST", f"{SVC}/AccountSet", body=body).replace("f()", "f(name, statuscode)")
    edited = original.replace(
        f'r.open("POST", "{SVC}/AccountSet"', f'CrmODataV2.open(r, "POST", "{API}/accounts"'
    )
    (tmp_path / "right").mkdir()
    assert _states(_one(_by_hand(tmp_path / "right", original, edited))) == {"f": "equal"}
    wrong = edited.replace("Name: name", 'Name: name ? "WRONG" : name')
    assert _states(_one(_by_hand(tmp_path, original, wrong))) == {"f": "different"}


ADAPTED = f"""function f(id) {{
  Xrm.Page.ui.close();
  var r = new XMLHttpRequest();
  CrmODataV2.open(r, "GET", "{API}/accounts(" + id + ")?$select=name", false);
  r.send();
  alert(JSON.parse(r.responseText).d.Name);
}}"""


def test_a_script_that_already_calls_the_adapter_needs_a_target_with_names(tmp_path):
    records = _target_records()
    for r in records:
        r.fields.pop("entity_set_name", None)
    target = _target(tmp_path / "bare", records=records)
    edited = ADAPTED.replace("d.Name", "d.Wrong")
    script = _one(_by_hand(tmp_path, ADAPTED, edited, "--target-inventory", target, target=None))
    assert script["status"] == "not_covered" and "no entity set names" in script["reason"]


@needs_node
@pytest.mark.parametrize(
    ("old", "new", "why"),
    [("accounts(", "contacts(", "contacts"), ("=name", "=name&$expand=x", "$expand")],
    ids=["table", "option"],
)
def test_an_unchanged_adapter_call_the_run_cannot_answer_is_not_exercised(tmp_path, old, new, why):
    original = ADAPTED.replace(old, new)
    edited = original.replace("d.Name", "d.Wrong")
    (row,) = _one(_by_hand(tmp_path, original, edited))["functions"]
    assert row["state"] == "not_exercised" and why in row["reason"], row


@needs_node
def test_an_adapter_call_whose_table_the_text_does_not_spell_out_is_not_exercised(tmp_path):
    original = _sent("GET", f"{SVC}/LeadSet?$select=Subject")
    edited = f'var base = "{API}/";\n' + _sent("GET", "leads?$select=subject").replace(
        'r.open("GET", ', 'CrmODataV2.open(r, "GET", base + '
    )
    (row,) = _one(_by_hand(tmp_path, original, edited))["functions"]
    assert row["state"] == "not_exercised" and "schema names" in row["reason"], row


def _in_two_folders(tmp_path, *beside: str):
    """Compare a right hand edit, with the text "broken" as the adapter in each folder named."""
    for name, text in (
        ("original", XHR),
        ("edited", XHR.replace("r.open(", "CrmODataV2.open(r, ")),
    ):
        (tmp_path / name).mkdir()
        text = (
            text.replace(KEYED, f'{API}/accounts(" + id + ")?$select=name')
            if name == "edited"
            else text
        )
        (tmp_path / name / "a.js").write_text(text, encoding="utf-8")
    for n, name in enumerate(beside):
        throws = (
            f'window.CrmODataV2 = {{ open: function () {{ throw new Error("broken {n}"); }} }};'
        )
        (tmp_path / name / "crm-odata-v2-adapter.js").write_text(throws, encoding="utf-8")
    args = ["--json", "inventory", "compare-behavior", "--out", str(tmp_path / "out")]
    args += ["--original", str(tmp_path / "original" / "a.js")]
    args += ["--edited", str(tmp_path / "edited" / "a.js")]
    return CliRunner().invoke(cli, [*args, "--target-inventory", _target(tmp_path / "target")])


@needs_node
@pytest.mark.parametrize("folder", ["original", "edited"])
def test_the_adapter_beside_either_version_is_the_one_that_runs(tmp_path, folder):
    assert _states(_one(_in_two_folders(tmp_path, folder))) == {"f": "different"}


def test_two_different_adapters_are_not_covered(tmp_path):
    script = _one(_in_two_folders(tmp_path, "original", "edited"))
    assert script["status"] == "not_covered" and "differ" in script["reason"]


@needs_node
def test_a_lookup_part_in_a_select_is_not_exercised_and_no_crash(tmp_path):
    original = _sent("GET", f"{SVC}/AccountSet?$select=ParentCustomerId/Id")
    edited = _sent("GET", f"{API}/accounts?$select=_parentcustomerid_value")
    (row,) = _one(_by_hand(tmp_path, original, edited))["functions"]
    assert row["state"] == "not_exercised" and "ParentCustomerId/Id" in row["reason"], row


@needs_node
def test_a_wrong_name_reads_different_when_the_original_request_cannot_be_read(tmp_path):
    res = _by_hand(tmp_path, EXPAND, CLIENT_API.replace("=name", "=nam"))
    assert res.exit_code == 1 and _states(_one(res)) == {"f": "different"}


@needs_node
def test_a_fault_in_a_destructuring_key_costs_no_other_fault(tmp_path):
    """No key of a pattern is a fault, and a method's numeric key is one that does not load."""
    text = """function f() {
  var {1: a} = ["x", "y"], b = { 2() { alert(a); } };
  for (var k in b) { b[k](); }
}"""
    faults = _one(_by_hand(tmp_path, text, text, "--plant-faults", target=None))["faults"]
    assert "reason" not in faults and (faults["planted"], faults["caught"]) == (4, 3), faults
    assert [m["code"] for m in faults["missed"]] == ['"x"'] and faults["not_tried"] == 1


@needs_node
@pytest.mark.parametrize(
    ("old", "new"),
    [
        (
            f"{SVC}/AccountSet?$select=Name&$filter=substringof('a',Name) eq true",
            f"{API}/accounts?$select=name&$filter=contains(name,'a')",
        ),
        (f"/{SVC}/AccountSet?$select=Name", f"{API}/accounts?$select=name"),
    ],
    ids=["function", "slash"],
)
def test_another_spelling_of_the_same_request_reads_equal(tmp_path, old, new):
    server = 'Xrm.Page.context.getClientUrl() + "'
    original, edited = (_sent("GET", a).replace('"GET", "', f'"GET", {server}') for a in (old, new))
    assert _states(_one(_by_hand(tmp_path, original, edited))) == {"f": "equal"}


def _then(call: str, shows: str) -> str:
    return f"function f() {{ {call}.then(function (r) {{ alert({shows}); }}, function () {{}}); }}"


@needs_node
@pytest.mark.parametrize(
    "call",
    [
        'Xrm.WebApi.retrieveMultipleRecords("account", "?fetchXml=<fetch/>")',
        f'fetch("{API}/accounts?$expand=x")',
    ],
    ids=["client-api", "fetch"],
)
def test_the_callback_of_an_unchanged_request_the_run_cannot_read_still_runs(tmp_path, call):
    res = _by_hand(
        tmp_path, _then(call, 'r.ok !== false && "a"'), _then(call, 'r.ok !== false && "b"')
    )
    assert res.exit_code == 1 and _states(_one(res)) == {"f": "different"}


@needs_node
@pytest.mark.parametrize("second", ["LeadSet", "AccountSet"])
def test_a_refused_request_is_not_hidden_by_another_one_from_the_same_line(tmp_path, second):
    choice = f"""function f() {{
  var all = Xrm.Page.getAttribute("name").getValue() === null;
  var r = new XMLHttpRequest();
  var one = "{SVC}/{second}(guid'x')?$select=Name";
  r.open("GET", all ? "{SVC}/AccountSet?$select=Name" : one, true);
  r.send();
  alert(all ? "all" : "one");
}}"""
    edited = choice.replace(f"{SVC}/AccountSet?$select=Name", f"{API}/accounts?$select=name")
    edited = edited.replace(f"{SVC}/{second}(guid'x')", f"{API}/nothing(x)").replace(
        '"one"', '"two"'
    )
    (row,) = _one(_by_hand(tmp_path, choice, edited))["functions"]
    assert row["state"] == "not_exercised" and "holds no id" in row["reason"], row


@needs_node
@pytest.mark.parametrize(
    ("old", "new"),
    [("AccountSet?$select=new_Foo", "accounts?$select=new_foo"), ("ContactSet", "contacts")],
    ids=["column", "table"],
)
def test_a_name_that_only_the_target_inventory_lacks_is_not_exercised(tmp_path, old, new):
    original, edited = _sent("GET", f"{SVC}/{old}"), _sent("GET", f"{API}/{new}")
    (row,) = _one(_by_hand(tmp_path, original, edited))["functions"]
    assert row["state"] == "not_exercised" and "target inventory" in row["reason"], row


@needs_node
@pytest.mark.parametrize("name", ["statuscode eq 1", "nam eq 1", "contains(nam,'a')"])
def test_a_wrong_filter_column_reads_different_when_the_original_cannot_be_read(tmp_path, name):
    original = _sent("GET", f"{SVC}/AccountSet?$expand=x&$filter=StatusCode/Value eq 1")
    edited = _sent("GET", f"{API}/accounts?$filter={name}")
    state = {"statuscode eq 1": "not_exercised"}.get(name, "different")
    assert _states(_one(_by_hand(tmp_path, original, edited))) == {"f": state}


@needs_node
@pytest.mark.parametrize("name", ["nam", "Name"])
def test_a_wrong_column_in_a_body_reads_different_when_the_original_cannot_be_read(tmp_path, name):
    original = _sent("POST", f"{SVC}/AccountSet", body='\'{"Name": "a", "Other": 1}\'')
    edited = _sent("POST", f"{API}/accounts", body=f'\'{{"{name}": "a", "other": 1}}\'')
    assert _states(_one(_by_hand(tmp_path, original, edited))) == {"f": "different"}


@needs_node
def test_the_adapter_that_convert_wrote_answers_a_table_with_no_schema_names(run, tmp_path):
    shutil.copy(next(run["out"].rglob("crm-odata-v2-adapter.js")), tmp_path)
    original = _sent("GET", f"{SVC}/LeadSet?$select=Subject")
    edited = _sent("GET", f"{API}/leads?$select=subject", call="CrmODataV2.open(r, ")
    assert _states(_one(_by_hand(tmp_path, original, edited))) == {"f": "equal"}


@needs_node
def test_a_customer_cleared_through_both_navigation_properties_reads_equal(tmp_path):
    cleared = '\'{"pc_account@odata.bind": null, "pc_lead@odata.bind": null}\''
    original = _sent("POST", f"{SVC}/AccountSet", body="'{\"ParentCustomerId\": null}'")
    prefer = '"Prefer", "return=representation"'
    edited = _sent("POST", f"{API}/accounts", prefer, body=cleared)
    assert _states(_one(_by_hand(tmp_path, original, edited))) == {"f": "equal"}


@needs_node
@pytest.mark.parametrize("select", ["Name,_parentcustomerid_value", "name,parentcustomerid"])
def test_a_column_left_in_its_v2_spelling_reads_different(tmp_path, select):
    original = _sent("GET", f"{SVC}/AccountSet?$expand=x&$select=Name,ParentCustomerId")
    edited = _sent("GET", f"{API}/accounts?$select={select}")
    assert _states(_one(_by_hand(tmp_path, original, edited))) == {"f": "different"}


@needs_node
@pytest.mark.parametrize("more", ["", " and {} ne 7", " or ({} gt 7)"])
def test_a_filter_on_a_value_of_the_form_reads_equal(tmp_path, more):
    def text(address: str, column: str) -> str:
        return f"""function f() {{
  var v = Xrm.Page.getAttribute("custom").getValue();
  var r = new XMLHttpRequest();
  r.open("GET", "{address}&$filter={column} eq " + v + "{more.format(column)}", false);
  r.send();
}}"""

    original = text(f"{SVC}/AccountSet?$select=Name", "Revenue/Value")
    edited = text(f"{API}/accounts?$select=name", "revenue")
    assert _states(_one(_by_hand(tmp_path, original, edited))) == {"f": "equal"}


@needs_node
@pytest.mark.parametrize("how", ["filter", "body"])
def test_a_request_with_null_does_not_vouch_for_a_refused_one_with_an_id(tmp_path, how):
    def text(method: str, address: str, body: str, shows: str) -> str:
        return f"""function f() {{
  var id = Xrm.Page.getAttribute("custom").getValue();
  var r = new XMLHttpRequest();
  r.open("{method}", {address}, false);
  r.setRequestHeader("Prefer", "return=representation");
  r.send({body});
  alert(id ? "{shows}" : "none");
}}"""

    if how == "filter":
        old = f"""id ? "{SVC}/AccountSet?$filter=ParentCustomerId/Id eq guid'" + id + "'" :
    "{SVC}/AccountSet?$filter=ParentCustomerId/Id eq null\""""
        new = f"""id ? "{API}/accounts?$filter=nothing eq guid'" + id + "'" :
    "{API}/accounts?$filter=_parentcustomerid_value eq null\""""
        original, edited = text("GET", old, "", "a"), text("GET", new, "", "wrong")
    else:
        old = 'JSON.stringify({ParentCustomerId: id ? {Id: id, LogicalName: "account"} : null})'
        new = 'JSON.stringify({"pc_account@odata.bind": id ? "/nothing(" + id + ")" : null})'
        original = text("POST", f'"{SVC}/AccountSet"', old, "a")
        edited = text("POST", f'"{API}/accounts"', new, "wrong")
    (row,) = _one(_by_hand(tmp_path, original, edited))["functions"]
    assert row["state"] == "not_exercised" and "OData v2 refuses" in row["reason"], row


@needs_node
def test_the_terminal_output_gives_the_reason_a_request_was_not_judged(tmp_path):
    original = _sent("GET", f"{SVC}/AccountSet?$expand=x")
    (tmp_path / "a.js").write_text(original, encoding="utf-8")
    edited = _sent("GET", f"{API}/accounts?$select=name")
    (tmp_path / "b.js").write_text(edited, encoding="utf-8")
    args = ["inventory", "compare-behavior", "--original", str(tmp_path / "a.js")]
    args += ["--edited", str(tmp_path / "b.js"), "--out", str(tmp_path / "out")]
    res = CliRunner().invoke(cli, [*args, "--target-inventory", _target(tmp_path / "target")])
    assert "the query option $expand is not one this run reads" in res.stdout, res.output
    assert "OData read of account" in res.stdout, res.output


def _fetched(address: str, options: str) -> str:
    return f'function f() {{ fetch("{address}", {{ {options} }}); }}'


@needs_node
@pytest.mark.parametrize("old", [f"{API}/accounts?$select=name", f"{SVC}/AccountSet?$select=Name"])
@pytest.mark.parametrize(
    ("options", "changed", "state"),
    [
        ('credentials: "include"', 'credentials: "omit"', "different"),
        ("", "keepalive: true", "different"),
        ("", 'credentials: "same-origin"', "equal"),
        ("", 'signal: null, integrity: "", priority: "auto"', "equal"),
        (
            'headers: new Headers({ "X-A": "1" })',
            'headers: new Headers({ "X-A": "2" })',
            "different",
        ),
        ('headers: [["X-A", "1"]]', 'headers: [["X-A", "2"]]', "different"),
    ],
    ids=["credentials", "keepalive", "default", "empty", "headers", "pairs"],
)
def test_the_options_of_a_fetch_are_compared(tmp_path, old, options, changed, state):
    edited = _fetched(f"{API}/accounts?$select=name", changed)
    res = _by_hand(tmp_path, _fetched(old, options), edited)
    assert _states(_one(res)) == {"f": state}, res.output


@needs_node
@pytest.mark.parametrize(
    ("sync", "setting", "option"),
    [("true", " r.timeout = 5;", "timeout: 5"), ("false", "", "async: false")],
    ids=["timeout", "async"],
)
def test_a_request_setting_that_fetch_ignores_is_no_match(tmp_path, sync, setting, option):
    address = f"{SVC}/AccountSet?$select=Name"
    original = f"""function f() {{
  var r = new XMLHttpRequest();
  r.open("GET", "{address}", {sync});{setting}
  r.send();
}}"""
    edited = _fetched(f"{API}/accounts?$select=name", option)
    assert _states(_one(_by_hand(tmp_path, original, edited))) == {"f": "different"}
