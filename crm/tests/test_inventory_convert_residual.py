"""`crm inventory convert`: the residual sites per file and rule, through the CLI seam (ADR 0034).

One inventory holds a script per case. It runs through `assess`, `packages` and the `convert`
CLI once, then each test reads the ledger and the summary.
"""

# pyright: basic

from __future__ import annotations

import json
from pathlib import Path

import pytest
from click.testing import CliRunner

from crm.cli import cli
from crm.core import inventory as inv
from crm.core import inventory_assess as assess
from crm.core.inventory_packages import build_packages, write_packages
from crm.core.inventory_source_map import dump_source_map, map_source, read_source_map
from crm.tests.test_inventory_convert import ORG, _record

XRM_PAGE = "web-resource-xrm-page"
DOM = "web-resource-dom-access"
ACTIVEX = "web-resource-activex"
HOST = "source-host-web-resource"
XSLT = "web-resource-xslt-processor"
CHECKER = "web-avoid-eval"
"""A Solution Checker rule id: no packaged rule holds a pattern for it."""

SCRIPTS = {
    "converted": "var u = Xrm.Page.context.getClientUrl();\n",
    "part": (
        "var u = Xrm.Page.context.getClientUrl();\n"
        "function f() {\n"
        "  return Xrm.Page.getAttribute('a') + Xrm.Page.getAttribute('b');\n"
        "}\n"
        "var h = 'http://crm01/Org';\n"
    ),
    "no-transform": (
        "document.getElementById('a');\n"
        "document.getElementById('b');\n"
        "var x = new ActiveXObject('Microsoft.XMLHTTP');\n"
    ),
    "xslt": (
        "// XSLTProcessor in a comment is no hit\n"
        "var p = new XSLTProcessor(document.getElementById('c'));\n"
    ),
    "unparsed": "function ( {\nvar s = 'XSLTProcessor';\n",
    "changed": "var c = Xrm.Page.context.getClientUrl();\n",
    "clean": "var ok = 1;\n",
}


def _name(case: str) -> str:
    return f"new_/scripts/{case}.js"


@pytest.fixture(scope="module")
def run(tmp_path_factory: pytest.TempPathFactory) -> dict:
    root = tmp_path_factory.mktemp("residual")
    folder = root / "inv"
    folder.mkdir()
    records = [_record(_name(c), text, folder) for c, text in SCRIPTS.items()]
    records.append(_record("new_/styles/a.css", "a { color: red }\n", folder, code=2, ext="css"))
    manifest = inv.Inventory(
        schema_version=inv.SCHEMA_VERSION,
        source=inv.Source("crm2011", ORG, None, "5.0.9690.4376"),
        extracted_at="2026-11-01T10:00:00Z",
        cli_version="1.98.0",
        scope=inv.Scope("org", ()),
        publication="published",
        records=tuple(records),
        coverage={"web_resource": inv.KindCoverage("complete", 1, len(records), False, ())},
        gaps=(),
    )
    (folder / inv.MANIFEST_NAME).write_text(inv.dump_manifest(manifest), encoding="utf-8")
    repo = root / "repo"
    repo.mkdir()
    (repo / "part.js").write_text(SCRIPTS["part"], encoding="utf-8")
    source_map = root / "source-map.json"
    source_map.write_text(dump_source_map(map_source(folder, repo)), encoding="utf-8")
    findings = json.loads(
        assess.dump_findings(assess.assess(folder, "online", source_hosts=("crm01",)))
    )
    found = next(f for f in findings["findings"] if f["key"] == _name("part"))
    findings["findings"].append({**found, "rule": CHECKER})
    findings["rules_hit"][CHECKER] = findings["rules_hit"][found["rule"]]
    findings_path = root / "findings.json"
    css = next(r for r in records if r.key.endswith(".css"))
    evidence = {**found["evidence"], "path": css.artifacts[0].path}
    findings["findings"].append({**found, "key": css.key, "rule": XSLT, "evidence": evidence})
    findings_path.write_text(json.dumps(findings), encoding="utf-8")
    packages = root / "packages"
    built = build_packages(
        folder, read_source_map(source_map), None, assess.read_findings(findings_path)
    )
    write_packages(built, packages)
    shared = f"web_resource:{_name('converted')}"
    for path in sorted(packages.glob("pkg-*.json"))[:2]:
        package = json.loads(path.read_text(encoding="utf-8"))
        package["members"] = sorted({*package["members"], shared})
        path.write_text(json.dumps(package), encoding="utf-8")
    changed = next(r for r in records if r.key == _name("changed")).artifacts[0].path
    (folder / changed).write_text("var gone = 1;\n", encoding="utf-8")
    base = ["inventory", "convert", str(folder), "--findings", str(findings_path)]
    base += ["--packages", str(packages), "--source-map", str(source_map)]
    out = root / "out"
    res = CliRunner().invoke(cli, ["--json", *base, "--out", str(out)])
    assert res.exit_code == 0, res.output
    return {
        "out": out,
        "repo": repo,
        "base": base,
        "root": root,
        "data": json.loads(res.output)["data"],
        "ledger": json.loads((out / "ledger.json").read_text(encoding="utf-8")),
    }


def _row(run: dict, case: str, rule: str) -> dict:
    (row,) = [
        r for r in run["ledger"]["residual_sites"] if r["key"] == _name(case) and r["rule"] == rule
    ]
    return row


def test_a_fully_converted_file_counts_zero_for_the_rule_it_cleared(run):
    assert _row(run, "converted", XRM_PAGE)["sites"] == 0


def test_a_partly_converted_file_counts_what_the_patched_text_still_holds(run):
    row = _row(run, "part", XRM_PAGE)
    assert row["sites"] == 2
    assert row["kind"] == "web_resource" and row["file"].endswith("content.js")
    assert row["packages"] and all(p.startswith("pkg-") for p in row["packages"])


def test_a_rule_with_no_transform_is_counted_where_no_entry_exists(run):
    assert not [e for e in run["ledger"]["entries"] if e["key"] == _name("no-transform")]
    assert _row(run, "no-transform", DOM)["sites"] == 2
    assert _row(run, "no-transform", ACTIVEX)["sites"] == 1


def test_a_code_only_rule_does_not_count_a_comment(run):
    assert _row(run, "xslt", XSLT)["sites"] == 1


def test_a_source_host_is_counted_with_the_hosts_the_findings_name(run):
    assert _row(run, "part", HOST)["sites"] == 1


def test_what_cannot_be_counted_is_null_with_a_reason_never_zero(run):
    changed, checker = _row(run, "changed", XRM_PAGE), _row(run, "part", CHECKER)
    assert changed["sites"] is None and "changed since extraction" in changed["reason"]
    assert checker["sites"] is None and "pattern" in checker["reason"]


def test_a_script_assess_could_not_parse_is_null_with_the_reason(run):
    row = _row(run, "unparsed", XSLT)
    assert row["sites"] is None and "does not parse" in row["reason"]


def test_a_finding_on_a_file_its_rule_does_not_read_is_null_with_a_reason(run):
    (row,) = [r for r in run["ledger"]["residual_sites"] if r["key"].endswith(".css")]
    assert row["sites"] is None and "does not read" in row["reason"]


def test_a_component_in_several_packages_has_one_row(run):
    packages = _row(run, "converted", XRM_PAGE)["packages"]
    assert len(packages) > 1 and len(packages) == len(set(packages))


def test_a_component_with_no_finding_has_no_row(run):
    assert not [r for r in run["ledger"]["residual_sites"] if r["key"] == _name("clean")]


def test_the_summary_gives_sites_and_files_per_rule(run):
    summary = run["data"]["residual_sites"]
    assert summary[XRM_PAGE] == {"sites": 2, "files": 1, "uncounted": 1}
    assert summary[DOM] == {"sites": 3, "files": 2, "uncounted": 0}
    assert summary[CHECKER] == {"sites": 0, "files": 0, "uncounted": 1}


def test_the_table_output_names_the_residual_sites_per_rule(run):
    res = CliRunner().invoke(cli, [*run["base"], "--out", str(run["root"] / "table")])
    assert res.exit_code == 0, res.output
    text = " ".join(res.output.split())
    assert f"{XRM_PAGE}: 2 in 1 file(s), 1 not counted" in text


def test_check_applied_still_reads_the_ledger(run):
    args = ["--json", "inventory", "check-applied", str(run["out"]), "--repo", str(run["repo"])]
    data = json.loads(CliRunner().invoke(cli, args).output)["data"]
    assert data["counts"]["not_applied"] == 1
    patched = next(e["files"]["patched"] for e in run["ledger"]["entries"] if e["repo_path"])
    Path(run["repo"] / "part.js").write_text(
        (run["out"] / patched).read_text(encoding="utf-8"), encoding="utf-8"
    )
    res = CliRunner().invoke(cli, args)
    assert res.exit_code == 0 and json.loads(res.output)["data"]["counts"]["applied"] == 1
