"""`crm inventory packages`: the dependency graph and work packages of one inventory."""

# pyright: basic

from __future__ import annotations

import hashlib
import json
import sys
from collections import Counter
from pathlib import Path

import pytest
from click.testing import CliRunner

from crm.cli import cli
from crm.core import inventory as inv
from crm.core.inventory_assess import assess, dump_findings, read_findings
from crm.core.inventory_packages import (
    Edge,
    build_packages,
    read_packages,
    reference_edges,
    write_packages,
)
from crm.core.inventory_source_map import (
    dump_source_map,
    map_source,
    parse_source_map,
    read_source_map,
)

ORG = "https://crm.example.test/Org"
SHARED_JS = "var Shared = { validate: function () {}, approve: function () {} };\n"
PROJECT_JS = (
    "var Project = { onLoad: function () {\n"
    '  Xrm.Navigation.openWebResource("new_/html/help.html");\n'
    '  Xrm.Navigation.openWebResource(page + ".html");\n'
    "} };\n"
)
HELP_HTML = '<html><script src="../scripts/shared.js"></script></html>\n'
PROJECT_FORM = (
    "<form><formLibraries>"
    '<Library name="new_/scripts/shared.js" /><Library name="new_/scripts/project.js" />'
    "</formLibraries><events>"
    '<event name="onload"><Handlers>'
    '<Handler functionName="Project.onLoad" libraryName="new_/scripts/project.js" enabled="true" />'
    "</Handlers></event>"
    '<event name="onchange" attribute="new_status"><Handlers>'
    '<Handler functionName="Shared.validate" libraryName="new_/scripts/shared.js" enabled="true" />'
    "</Handlers></event></events></form>"
)
ACCOUNT_FORM = (
    '<form><formLibraries><Library name="new_/scripts/shared.js" /></formLibraries></form>'
)
RIBBON = (
    '<RibbonDiffXml><CommandDefinitions><CommandDefinition Id="new.approve"><Actions>'
    '<JavaScriptFunction Library="$webresource:new_/scripts/shared.js"'
    ' FunctionName="Shared.approve" />'
    "</Actions></CommandDefinition></CommandDefinitions></RibbonDiffXml>"
)
SITEMAP = (
    '<SiteMap><SubArea Id="reports" Url="/ISV/reports/summary.aspx" />'
    '<SubArea Id="admin" Url="/tools/admin/admin.aspx" />'
    '<SubArea Id="approve" Url="/ContosoApp/approve.aspx" />'
    '<SubArea Id="home" Url="https://crm.example.test/Org/main.aspx?pagetype=home" />'
    '<SubArea Id="tools" Url="/Org/tools/admin.aspx" />'
    '<SubArea Id="entity" Url="/userdefined/edit.aspx?etc=1" />'
    '<SubArea Id="portal" Url="https://crm.example.test/Portal/start.aspx" /></SiteMap>'
)
STEP = {
    "message": "Update",
    "primary_entity": "new_project",
    "stage": 20,
    "mode": 0,
    "plugin_type": "Contoso.Plugins|Contoso.Plugins.ProjectUpdate",
    "name": "ProjectUpdate: Update of new_project",
    "filtering_attributes": "new_status",
}
STEP_KEY = inv.component_key("step", STEP)
PROJECT_FORM_KEY = "new_project|2|Information"


def _record(kind: str, fields: dict, folder: Path, *, origin="custom", files=()) -> inv.Record:
    key = inv.component_key(kind, fields)
    artifacts = []
    for name, data in files:
        path = inv.artifact_path(kind, key, name)
        (folder / path).parent.mkdir(parents=True, exist_ok=True)
        (folder / path).write_bytes(data.encode("utf-8"))
        hashes = inv.artifact_hashes(data.encode("utf-8"), text=True)
        artifacts.append(inv.Artifact(path, "text", hashes.sha256, hashes.normalized_sha256))
    return inv.Record(kind, key, None, None, origin, False, "published", fields, tuple(artifacts))


def _web_resource(name: str, content: str, folder: Path, ext: str = "js") -> inv.Record:
    code = {"js": 3, "htm": 1}[ext]
    fields = {"name": name, "web_resource_type": code}
    return _record("web_resource", fields, folder, files=[(f"content.{ext}", content)])


def _isolated(category: int, name: str) -> dict:
    return {"category": category, "primary_entity": "new_project", "name": name}


ISOLATED = {
    "dialog": _isolated(1, "Retire project dialog"),
    "workflow": _isolated(0, "Notify owner"),
    "optional": _isolated(0, "Only optional"),
    "unknown": _isolated(0, "Only unknown"),
}


def _write_inventory(folder: Path, *, isolated: bool = False) -> Path:
    """One representative process: shared and process scripts, a ribbon, a plug-in step.

    *isolated* adds processes that record no activities, so each sits in a group of its own.

    An org entity named `application` sits beside the application ribbon (#1070). The raw
    ribbon diffs are one per entity plus the application-level one (#1139).
    """
    folder.mkdir(parents=True, exist_ok=True)
    records = [
        _record("entity", {"logical_name": "new_project"}, folder),
        _record("entity", {"logical_name": "account"}, folder, origin="system"),
        _web_resource("new_/scripts/shared.js", SHARED_JS, folder),
        _web_resource("new_/scripts/project.js", PROJECT_JS, folder),
        _web_resource("new_/html/help.html", HELP_HTML, folder, "htm"),
        _web_resource("new_/scripts/missing.js", "function missing() {}\n", folder),
        _record(
            "form",
            {"entity": "new_project", "form_type": 2, "name": "Information"},
            folder,
            files=[("form.xml", PROJECT_FORM)],
        ),
        _record(
            "form",
            {"entity": "account", "form_type": 2, "name": "Account"},
            folder,
            origin="system",
            files=[("form.xml", ACCOUNT_FORM)],
        ),
        _record("ribbon", {"entity": "new_project"}, folder, files=[("ribbon.xml", RIBBON)]),
        _record("sitemap", {"unique_name": None}, folder, files=[("sitemap.xml", SITEMAP)]),
        _record("entity", {"logical_name": "application"}, folder),
        _record("ribbon", {"entity": None}, folder, files=[("ribbon.xml", RIBBON)]),
        _record("ribbon", {"entity": "application"}, folder, files=[("ribbon.xml", RIBBON)]),
        _record(
            "ribbon_diff", {"entity": "new_project"}, folder, files=[("ribbon-diff.xml", RIBBON)]
        ),
        _record("ribbon_diff", {"entity": None}, folder, files=[("ribbon-diff.xml", RIBBON)]),
        _record(
            "ribbon_diff", {"entity": "application"}, folder, files=[("ribbon-diff.xml", RIBBON)]
        ),
        _record("plugin_assembly", {"name": "Contoso.Plugins"}, folder),
        _record("plugin_assembly", {"name": "Contoso.Billing"}, folder),
        _record(
            "plugin_type",
            {"assembly": "Contoso.Plugins", "type_name": "Contoso.Plugins.ProjectUpdate"},
            folder,
        ),
        _record(
            "plugin_type",
            {"assembly": "Contoso.Billing", "type_name": "Contoso.Billing.Activity"},
            folder,
        ),
        _record("step", STEP, folder),
        _record(
            "step_image",
            {"step": STEP_KEY, "alias": "PreImage", "image_type": 0, "attributes": "new_status"},
            folder,
        ),
        _record(
            "process",
            {
                "category": 0,
                "primary_entity": "new_project",
                "name": "Project approval",
                "activities": ["Contoso.Billing|Contoso.Billing.Activity"],
            },
            folder,
        ),
        _record(
            "dependency",
            {
                "dependent_kind": "form",
                "dependent_key": PROJECT_FORM_KEY,
                "required_kind": "web_resource",
                "required_key": "new_/scripts/shared.js",
                "dependency_type": 2,
            },
            folder,
            origin="unknown",
        ),
    ]
    if isolated:
        records += [_record("process", f, folder) for f in ISOLATED.values()]
    counts: dict[str, int] = {}
    for record in records:
        counts[record.kind] = counts.get(record.kind, 0) + 1
    manifest = inv.Inventory(
        schema_version=inv.SCHEMA_VERSION,
        source=inv.Source("cloud", ORG, None, "9.2.0.0000"),
        extracted_at="2026-11-01T10:00:00Z",
        cli_version="1.88.0",
        scope=inv.Scope("org", ()),
        publication="published",
        records=tuple(records),
        coverage={k: inv.KindCoverage("complete", 1, n, False, ()) for k, n in counts.items()},
        gaps=(
            inv.ExtractionGap(
                "plugin_assembly", "Contoso.Plugins", None, "the assembly is stored on disk"
            ),
            inv.ExtractionGap(None, None, "external integrations", "outside the org"),
        ),
    )
    (folder / inv.MANIFEST_NAME).write_text(inv.dump_manifest(manifest), encoding="utf-8")
    return folder


def _csproj(refs: str = "") -> str:
    return f'<Project Sdk="Microsoft.NET.Sdk"><ItemGroup>{refs}</ItemGroup></Project>\n'


SHARED_REF = '<ProjectReference Include="..\\Shared\\Contoso.Shared.csproj" />'


def _write_repo(root: Path) -> Path:
    """A synthetic application repository: two plug-in projects share one C# project."""
    files = {
        "WebResources/new_/scripts/shared.js": SHARED_JS,
        "WebResources/new_/scripts/project.js": "var Project = {};\n",
        "WebResources/new_/html/help.html": HELP_HTML,
        "Plugins/Contoso.Plugins.csproj": _csproj(SHARED_REF),
        "Plugins/ProjectUpdate.cs": "namespace Contoso.Plugins { public class ProjectUpdate"
        " : IPlugin { } }\n",
        "Billing/Contoso.Billing.csproj": _csproj(SHARED_REF),
        "Billing/Activity.cs": "namespace Contoso.Billing { public class Activity"
        " : CodeActivity { } }\n",
        "Shared/Contoso.Shared.csproj": _csproj(),
        "Shared/Helpers.cs": "namespace Contoso.Shared { public static class Helpers { } }\n",
    }
    for rel, text in files.items():
        (root / rel).parent.mkdir(parents=True, exist_ok=True)
        (root / rel).write_text(text, encoding="utf-8")
    return root


SCENARIOS = {
    "scenarios": [
        {
            "name": "Project approval",
            "seeds": [
                f"form:{PROJECT_FORM_KEY}",
                "process:0|new_project|Project approval",
                "entity:new_project",
            ],
            "expected_behavior": ["docs/scenarios/project-approval.md"],
        },
        {"name": "Ghost", "seeds": ["web_resource:new_/ghost.js"], "expected_behavior": []},
    ]
}


@pytest.fixture
def inputs(tmp_path: Path) -> tuple[Path, Path, Path]:
    folder = _write_inventory(tmp_path / "inv")
    source_map = tmp_path / "source-map.json"
    source_map.write_text(
        dump_source_map(map_source(folder, _write_repo(tmp_path / "repo"))), encoding="utf-8"
    )
    scenarios = tmp_path / "scenarios.json"
    scenarios.write_text(json.dumps(SCENARIOS), encoding="utf-8")
    return folder, source_map, scenarios


def _packages(inputs):
    folder, source_map, scenarios = inputs
    return build_packages(folder, read_source_map(source_map), scenarios)


def _package_of(result, member: str):
    (package,) = [p for p in result.packages if member in p.members]
    return package


def _dicts(entries) -> list[dict]:
    return [e.to_dict() for e in entries]


def test_the_application_ribbon_and_an_application_entity_ribbon_are_two_nodes(inputs):
    result = _packages(inputs)

    ribbons = {m for p in result.packages for m in p.members if m.startswith("ribbon:")}
    assert {"ribbon:", "ribbon:application", "ribbon:new_project"} <= ribbons


def test_a_ribbon_diff_joins_the_package_of_the_library_its_commands_call(inputs):
    result = _packages(inputs)
    js = _package_of(result, "web_resource:new_/scripts/shared.js")

    diffs = {"ribbon_diff:", "ribbon_diff:application", "ribbon_diff:new_project"}
    assert diffs <= set(js.members)
    consumers = {(c["kind"], c["key"]) for c in _dicts(js.consumers)}
    assert ("ribbon_diff", "new_project") in consumers
    requirements = [r for r in _dicts(js.verification) if r["kind"] == "ribbon_command"]
    assert {"ribbon_diff:new_project"} <= {r["member"] for r in requirements}


def test_a_ribbon_diff_seed_and_finding_land_in_its_package(inputs, tmp_path):
    folder, source_map, _ = inputs
    scenarios = tmp_path / "ribbon-scenarios.json"
    seed = "ribbon_diff:new_project"
    scenarios.write_text(
        json.dumps({"scenarios": [{"name": "Approve", "seeds": [seed], "expected_behavior": []}]}),
        encoding="utf-8",
    )
    data = json.loads(_findings_file(folder, tmp_path).read_text(encoding="utf-8"))
    data["findings"].append(
        {
            "kind": "ribbon_diff",
            "key": "new_project",
            "class": "blocker",
            "rule": "script-sample",
            "reason": None,
            "evidence": {"field": "x", "value": 1},
        }
    )
    findings = tmp_path / "ribbon-findings.json"
    findings.write_text(json.dumps(data), encoding="utf-8")

    result = build_packages(folder, read_source_map(source_map), scenarios, read_findings(findings))

    assert result.summary()["seeds_unpackaged"] == []
    js = _package_of(result, "web_resource:new_/scripts/shared.js")
    assert js.scenarios == ("Approve",)
    assert seed in {f["component"] for f in _compat(js)}
    assert ("ribbon_diff", "new_project") not in {
        (f["kind"], f["key"]) for f in result.index()["compatibility"]["unplaced"]
    }


def test_shared_library_and_consumers_fall_in_one_package(inputs):
    result = _packages(inputs)
    js = _package_of(result, "web_resource:new_/scripts/shared.js")
    for member in (
        "web_resource:new_/scripts/project.js",
        "web_resource:new_/html/help.html",
        f"form:{PROJECT_FORM_KEY}",
        "form:account|2|Account",
        "ribbon:new_project",
    ):
        assert member in js.members
    consumers = {(c["kind"], c["key"]) for c in _dicts(js.consumers)}
    assert {("form", PROJECT_FORM_KEY), ("ribbon", "new_project"), ("entity", "account")} <= (
        consumers
    )

    plugins = _package_of(result, "plugin_assembly:Contoso.Plugins")
    assert "plugin_assembly:Contoso.Billing" in plugins.members
    assert f"step:{STEP_KEY}" in plugins.members
    assert "process:0|new_project|Project approval" in plugins.members
    source = {(s["kind"], s["key"]): s for s in _dicts(plugins.source)}
    assert source[("project", "Shared/Contoso.Shared.csproj")]["status"] == "referenced"
    assert source[("plugin_type", "Contoso.Plugins|Contoso.Plugins.ProjectUpdate")]["status"] == (
        "matched"
    )
    (step,) = [r for r in _dicts(plugins.verification) if r["kind"] == "plugin_step"]
    assert step["details"]["stage"] == 20
    assert step["details"]["images"] == [
        {"alias": "PreImage", "attributes": "new_status", "image_type": 0}
    ]
    (process,) = [r for r in _dicts(plugins.verification) if r["kind"] == "process_trigger"]
    assert process["details"]["trigger"] == {
        "status": "unknown",
        "reason": "manifest v1 records no process trigger",
    }
    (form,) = [
        r
        for r in _dicts(js.verification)
        if r["kind"] == "form_script" and r["member"] == f"form:{PROJECT_FORM_KEY}"
    ]
    assert form["details"]["handlers"] == [
        {
            "attribute": None,
            "event": "onload",
            "function": "Project.onLoad",
            "library": "new_/scripts/project.js",
        },
        {
            "attribute": "new_status",
            "event": "onchange",
            "function": "Shared.validate",
            "library": "new_/scripts/shared.js",
        },
    ]
    assert len(result.packages) == 4


def test_every_package_has_five_fields_with_explicit_unknowns(inputs):
    result = _packages(inputs)
    for package in result.packages:
        data = package.to_dict()
        for name in ("source", "consumers", "findings", "expected_behavior", "verification"):
            assert data[name], f"{package.id} {name} is empty"
    lone = _package_of(result, "web_resource:new_/scripts/missing.js").to_dict()
    unknown = {"status": "unknown"}
    for name in ("consumers", "expected_behavior", "verification"):
        assert [unknown.items() <= e.items() for e in lone[name]] == [True], name
    assert {"type": "source_status", "status": "missing_source"}.items() <= (
        lone["findings"][0].items()
    )


def test_dynamic_and_isv_references_become_unknown_edges(inputs):
    result = _packages(inputs)
    js = _package_of(result, "web_resource:new_/scripts/shared.js").to_dict()
    (dynamic,) = [e for e in js["edges"] if e["type"] == "unknown"]
    assert dynamic == {
        "from": "web_resource:new_/scripts/project.js",
        "to": None,
        "type": "unknown",
        "reason": "dynamic",
        "reference": 'page + ".html"',
    }
    assert [f for f in js["findings"] if f["type"] == "unknown_edge"] == [
        {
            "type": "unknown_edge",
            "component": dynamic["from"],
            "status": None,
            "reason": "dynamic",
            "reference": 'page + ".html"',
        }
    ]
    sitemap = _package_of(result, "sitemap:").to_dict()
    assert sitemap["members"] == ["sitemap:"]
    assert [(f["reason"], f["reference"]) for f in sitemap["findings"]] == [
        ("isv_page", "/ISV/reports/summary.aspx"),
        ("unresolved_url", "/ContosoApp/approve.aspx"),
        ("unresolved_url", "https://crm.example.test/Portal/start.aspx"),
    ]
    assert result.summary()["unknowns"] == sum(
        1 for p in result.packages for f in p.to_dict()["findings"] if "type" in f
    )


def test_gap_attaches_to_its_node_and_the_rest_is_reported(inputs):
    result = _packages(inputs)
    plugins = _package_of(result, "plugin_assembly:Contoso.Plugins").to_dict()
    assert {
        "type": "extraction_gap",
        "component": "plugin_assembly:Contoso.Plugins",
        "reason": "the assembly is stored on disk",
    }.items() <= plugins["findings"][0].items()
    assert result.summary()["unattached_gaps"] == 1


def test_scenarios_tag_packages_and_report_missing_seeds(inputs):
    result = _packages(inputs)
    js = _package_of(result, "web_resource:new_/scripts/shared.js")
    plugins = _package_of(result, "plugin_assembly:Contoso.Plugins")
    assert js.scenarios == plugins.scenarios == ("Project approval",)
    (expected,) = _dicts(js.expected_behavior)
    assert expected["scenario"] == "Project approval"
    assert expected["references"] == ["docs/scenarios/project-approval.md"]
    assert expected["packages"] == sorted([js.id, plugins.id])
    summary = result.summary()
    assert summary["unmatched_scenarios"] == ["Ghost"]
    assert summary["seeds_unpackaged"] == [
        {"scenario": "Project approval", "seed": "entity:new_project"}
    ]
    assert summary["seeds_not_found"] == [
        {"scenario": "Ghost", "seed": "web_resource:new_/ghost.js"}
    ]


def test_ids_derive_from_member_keys(inputs):
    result = _packages(inputs)
    lone = _package_of(result, "web_resource:new_/scripts/missing.js")
    digest = hashlib.sha256(b"web_resource:new_/scripts/missing.js").hexdigest()
    assert lone.id == f"pkg-{digest[:12]}"
    plugins = _package_of(result, "plugin_assembly:Contoso.Plugins")
    (step,) = [r for r in _dicts(plugins.verification) if r["kind"] == "plugin_step"]
    raw = "\0".join((plugins.id, "plugin_step", f"step:{STEP_KEY}"))
    assert step["id"] == f"req-{hashlib.sha256(raw.encode()).hexdigest()[:16]}"


def test_two_runs_write_byte_identical_output(inputs, tmp_path):
    outs = []
    for name in ("a", "b"):
        out = tmp_path / name
        write_packages(_packages(inputs), out)
        outs.append({p.name: p.read_bytes() for p in sorted(out.iterdir())})
    assert outs[0] == outs[1]
    assert "index.json" in outs[0]
    assert len(outs[0]) == 5


def test_source_map_round_trips_with_project_references(inputs):
    _, source_map, _ = inputs
    text = source_map.read_text(encoding="utf-8")
    data = json.loads(text)
    assert data["project_references"] == {
        "Billing/Contoso.Billing.csproj": ["Shared/Contoso.Shared.csproj"],
        "Plugins/Contoso.Plugins.csproj": ["Shared/Contoso.Shared.csproj"],
    }
    assert dump_source_map(parse_source_map(data)) == text
    data["external"] = [{"kind": "nuget", "name": "Foo", "version": "", "used_by": []}]
    assert parse_source_map(data).external[0].version == ""
    del data["project_references"]
    assert parse_source_map(data).project_references == {}
    data["schema_version"] = 2
    with pytest.raises(inv.InventoryError, match="schema_version 2"):
        parse_source_map(data)


def test_cli_writes_out_and_summarizes(inputs, tmp_path):
    folder, source_map, scenarios = inputs
    out = tmp_path / "out"
    args = ["--json", "inventory", "packages", str(folder), "--source-map", str(source_map)]
    run = CliRunner().invoke(cli, [*args, "--scenarios", str(scenarios), "--out", str(out)])
    assert run.exit_code == 0, run.output
    data = json.loads(run.output)["data"]
    assert data["packages"] == 4
    assert data["unmatched_scenarios"] == ["Ghost"]
    assert data["out"] == str(out)
    index = json.loads((out / "index.json").read_text(encoding="utf-8"))
    assert [p["file"] for p in index["packages"]] == sorted(
        f"{p['id']}.json" for p in index["packages"]
    )

    table = CliRunner().invoke(cli, [*args[1:], "--out", str(tmp_path / "table")])
    assert table.exit_code == 0, table.output
    assert "gaps in no package" in table.output

    again = CliRunner().invoke(cli, [*args, "--out", str(out)])
    assert again.exit_code == 1
    assert "not empty" in json.loads(again.output)["error"]


def test_cli_refuses_a_source_map_of_another_inventory(inputs, tmp_path):
    folder, source_map, _ = inputs
    data = json.loads(source_map.read_text(encoding="utf-8"))
    data["inventory"]["manifest_sha256"] = "0" * 64
    source_map.write_text(json.dumps(data), encoding="utf-8")
    run = CliRunner().invoke(
        cli,
        ["--json", "inventory", "packages", str(folder), "--source-map", str(source_map)]
        + ["--out", str(tmp_path / "out")],
    )
    assert run.exit_code == 1
    assert "another inventory" in json.loads(run.output)["error"]


@pytest.mark.parametrize(
    ("body", "match"),
    [
        ("[]", "must be an object"),
        ('{"scenarios": [{"name": "x", "seeds": "form:a"}]}', "seeds"),
        ('{"scenarios": [{"name": "x", "seeds": []}, {"name": "x", "seeds": []}]}', "twice"),
        ("{", "cannot read"),
    ],
)
def test_bad_scenario_file_is_refused(inputs, tmp_path, body, match):
    folder, source_map, _ = inputs
    bad = tmp_path / "bad.json"
    bad.write_text(body, encoding="utf-8")
    with pytest.raises(inv.InventoryError, match=match):
        build_packages(folder, read_source_map(source_map), bad)


def test_reference_reader_keeps_unresolvable_and_skips_platform_refs(tmp_path):
    folder = tmp_path / "inv"
    page = (
        '<script src="https://cdn.example.net/lib.js"></script>'
        '<script src="../ClientGlobalContext.js.aspx"></script>'
        '<link href="styles.css" /><a href="#top"></a><a href="javascript:void(0)"></a>'
        '<a href="/WebResources/new_/page.htm"></a>'
        '<script>var u = "$webresource:" + name;</script>'
    )
    records = [
        _web_resource("new_/page.htm", page, folder, "htm"),
        _record(
            "form",
            {"entity": "account", "form_type": 2, "name": "Broken"},
            folder,
            files=[("form.xml", "<form><formLibraries>")],
        ),
    ]
    manifest = inv.Inventory(
        inv.SCHEMA_VERSION,
        inv.Source("cloud", ORG, None, "9.2.0.0000"),
        "2026-11-01T10:00:00Z",
        "1.88.0",
        inv.Scope("org", ()),
        "published",
        tuple(records),
        {k: inv.KindCoverage("complete", 1, 1, False, ()) for k in ("web_resource", "form")},
        (),
    )
    (folder / inv.MANIFEST_NAME).write_text(inv.dump_manifest(manifest), encoding="utf-8")
    (tmp_path / "repo").mkdir()
    result = build_packages(folder, map_source(folder, tmp_path / "repo"))
    unknowns = sorted(
        (e.source.split(":")[0], e.reason, e.reference)
        for p in result.packages
        for e in p.edges
        if e.target is None
    )
    assert unknowns == [
        ("form", "unreadable", records[1].artifacts[0].path),
        ("web_resource", "dynamic", '$webresource:" +'),
        ("web_resource", "external_url", "https://cdn.example.net/lib.js"),
        ("web_resource", "not_in_inventory", "new_/styles.css"),
    ]


def _write(folder: Path, records: list[inv.Record], scope: inv.Scope | None = None) -> Path:
    counts = Counter(r.kind for r in records)
    manifest = inv.Inventory(
        inv.SCHEMA_VERSION,
        inv.Source("cloud", ORG, None, "9.2.0.0000"),
        "2026-11-01T10:00:00Z",
        "1.88.0",
        scope or inv.Scope("org", ()),
        "published",
        tuple(records),
        {k: inv.KindCoverage("complete", 1, n, False, ()) for k, n in counts.items()},
        (),
    )
    (folder / inv.MANIFEST_NAME).write_text(inv.dump_manifest(manifest), encoding="utf-8")
    return folder


def test_unknown_edge_outside_every_package_is_listed(tmp_path):
    folder = tmp_path / "inv"
    system = _record(
        "web_resource",
        {"name": "msdyn_/nav.js", "web_resource_type": 3},
        folder,
        origin="system",
        files=[("content.js", "Xrm.Navigation.openWebResource(page + '.htm');\n")],
    )
    dependency = {
        "dependent_kind": "entity",
        "dependent_key": "new_project",
        "required_kind": "web_resource",
        "required_key": "new_/gone.js",
        "dependency_type": 2,
    }
    records = [
        _record("entity", {"logical_name": "new_project"}, folder),
        system,
        _record("dependency", dependency, folder, origin="unknown"),
    ]
    (tmp_path / "repo").mkdir()
    result = build_packages(_write(folder, records), map_source(folder, tmp_path / "repo"))
    assert result.packages == ()
    assert result.summary()["unattached_unknowns"] == 2
    assert [(e["from"], e["reason"]) for e in result.index()["unattached_unknowns"]] == [
        ("entity:new_project", "not_in_inventory"),
        ("web_resource:msdyn_/nav.js", "dynamic"),
    ]


def test_form_handler_fields_merge_with_form_xml(tmp_path):
    folder = tmp_path / "inv"
    handler = {
        "event": "onload",
        "attribute": None,
        "function": "Shared.init",
        "library": "new_/shared.js",
        "enabled": True,
    }
    xml = (
        '<form><formLibraries><Library name="new_/shared.js" /></formLibraries>'
        '<events><event name="onload"><Handlers>'
        '<Handler functionName="Shared.init" libraryName="new_/shared.js" />'
        "</Handlers></event></events></form>"
    )
    form = _record(
        "form",
        {
            "entity": "account",
            "form_type": 2,
            "name": "Main",
            "libraries": ["new_/shared.js", "new_/fields.js"],
            "handlers": [handler],
        },
        folder,
        files=[("form.xml", xml)],
    )
    records = [_web_resource("new_/shared.js", "var Shared = {};\n", folder), form]
    (tmp_path / "repo").mkdir()
    result = build_packages(_write(folder, records), map_source(folder, tmp_path / "repo"))
    (package,) = result.packages
    (script,) = [r for r in _dicts(package.verification) if r["kind"] == "form_script"]
    del handler["enabled"]
    assert script["details"]["handlers"] == [handler]
    assert [(e.reason, e.reference) for e in package.edges if e.target is None] == [
        ("not_in_inventory", "new_/fields.js")
    ]


def test_handler_library_case_and_empty_scenario_behavior(tmp_path):
    folder = tmp_path / "inv"
    xml = (
        '<form><formLibraries><Library name="New_/Shared.js" /></formLibraries>'
        '<events><event name="onsave"><Handlers>'
        '<Handler functionName="Shared.save" libraryName="NEW_/shared.JS" />'
        "</Handlers></event></events></form>"
    )
    form = _record(
        "form",
        {"entity": "account", "form_type": 2, "name": "Main"},
        folder,
        files=[("form.xml", xml)],
    )
    records = [_web_resource("new_/shared.js", "var Shared = {};\n", folder), form]
    (tmp_path / "repo").mkdir()
    (tmp_path / "repo" / "shared.js").write_text("var Shared = {};\n", encoding="utf-8")
    scenarios = tmp_path / "scenarios.json"
    seeds = ["form:account|2|Main"]
    scenarios.write_text(json.dumps({"scenarios": [{"name": "Save", "seeds": seeds}]}))
    result = build_packages(
        _write(folder, records), map_source(folder, tmp_path / "repo"), scenarios
    )
    (package,) = result.packages
    (script,) = [r for r in _dicts(package.verification) if r["kind"] == "form_script"]
    assert [h["function"] for h in script["details"]["handlers"]] == ["Shared.save"]
    assert _dicts(package.expected_behavior) == [
        {"scenario": "Save", "references": [], "packages": [package.id]},
        {"status": "unknown", "reason": "scenario 'Save' names no expected behavior"},
    ]


SHARED = "web_resource:new_/scripts/shared.js"
LEARN = "https://learn.microsoft.com/example/page"


ACCOUNT_GAP = {
    "kind": "entity",
    "key": "account",
    "class": "unknown",
    "rule": None,
    "reason": "extraction gap: metadata page failed",
    "evidence": None,
}
"""An unknown on the system `account` entity, which no package holds."""


def _findings_file(
    folder: Path, tmp_path: Path, *, manifest_sha: str | None = None, extra=()
) -> Path:
    """A findings file over the fixture: the real `assess` output plus hand-placed rule hits."""
    data = json.loads(dump_findings(assess(folder, "online")))
    hit = {"kind": "web_resource", "key": "new_/scripts/shared.js", "reason": None}
    data["findings"] = [
        f for f in data["findings"] if not (f["kind"] == hit["kind"] and f["key"] == hit["key"])
    ] + [
        {
            **hit,
            "class": "blocker",
            "rule": "script-sample",
            "evidence": {
                "path": "web_resource/shared.js",
                "sha256": "0" * 64,
                "locations": [{"line": 1, "column": 5}],
                "match_count": 1,
            },
        },
        {
            "kind": "plugin_assembly",
            "key": "Contoso.Billing",
            "class": "deprecated",
            "rule": "assembly-sample",
            "reason": None,
            "evidence": {"field": "isolation_mode", "value": 1},
        },
        *extra,
    ]
    data["rules_hit"] |= {
        "script-sample": {"class": "blocker", "title": "t", "fix": "f", "sources": [LEARN]},
        "assembly-sample": {"class": "deprecated", "title": "t", "fix": "f", "sources": [LEARN]},
    }
    if manifest_sha:
        data["inventory"]["manifest_sha256"] = manifest_sha
    path = tmp_path / "findings.json"
    path.write_text(json.dumps(data), encoding="utf-8")
    return path


def _merged(inputs, tmp_path, **kwargs):
    folder, source_map, scenarios = inputs
    findings = read_findings(_findings_file(folder, tmp_path, **kwargs))
    return build_packages(folder, read_source_map(source_map), scenarios, findings)


def _compat(package) -> list[dict]:
    return [f for f in _dicts(package.findings) if f["type"] == "compatibility"]


def test_findings_land_once_in_the_package_holding_their_component(inputs, tmp_path):
    result = _merged(inputs, tmp_path)
    shared = _package_of(result, SHARED)
    (blocker,) = [f for f in _compat(shared) if f["class"] == "blocker"]
    assert blocker["component"] == SHARED
    assert blocker["rule"] == "script-sample"
    assert blocker["evidence"]["locations"] == [{"line": 1, "column": 5}]
    assert blocker["sources"] == [LEARN]
    plugins = _package_of(result, "plugin_assembly:Contoso.Billing")
    (deprecated,) = [f for f in _compat(plugins) if f["class"] == "deprecated"]
    assert deprecated["evidence"] == {"field": "isolation_mode", "value": 1}
    assert not [f for f in _compat(plugins) if f["class"] == "blocker"]
    assert not [f for p in result.packages for f in _compat(p) if f["class"] == "clear"]
    assert len(result.packages) == 4


def test_package_counts_blockers_deprecated_optional_and_unknown(inputs, tmp_path):
    result = _merged(inputs, tmp_path)
    shared = _package_of(result, SHARED)
    unknown = [
        f
        for f in _dicts(shared.findings)
        if f.get("status") != "unknown" and f.get("class") in (None, "unknown")
    ]
    assert unknown and shared.counts() == {
        "blocker": 1,
        "deprecated": 0,
        "optional": 0,
        "unknown": len(unknown),
    }
    plugins = _package_of(result, "plugin_assembly:Contoso.Billing")
    counts = plugins.counts()
    assert counts["deprecated"] == 1 and counts["blocker"] == 0
    assert counts["unknown"] == plugins.unknowns() + len(
        [f for f in _compat(plugins) if f["class"] == "unknown"]
    )
    summary = result.summary()["compatibility"]
    assert summary["target"] == "online"
    assert summary["blocker"] == 1 and summary["deprecated"] == 1
    assert [p["counts"] for p in result.index()["packages"]][0].keys() == counts.keys()


def test_finding_in_no_package_is_reported_as_unplaced(inputs, tmp_path):
    result = _merged(inputs, tmp_path, extra=(ACCOUNT_GAP,))
    assert result.summary()["compatibility"]["unplaced"] == len(result.unplaced)
    placed = {(f["kind"], f["key"]) for f in result.index()["compatibility"]["unplaced"]}
    assert ("entity", "account") in placed
    assert not [u for u in result.unplaced if u.cls == "clear"]


def test_a_rolled_up_record_is_not_unplaced_and_the_index_carries_its_kind(inputs, tmp_path):
    result = _merged(inputs, tmp_path)
    compatibility = result.index()["compatibility"]
    assert "entity" not in {f["kind"] for f in compatibility["unplaced"]}
    (entity,) = [u for u in compatibility["uncovered_kinds"] if u["kind"] == "entity"]
    assert entity["reason"] == "no rule" and entity["records"] >= 1


def test_without_findings_the_output_is_unchanged(inputs, tmp_path):
    folder, source_map, scenarios = inputs
    plain = build_packages(folder, read_source_map(source_map), scenarios)
    assert "compatibility" not in plain.summary()
    assert "compatibility" not in plain.index()
    assert all("counts" not in p for p in plain.index()["packages"])
    assert all(f["type"] != "compatibility" for p in plain.packages for f in _dicts(p.findings))
    merged = _merged(inputs, tmp_path)
    assert [p.id for p in merged.packages] == [p.id for p in plain.packages]


def test_findings_on_a_packaged_fixture_create_no_package(inputs, tmp_path):
    result = _merged(inputs, tmp_path)
    plain = _packages(inputs)
    assert [p.members for p in result.packages] == [p.members for p in plain.packages]


def test_cli_findings_write_and_summarize(inputs, tmp_path):
    folder, source_map, _ = inputs
    findings = _findings_file(folder, tmp_path, extra=(ACCOUNT_GAP,))
    args = ["--json", "inventory", "packages", str(folder), "--source-map", str(source_map)]
    one, two = tmp_path / "one", tmp_path / "two"
    run = CliRunner().invoke(cli, [*args, "--findings", str(findings), "--out", str(one)])
    assert run.exit_code == 0, run.output
    data = json.loads(run.output)["data"]
    assert data["compatibility"]["blocker"] == 1
    again = CliRunner().invoke(cli, [*args, "--findings", str(findings), "--out", str(two)])
    assert again.exit_code == 0, again.output
    assert sorted(p.name for p in one.iterdir()) == sorted(p.name for p in two.iterdir())
    for p in one.iterdir():
        assert p.read_bytes() == (two / p.name).read_bytes()
    table = CliRunner().invoke(
        cli, [*args[1:], "--findings", str(findings), "--out", str(tmp_path / "t")]
    )
    assert table.exit_code == 0, table.output
    assert "findings in no package" in table.output


GOLDEN = {
    "index.json": "bf824ea6162229495bbd5dcdcca063fbcd8d00db9986304a715abc462efee228",
    "pkg-0f1a47282248.json": "0fb3649e9fb122cbcbd3d4270d55d70eed75c661d9ccdcb3c98fe7ed011c78c3",
    "pkg-564e3c958900.json": "367372bb7cbdbd2b2d66a95aeb9bd9e1ca089b8e97c7af51e568568837a4fc8d",
    "pkg-9df52d9dd343.json": "df58c9ed70805d01c4ec244cbb665a4434520a15ced472200f76176542fae84e",
    "pkg-f690f1de8c9e.json": "1ca2b3b0f7a2d468d961f9f8c3487e82380055f8a77d56e6661678a3454ba37c",
}
"""SHA-256 of each file `packages` wrote for the fixture.

`index.json` holds the manifest hash, `out_of_scope` and `usage_filtered`; a package of web
resources holds a derived `usage` (#1096).
"""


def test_cli_without_findings_matches_the_previous_bytes(inputs, tmp_path):
    """The golden hashes the fixture's artifacts, which Windows writes with CRLF, so the
    byte comparison is skipped there.
    """
    folder, source_map, scenarios = inputs
    args = ["--json", "inventory", "packages", str(folder), "--source-map", str(source_map)]
    out = tmp_path / "out"
    run = CliRunner().invoke(cli, [*args, "--scenarios", str(scenarios), "--out", str(out)])
    assert run.exit_code == 0, run.output
    written = {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(out.iterdir())}
    if sys.platform != "win32":
        assert written == GOLDEN
    assert sorted(written) == sorted(GOLDEN)
    assert "compatibility" not in json.loads(run.output)["data"]


def test_a_gap_on_a_member_counts_once_in_unknown(inputs, tmp_path):
    result = _merged(inputs, tmp_path)
    plugins = _package_of(result, "plugin_assembly:Contoso.Plugins")
    gaps = [f for f in _dicts(plugins.findings) if f["type"] == "extraction_gap"]
    assert len(gaps) == 1
    assert not [
        f
        for f in _compat(plugins)
        if f["component"] == "plugin_assembly:Contoso.Plugins"
        and (f["reason"] or "").startswith("extraction gap:")
    ]
    plain = _packages(inputs)
    before = _package_of(plain, "plugin_assembly:Contoso.Plugins").unknowns()
    extra = [
        f
        for f in _compat(plugins)
        if f["class"] == "unknown" and not f["reason"].startswith("extraction gap:")
    ]
    assert plugins.counts()["unknown"] == before + len(extra)


def test_cli_refuses_findings_of_another_inventory(inputs, tmp_path):
    folder, source_map, _ = inputs
    findings = _findings_file(folder, tmp_path, manifest_sha="0" * 64)
    run = CliRunner().invoke(
        cli,
        ["--json", "inventory", "packages", str(folder), "--source-map", str(source_map)]
        + ["--findings", str(findings), "--out", str(tmp_path / "out")],
    )
    assert run.exit_code == 1
    assert "another inventory" in json.loads(run.output)["error"]
    assert not (tmp_path / "out").exists()


@pytest.mark.parametrize(
    ("edit", "match"),
    [
        (lambda d: d.update(schema_version=1), "re-run `crm inventory assess`"),
        (lambda d: d["findings"].append({"kind": "form", "key": "x", "class": "bad"}), "class"),
        (lambda d: d["findings"][-1].update(rule=123), "rule"),
        (lambda d: d["findings"][-1].update(rule="not-in-rules-hit"), "rules_hit"),
        (lambda d: d.update(target="not-a-target"), "target"),
        (lambda d: d.pop("rules_hit"), "rules_hit"),
        (lambda d: d["findings"].append({"kind": "form", "class": "clear"}), "key"),
    ],
)
def test_malformed_findings_file_is_refused(inputs, tmp_path, edit, match):
    folder, source_map, _ = inputs
    path = _findings_file(folder, tmp_path)
    data = json.loads(path.read_text(encoding="utf-8"))
    edit(data)
    path.write_text(json.dumps(data), encoding="utf-8")
    run = CliRunner().invoke(
        cli,
        ["--json", "inventory", "packages", str(folder), "--source-map", str(source_map)]
        + ["--findings", str(path), "--out", str(tmp_path / "out")],
    )
    assert run.exit_code == 1
    assert match in json.loads(run.output)["error"]


def test_findings_file_with_a_byte_order_mark_is_read(inputs, tmp_path):
    folder, source_map, _ = inputs
    path = _findings_file(folder, tmp_path)
    path.write_bytes(b"\xef\xbb\xbf" + path.read_bytes())
    run = CliRunner().invoke(
        cli,
        ["--json", "inventory", "packages", str(folder), "--source-map", str(source_map)]
        + ["--findings", str(path), "--out", str(tmp_path / "out")],
    )
    assert run.exit_code == 0, run.output


_STOCK_RIBBON = (
    '<RibbonDiffXml><CommandDefinitions><CommandDefinition Id="a"><Actions>'
    '<JavaScriptFunction Library="$webresource:stock_/a.js" FunctionName="A" />'
    '<JavaScriptFunction Library="$webresource:stock_/b.js" FunctionName="B" />'
    "</Actions></CommandDefinition></CommandDefinitions></RibbonDiffXml>"
)
"""A ribbon naming stock libraries a partial read leaves out, as a ribbon on a stock entity does."""
_PARTIAL_SCOPES = {
    "solutions": inv.Scope("solutions", ("Contoso",)),
    "default": inv.Scope("org", (), system="excluded"),
}


def _ribbon_inventory(tmp_path: Path, scope: inv.Scope, *, dynamic: bool) -> Path:
    folder = tmp_path / "inv"
    ribbon = _STOCK_RIBBON
    records = [_record("entity", {"logical_name": "new_project"}, folder)]
    if dynamic:
        records.append(
            _web_resource("new_/d.js", "Xrm.Navigation.openWebResource(page);\n", folder)
        )
        use = '<JavaScriptFunction Library="$webresource:new_/d.js" FunctionName="D" />'
        ribbon = ribbon.replace("</Actions>", use + "</Actions>")
    records.append(
        _record("ribbon", {"entity": "new_project"}, folder, files=[("ribbon.xml", ribbon)])
    )
    (tmp_path / "repo").mkdir()
    return _write(folder, records, scope)


@pytest.mark.parametrize("scope_name", ["solutions", "default"])
def test_a_miss_in_a_partial_read_is_out_of_scope(tmp_path, scope_name):
    folder = _ribbon_inventory(tmp_path, _PARTIAL_SCOPES[scope_name], dynamic=False)
    result = build_packages(folder, map_source(folder, tmp_path / "repo"))
    assert {(e.reason, e.reference) for e in result.unattached_out_of_scope} == {
        ("out_of_scope", "stock_/a.js"),
        ("out_of_scope", "stock_/b.js"),
    }


def test_a_miss_in_a_whole_org_read_stays_not_in_inventory(tmp_path):
    folder = _ribbon_inventory(tmp_path, inv.Scope("org", ()), dynamic=False)
    result = build_packages(folder, map_source(folder, tmp_path / "repo"))
    (package,) = result.packages
    assert {e.reason for e in package.edges} == {"not_in_inventory"}
    assert result.summary()["unknowns"] == 2
    assert result.summary()["out_of_scope"] == 0


def test_out_of_scope_edges_only_form_no_package_but_are_listed(tmp_path):
    folder = _ribbon_inventory(tmp_path, _PARTIAL_SCOPES["solutions"], dynamic=False)
    result = build_packages(folder, map_source(folder, tmp_path / "repo"))
    summary = result.summary()
    assert result.packages == ()
    assert (summary["unknowns"], summary["unattached_unknowns"], summary["out_of_scope"]) == (
        0,
        0,
        2,
    )
    assert [e["reference"] for e in result.index()["unattached_out_of_scope"]] == [
        "stock_/a.js",
        "stock_/b.js",
    ]


def test_out_of_scope_stays_out_of_the_unknown_totals_of_a_package(tmp_path):
    """Out-of-scope edges are listed, never dropped. The two unknowns are the dynamic edge
    and d.js's missing source status.
    """
    folder = _ribbon_inventory(tmp_path, _PARTIAL_SCOPES["solutions"], dynamic=True)
    result = build_packages(folder, map_source(folder, tmp_path / "repo"))
    (package,) = result.packages
    reasons = sorted(e.reason or "" for e in package.edges if e.target is None)
    assert reasons == ["dynamic", "out_of_scope", "out_of_scope"]
    assert package.unknowns() == 2
    summary = result.summary()
    assert (summary["unknowns"], summary["out_of_scope"]) == (2, 2)
    assert result.index()["packages"][0]["out_of_scope"] == 2


def test_cli_table_shows_the_out_of_scope_count(tmp_path):
    folder = _ribbon_inventory(tmp_path, _PARTIAL_SCOPES["solutions"], dynamic=False)
    source_map = tmp_path / "map.json"
    source_map.write_text(dump_source_map(map_source(folder, tmp_path / "repo")), encoding="utf-8")
    args = ["inventory", "packages", str(folder), "--source-map", str(source_map)]
    run = CliRunner().invoke(cli, [*args, "--out", str(tmp_path / "out")])
    assert run.exit_code == 0, run.output
    assert "out of scope" in run.output


def test_the_other_inventory_commands_still_render_their_table(inputs, tmp_path):
    folder, _, _ = inputs
    mapped = CliRunner().invoke(
        cli, ["inventory", "map-source", str(folder), "--repo", str(tmp_path / "repo")]
    )
    assert mapped.exit_code == 0, mapped.output
    assessed = CliRunner().invoke(
        cli,
        ["inventory", "assess", str(folder), "--target", "online", "--out", str(tmp_path / "a")],
    )
    assert assessed.exit_code == 0, assessed.output


def test_a_gap_on_the_empty_keyed_ribbon_attaches_to_its_package(inputs):
    folder, source_map, scenarios = inputs
    path = folder / inv.MANIFEST_NAME
    data = json.loads(path.read_text(encoding="utf-8"))
    data["gaps"].append({"kind": "ribbon", "key": "", "description": None, "reason": "unreadable"})
    path.write_text(json.dumps(data), encoding="utf-8")
    source_map.write_text(
        dump_source_map(map_source(folder, folder.parent / "repo")), encoding="utf-8"
    )

    result = build_packages(folder, read_source_map(source_map), scenarios)

    assert result.summary()["unattached_gaps"] == 1
    package = _package_of(result, "ribbon:")
    assert any(f.get("type") == "extraction_gap" for f in package.to_dict()["findings"])


def _process_id(name: str) -> str:
    """The component id of a named isolated process, or of the fixture's packaged one (approval)."""
    if name == "approval":
        return f"process:{PROCESS_KEY}"
    return f"process:{inv.component_key('process', ISOLATED[name])}"


def _isolated_inputs(tmp_path: Path):
    folder = _write_inventory(tmp_path / "inv", isolated=True)
    source_map = tmp_path / "source-map.json"
    source_map.write_text(
        dump_source_map(map_source(folder, _write_repo(tmp_path / "repo"))), encoding="utf-8"
    )
    return folder, source_map


def _process_findings(folder: Path, tmp_path: Path, hits: dict[str, str]) -> Path:
    """The assess output with each named process's findings replaced by one at the given class."""
    data = json.loads(dump_findings(assess(folder, "online")))
    keys = {_process_id(n).split(":", 1)[1] for n in hits} | {PROCESS_KEY}
    data["findings"] = [
        f for f in data["findings"] if not (f["kind"] == "process" and f["key"] in keys)
    ]
    for name, cls in hits.items():
        key = _process_id(name).split(":", 1)[1]
        data["findings"].append(
            {"kind": "process", "key": key, "class": cls, "rule": f"rule-{cls}", "reason": None,
             "evidence": {"field": "category", "value": 1}}
        )  # fmt: skip
        data["rules_hit"][f"rule-{cls}"] = {
            "class": cls,
            "title": "t",
            "fix": "f",
            "sources": [LEARN],
        }
    path = tmp_path / "process-findings.json"
    path.write_text(json.dumps(data), encoding="utf-8")
    return path


PROCESS_KEY = inv.component_key(
    "process", {"category": 0, "primary_entity": "new_project", "name": "Project approval"}
)
HITS = {"dialog": "deprecated", "workflow": "blocker", "optional": "optional", "unknown": "unknown"}


def _built(tmp_path: Path, hits: dict[str, str] | None = HITS, **kwargs):
    folder, source_map = _isolated_inputs(tmp_path)
    findings = (
        read_findings(_process_findings(folder, tmp_path, hits)) if hits is not None else None
    )
    return folder, build_packages(folder, read_source_map(source_map), None, findings, **kwargs)


def test_blocker_or_deprecated_process_finding_forms_a_package_of_one(tmp_path):
    _, result = _built(tmp_path)
    for name, cls in (("dialog", "deprecated"), ("workflow", "blocker")):
        package = _package_of(result, _process_id(name))
        assert package.members == (_process_id(name),)
        (finding,) = _compat(package)
        assert finding["class"] == cls and finding["rule"] == f"rule-{cls}"
        assert finding["evidence"] == {"field": "category", "value": 1}
        assert finding["sources"] == [LEARN]
        (requirement,) = _dicts(package.verification)
        assert requirement["kind"] == "process_trigger"
        assert requirement["details"]["category"] == ISOLATED[name]["category"]
        assert requirement["details"]["primary_entity"] == "new_project"
        assert package.id == "pkg-" + hashlib.sha256(_process_id(name).encode()).hexdigest()[:12]


def test_optional_or_unknown_process_finding_forms_no_package(tmp_path):
    _, result = _built(tmp_path)
    held = {m for p in result.packages for m in p.members}
    assert _process_id("optional") not in held and _process_id("unknown") not in held
    unplaced = {f["key"] for f in result.index()["compatibility"]["unplaced"]}
    assert {_process_id(n).split(":", 1)[1] for n in ("optional", "unknown")} <= unplaced
    assert result.summary()["compatibility"]["unplaced"] == len(result.unplaced)


def test_a_blocker_on_another_kind_still_forms_no_package(tmp_path):
    folder, source_map = _isolated_inputs(tmp_path)
    data = json.loads(_process_findings(folder, tmp_path, HITS).read_text(encoding="utf-8"))
    data["findings"].append(
        {
            "kind": "web_resource",
            "key": "new_/lonely.js",
            "class": "blocker",
            "rule": "rule-blocker",
            "reason": None,
            "evidence": {"field": "x", "value": 1},
        }
    )
    path = tmp_path / "other.json"
    path.write_text(json.dumps(data), encoding="utf-8")
    result = build_packages(folder, read_source_map(source_map), None, read_findings(path))
    assert "web_resource:new_/lonely.js" not in {m for p in result.packages for m in p.members}
    assert "new_/lonely.js" in {f["key"] for f in result.index()["compatibility"]["unplaced"]}


def test_a_process_already_in_a_package_forms_no_second_one(tmp_path):
    folder, source_map = _isolated_inputs(tmp_path)
    soft = read_findings(_process_findings(folder, tmp_path, {"approval": "optional"}))
    plain = build_packages(folder, read_source_map(source_map), None, soft)
    findings = read_findings(_process_findings(folder, tmp_path, {"approval": "blocker"}))
    found = build_packages(folder, read_source_map(source_map), None, findings)
    plugins = _package_of(found, "plugin_assembly:Contoso.Billing")
    assert plugins.id == _package_of(plain, "plugin_assembly:Contoso.Billing").id
    assert plugins.members == _package_of(plain, "plugin_assembly:Contoso.Billing").members
    own = [f for f in _compat(plugins) if f["component"] == f"process:{PROCESS_KEY}"]
    assert [f["class"] for f in own] == ["blocker"]
    assert len(found.packages) == len(plain.packages)
    members = [m for p in found.packages for m in p.members]
    assert len(members) == len(set(members))
    unplaced = {f["key"] for f in found.index()["compatibility"]["unplaced"]}
    assert PROCESS_KEY not in unplaced


def test_process_packages_leave_the_other_ids_and_bytes_alone(tmp_path):
    _, found = _built(tmp_path)
    _, base = _built(tmp_path / "base", hits={"dialog": "optional", "workflow": "optional"})
    assert {p.id for p in base.packages} < {p.id for p in found.packages}
    assert len(found.packages) == len(base.packages) + 2
    one, two, again = tmp_path / "one", tmp_path / "two", tmp_path / "again"
    write_packages(found, one)
    write_packages(base, two)
    write_packages(_built(tmp_path / "third")[1], again)
    for p in base.packages:
        assert (one / f"{p.id}.json").read_bytes() == (two / f"{p.id}.json").read_bytes()
    for p in one.iterdir():
        assert p.read_bytes() == (again / p.name).read_bytes()


def test_filters_apply_to_process_packages(tmp_path):
    _, every = _built(tmp_path)
    _, kept = _built(tmp_path / "f", in_use=True, exclude_unknown=True, sort="usage")
    ids = {p.id for p in every.packages}
    assert {p.id for p in kept.packages} <= ids
    assert len(kept.packages) + kept.usage_filtered == len(every.packages)
    assert kept.summary()["compatibility"]["unplaced"] == len(kept.unplaced)


def _packages_folder(tmp_path: Path):
    folder, result = _built(tmp_path)
    out = tmp_path / "packages"
    write_packages(result, out)
    return folder, out, result


def test_verify_judges_a_process_only_package(tmp_path):
    _, out, result = _packages_folder(tmp_path)
    package = _package_of(result, _process_id("dialog"))
    (req,) = _dicts(package.verification)
    env = {"profile": "test-org", "org": ORG}
    run = tmp_path / "run"

    def verdict(outcome: str | None, evidence=(), **extra) -> str:
        results = [] if outcome is None else [
            {"package": package.id, "requirement": req["id"], "outcome": outcome,
             "evidence": evidence, "environment": env, **extra}
        ]  # fmt: skip
        run.mkdir(exist_ok=True)
        data = {
            "schema_version": 1,
            "packages_sha256": read_packages(out).sha256,
            "results": results,
        }
        (run / "results.json").write_text(json.dumps(data), encoding="utf-8")
        res = CliRunner().invoke(
            cli, ["--json", "inventory", "verify", str(out), "--results", str(run / "results.json")]
        )
        assert res.exit_code == 0, res.output
        (found,) = [p for p in json.loads(res.output)["data"]["packages"] if p["id"] == package.id]
        return found["verdict"]

    body = b"ok\n"
    run.mkdir(exist_ok=True)
    (run / "e.txt").write_bytes(body)
    good = [{"path": "e.txt", "sha256": hashlib.sha256(body).hexdigest()}]
    assert verdict(None) == "not_tested"
    assert verdict("blocked", errors=["no org"]) == "blocked"
    assert verdict("pass") == "not_tested"
    assert verdict("pass", good) == "complete"


def test_convert_writes_no_ledger_entry_for_a_process_only_package(tmp_path):
    folder, out, _ = _packages_folder(tmp_path)
    findings = tmp_path / "process-findings.json"
    dest = tmp_path / "out"
    res = CliRunner().invoke(
        cli,
        ["--json", "inventory", "convert", str(folder), "--findings", str(findings),
         "--packages", str(out), "--out", str(dest)],
    )  # fmt: skip
    assert res.exit_code == 0, res.output
    entries = json.loads((dest / "ledger.json").read_text(encoding="utf-8"))["entries"]
    keys = {inv.component_key("process", f) for f in ISOLATED.values()}
    assert not [e for e in entries if e["kind"] == "process" and e["key"] in keys]


_PAGE = "new_/html/panel.html"
_OPENED = Edge("web_resource:new_/nav.js", f"web_resource:{_PAGE}", "open_web_resource")


def _navigation_inventory(tmp_path: Path, script: str) -> Path:
    folder = tmp_path / "inv"
    return _write(
        folder,
        [
            _web_resource("new_/nav.js", script, folder),
            _web_resource(_PAGE, "<html></html>\n", folder, "htm"),
        ],
    )


def _script_edges(tmp_path: Path, script: str) -> set[Edge]:
    folder = _navigation_inventory(tmp_path, script)
    return reference_edges(inv.read_inventory(folder), folder)


@pytest.mark.parametrize(
    "script",
    [
        f'Xrm.Navigation.navigateTo({{pageType: "webresource", webresourceName: "{_PAGE}"}});',
        f'navigateTo({{"pageType": "webresource", "webresourceName": "{_PAGE}"}});',
        f"var p = {{\n  webresourceName:\n    '{_PAGE.upper()}' // the panel\n}};\nnavigateTo(p);",
        f"var p = {{webresourceName: '{_PAGE}' /* the panel */, data: id}};",
        f'p.webresourceName = "{_PAGE}";\nnavigateTo(p);',
        f'p.webresourceName = "{_PAGE}"\nnavigateTo(p)',
        f'p["webresourceName"] = "{_PAGE}";',
        f'<script>p.webresourceName = "{_PAGE}"</script>',
        f'<script>\np.webresourceName = "{_PAGE}"\n</script>',
        f"<a onclick=\"p.webresourceName = '{_PAGE}'\">open</a>",
        f'navigateTo({{a: 1,\n  // which page?\n  webresourceName: "{_PAGE}"}});',
        f'<SCRIPT>p.webresourceName = "{_PAGE}"</SCRIPT>',
        f'<script>p.webresourceName = "{_PAGE}" // done </script>\n<p></p>',
        f'p.webresourceName = "{_PAGE}"\n++i;',
        f'p.webresourceName ??= "{_PAGE}";',
        f'p.webresourceName ||= "{_PAGE}";',
    ],
)
def test_a_literal_webresource_name_opens_the_page(tmp_path, script):
    assert _script_edges(tmp_path, script) == {_OPENED}


@pytest.mark.parametrize(
    ("script", "expression"),
    [
        ("navigateTo({webresourceName: name});", "name"),
        ('navigateTo({webresourceName: "new_/html/" + n, data: d});', '"new_/html/" + n'),
        ('p.webresourceName = "new_/html/"\n  + n;', '"new_/html/"\n  + n'),
        (f'navigateTo({{webresourceName: a ? "{_PAGE}" : b}});', f'a ? "{_PAGE}" : b'),
        ("p.webresourceName = pick(a, b);", "pick(a, b)"),
        ('<a onclick="p.webresourceName = name">open</a>', "name"),
        ('<a onclick="p.webresourceName = pick(a)">open</a>', "pick(a)"),
        ("<a onclick=\"p.webresourceName = 'new_/' + n\">open</a>", "'new_/' + n"),
        ('p.webresourceName = typeof "x";', 'typeof "x"'),
        ('p.webresourceName = "new_/html/" +\n  n;', '"new_/html/" +\n  n'),
        (f'p.webresourceName = "{_PAGE}"\n// suffix\n+ n;', f'"{_PAGE}"\n \n+ n'),
        ("p.webresourceName = pick(a;\nrun();\n", "pick(a;"),
        ('p.webresourceName = "x" + s.replace(/`/g, "");\nrun();\n', '"x" + s.replace(/`/g, "");'),
        (
            f'p.webresourceName = "{_PAGE}"\n+ s.replace(/\'/g, "");\r\nrun();\n',
            f'"{_PAGE}"\n+ s.replace(/\'/g, "");',
        ),
        ("p.webresourceName = `new_/html/${n}`;", "`new_/html/${n}`"),
    ],
)
def test_a_built_webresource_name_is_a_dynamic_unknown(tmp_path, script, expression):
    assert _script_edges(tmp_path, script) == {
        Edge("web_resource:new_/nav.js", None, "unknown", "dynamic", expression)
    }


@pytest.mark.parametrize(
    "script",
    [
        f'if (p.webresourceName === "{_PAGE}") {{}}',
        f'if (p.webresourceName == "{_PAGE}") {{}}',
        f'if (p["webresourceName"] !== "{_PAGE}") {{}}',
        "var x = ok ? webresourceName : fallback;",
        "var x = ok ? p.webresourceName : fallback;",
        f'var x = p.webresourceName ? p.webresourceName : "{_PAGE}";',
    ],
)
def test_reading_a_webresource_name_opens_nothing(tmp_path, script):
    assert _script_edges(tmp_path, script) == set()


_QUOTES = ["&quot;", "&#34;", "&#x22;", "&apos;", "&#39;", "&#x27;"]


@pytest.mark.parametrize(
    "script",
    [
        f"openWebResource(`{_PAGE}`);",
        f"Xrm.Navigation.openWebResource(`{_PAGE.upper()}`, null, {{width: 1}});",
        f"navigateTo({{webresourceName: `{_PAGE}`, data: id}});",
        f"p.webresourceName = `{_PAGE}`;",
        *(f'<a onclick="openWebResource({q}{_PAGE}{q})">x</a>' for q in _QUOTES),
        *(f'<a onclick="openWebResource({q}{_PAGE}{q}, d); run();">x</a>' for q in _QUOTES),
        *(f'<a onclick="navigateTo({{webresourceName: {q}{_PAGE}{q}}})">x</a>' for q in _QUOTES),
        *(
            f'<a onclick="navigateTo({{webresourceName: {q}{_PAGE}{q}, data: id}})">x</a>'
            for q in _QUOTES
        ),
        *(f'<a onclick="p.webresourceName = {q}{_PAGE}{q}; run();">x</a>' for q in _QUOTES),
        *(
            f'<a onclick="navigateTo({{{q}webresourceName{q}: {q}{_PAGE}{q}}})">x</a>'
            for q in _QUOTES
        ),
    ],
)
def test_a_template_or_entity_quoted_name_opens_the_page(tmp_path, script):
    assert _script_edges(tmp_path, script) == {_OPENED}


@pytest.mark.parametrize(
    ("script", "expression"),
    [
        ("openWebResource(`new_/html/${n}`);", "`new_/html/${n}`"),
        ("navigateTo({webresourceName: `new_/html/${n}`});", "`new_/html/${n}`"),
        ('<a onclick="openWebResource(&quot;new_/html/&quot; + n)">x</a>', '"new_/html/" + n'),
        (
            '<a onclick="navigateTo({webresourceName: &quot;new_/html/&quot; + n})">x</a>',
            '"new_/html/" + n',
        ),
        ('s = `<a onclick="openWebResource(&quot;${page}&quot;)">x</a>`;', '"${page}"'),
        ('s = `<a onclick="navigateTo({webresourceName: &#39;${page}&#39;})">x</a>`;', "'${page}'"),
    ],
)
def test_a_built_template_or_entity_quoted_name_is_one_dynamic_unknown(
    tmp_path, script, expression
):
    assert _script_edges(tmp_path, script) == {
        Edge("web_resource:new_/nav.js", None, "unknown", "dynamic", expression)
    }


def test_a_missing_webresource_name_is_the_open_web_resource_unknown(tmp_path):
    name = "new_/gone.html"
    navigated = _script_edges(tmp_path / "a", f'navigateTo({{webresourceName: "{name}"}});')
    opened = _script_edges(tmp_path / "b", f'Xrm.Navigation.openWebResource("{name}");')
    assert navigated == opened
    assert {(e.reason, e.reference) for e in navigated} == {("not_in_inventory", name)}


def test_a_navigated_page_joins_the_package_of_its_caller(tmp_path):
    script = f'navigateTo({{pageType: "webresource", webresourceName: "{_PAGE}"}});'
    folder = _navigation_inventory(tmp_path, script)
    repo = tmp_path / "repo"
    repo.mkdir()
    (repo / "nav.js").write_bytes(script.encode("utf-8"))
    (package,) = build_packages(folder, map_source(folder, repo)).packages
    assert package.members == (f"web_resource:{_PAGE}", "web_resource:new_/nav.js")
