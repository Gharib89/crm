"""`crm inventory convert --repo`: what the plug-in project retarget reads around the project:
its compiled files, and the library projects it references (ADR 0034).
"""

# pyright: basic

from __future__ import annotations

import json
import os
import xml.etree.ElementTree as ET
from collections.abc import Mapping
from pathlib import Path

import pytest
from click.testing import CliRunner

from crm.cli import cli
from crm.tests.test_inventory_convert_csproj import CLIENT_REF, World, _project

CLIENT = "src/Contoso.Client/Contoso.Client.csproj"
PLUGINS = "src/Contoso.Plugins/Contoso.Plugins.csproj"
LIBRARY = "src/Contoso.Shared/Contoso.Shared.csproj"
USERS = (CLIENT, PLUGINS)
PLAIN = "using System;\nnamespace Contoso { public class AccountPlugin { } }\n"
SOURCES: dict[str, str | bytes] = {
    f"src/{name}/{path}": PLAIN
    for name in ("Contoso.Client", "Contoso.Plugins", "Contoso.Shared", "Contoso.Middle")
    for path in ("AccountPlugin.cs", "Properties/AssemblyInfo.cs")
}
COMPILE = '<Compile Include="AccountPlugin.cs" />'
END = "\n</Project>"
TASK = (
    '<ReadLinesFromFile File="s.txt"><Output TaskParameter="Lines" ItemName="Compile" />'
    "</ReadLinesFromFile>"
)


def _convert(root: Path, files: Mapping[str, str | bytes]) -> tuple[World, dict]:
    """Run the command over the repository *files* on top of the default ones; its ledger."""
    root.mkdir(parents=True, exist_ok=True)
    world = World(root, {**SOURCES, **files})
    args = ["--json", "inventory", "convert", str(world.inventory)]
    args += ["--findings", str(world.findings), "--packages", str(world.packages)]
    args += ["--source-map", str(world.source_map), "--repo", str(world.repo)]
    res = CliRunner().invoke(cli, args + ["--out", str(world.out)])
    assert res.exit_code == 0, res.output
    return world, json.loads((world.out / "ledger.json").read_text(encoding="utf-8"))


def _entry(ledger: dict, path: str) -> dict:
    (entry,) = [e for e in ledger["entries"] if e["repo_path"] == path]
    return entry


def _patched(world: World, entry: dict) -> ET.Element:
    return ET.fromstring((world.out / entry["files"]["patched"]).read_text(encoding="utf-8"))


def _client(compile_items: str = COMPILE) -> str:
    return _project("Contoso.Client", extra_reference=CLIENT_REF).replace(COMPILE, compile_items)


def _kept(world: World, ledger: dict) -> str:
    """The manual-review reason of a project that kept its Microsoft.Xrm.Client reference."""
    entry = _entry(ledger, CLIENT)
    (review,) = entry["manual_review"]
    assert review["line"] is not None and "Microsoft.Xrm.Client" in review["reason"]
    names = [r.get("Include", "") for r in _patched(world, entry).iter("Reference")]
    assert any(n.startswith("Microsoft.Xrm.Client") for n in names)
    assert not any("removed" in n for n in entry["notes"])
    return review["reason"]


def _assert_dropped(world: World, ledger: dict) -> None:
    entry = _entry(ledger, CLIENT)
    assert entry["status"] == "patched" and entry["manual_review"] == []
    assert not any(
        "Microsoft.Xrm.Client" in r.get("Include", "")
        for r in _patched(world, entry).iter("Reference")
    )
    (note,) = [n for n in entry["notes"] if "removed" in n]
    assert "Microsoft.Xrm.Client" in note and "no file the project compiles" in note


def test_an_unused_xrm_client_reference_is_removed_and_the_ledger_says_why(tmp_path: Path) -> None:
    _assert_dropped(*_convert(tmp_path, {}))


@pytest.mark.parametrize(
    "source",
    [
        "// using Microsoft.Xrm.Client;\nclass A { }\n",
        '/* Microsoft.Xrm.Client.X */ class A { string s = "Microsoft.Xrm.Client.Y"; }\n',
        "using Microsoft.Xrm.Sdk.Client;\nclass A { OrganizationServiceContext c; }\n",
        "using Entity = Microsoft.Xrm.Sdk.Entity;\nclass A { object Client; }\n",
        "using X = Microsoft.Xrm;\nclass A { X.Sdk.Entity e; object Client; }\n",
        "using Microsoft.Xrm.ClientExtras;\nclass A { }\n",
    ],
)
def test_text_that_does_not_name_the_namespace_is_not_a_use(tmp_path: Path, source: str) -> None:
    _assert_dropped(*_convert(tmp_path, {"src/Contoso.Client/AccountPlugin.cs": source}))


@pytest.mark.parametrize(
    "source",
    [
        "using Microsoft.Xrm.Client;\nclass A { }\n",
        "using Microsoft.Xrm.Client.Services;\nclass A { }\n",
        "class A { global::Microsoft.Xrm.Client.CrmConnection c; }\n",
        "class A { object c = new Microsoft . Xrm\n . /* x */ Client.CrmConnection(); }\n",
        "using X = Microsoft.Xrm;\nclass A { X.Client.CrmConnection c; }\n",
        "using M = Microsoft;\nclass A { M.Xrm.Client.CrmConnection c; }\n",
        "using X = Microsoft.Xrm /* c */;\nclass A { X.Client.CrmConnection c; }\n",
        "using @X = Microsoft.Xrm;\nclass A { X.Client.CrmConnection c; }\n",
        "using A = Microsoft;\nnamespace N { using B = A.Xrm; class C { B.Client.D c; } }\n",
        "using A = Microsoft.Xrm;\nnamespace N { using B = A; class C { B.Client.D c; } }\n",
        "namespace Microsoft.Contoso { using B = Xrm; class C { B.Client.D c; } }\n",
        "namespace @Microsoft.Contoso { class C { Xrm.Client.CrmConnection c; } }\n",
        "namespace Microsoft.Xrm.Contoso { class A { Client.CrmConnection c; } }\n",
        "namespace Microsoft { namespace Contoso { class A { Xrm.Client.CrmConnection c; } } }\n",
        "#if DEBUG\nclass A { }\n#else\nusing Microsoft.Xrm.Client;\n#endif\n",
        "using Microsoft.Xrm.Client;\nclass A { }\n".encode("utf-16"),
        b"// caf\xe9\nusing Microsoft.Xrm.Client;\nclass A { }\n",
    ],
)
def test_a_used_xrm_client_reference_keeps_its_manual_review_line(
    tmp_path: Path, source: str | bytes
) -> None:
    reason = _kept(*_convert(tmp_path, {"src/Contoso.Client/AccountPlugin.cs": source}))
    assert "src/Contoso.Client/AccountPlugin.cs names" in reason


@pytest.mark.parametrize(
    ("item", "path"),
    [
        ('Include="obj\\Early.g.cs"', "src/Contoso.Client/obj/Early.g.cs"),
        ('Include="..\\Common\\Early.cs"', "src/Common/Early.cs"),
        ('Include="GENERATED\\early.g.cs"', "src/Contoso.Client/Generated/Early.G.cs"),
        ('Include="Generated\\**\\*.cs"', "src/Contoso.Client/Generated/a/b/Early.CS"),
        ('Include="One.cs;$(MSBuildProjectDirectory)\\E.cs"', "src/Contoso.Client/E.cs"),
        ('Include="My%20Entities.cs"', "src/Contoso.Client/My Entities.cs"),
    ],
)
def test_a_use_in_any_file_the_project_compiles_counts(
    tmp_path: Path, item: str, path: str
) -> None:
    files = {
        CLIENT: _client(f"{COMPILE}<Compile {item} />"),
        "src/Contoso.Client/One.cs": PLAIN,
        path: "// <auto-generated/>\nusing Microsoft.Xrm.Client;\nclass E { }\n",
    }
    assert f"{path} names" in _kept(*_convert(tmp_path, files))


def test_a_use_in_a_file_the_project_does_not_compile_is_not_a_use(tmp_path: Path) -> None:
    source = "using Microsoft.Xrm.Client;\nclass Old { }\n"
    _assert_dropped(*_convert(tmp_path, {"src/Contoso.Client/Old.cs": source}))


@pytest.mark.parametrize(
    ("text", "want"),
    [
        (_client('<Compile Include="Missing.g.cs" />'), "Missing.g.cs cannot be resolved"),
        (_client('<Compile Include="$(Generated)\\A.cs" />'), "$(Generated)\\A.cs"),
        (_client('<Compile Include="@(Made)" />'), "@(Made)"),
        (_client('<Compile Include="..\\..\\..\\Out\\*.cs" />'), "..\\..\\..\\Out\\*.cs"),
        (_client('<Compile Include="C:\\gen\\*.cs" />'), "C:\\gen\\*.cs"),
        (_client('<Compile Include="\\gen\\*.cs" />'), "\\gen\\*.cs"),
        (_client().replace(END, f'\n<Target Name="Add">{TASK}</Target>' + END), "@(Compile)"),
        (
            _client().replace(END, '\n<Import Project="..\\Tasks.targets" />' + END),
            "..\\Tasks.targets",
        ),
        (
            _client().replace(END, '\n<Import Project="..\\Shared.projitems" />' + END),
            "..\\Shared.projitems",
        ),
        (
            _client().replace(END, '\n<Import Project="$(Tools)\\X.targets" />' + END),
            "$(Tools)\\X.targets",
        ),
        (
            _client().replace(
                END,
                "\n<PropertyGroup><PostBuildEvent>copy Microsoft.Xrm.Client.dll x</PostBuildEvent>"
                "</PropertyGroup>" + END,
            ),
            "elsewhere in the project",
        ),
    ],
    ids=[
        *("missing", "property", "item-list", "outside-wildcard", "drive-wildcard"),
        *("rooted-wildcard", "task-output", "imported-task-output"),
        *("shared-items", "unknown-import", "build-event"),
    ],
)
def test_a_project_whose_compiled_files_cannot_be_settled_keeps_the_reference(
    tmp_path: Path, text: str, want: str
) -> None:
    items = '<Project><ItemGroup><Compile Include="a.cs" /></ItemGroup></Project>'
    files = {
        CLIENT: text,
        "src/Shared.projitems": items,
        "src/Tasks.targets": f"<Project><Target Name='Add'>{TASK}</Target></Project>",
    }
    reason = _kept(*_convert(tmp_path, files))
    assert want in reason


def test_a_wildcard_that_may_cross_a_link_keeps_the_reference(tmp_path: Path) -> None:
    shared = tmp_path / "shared"
    shared.mkdir()
    (shared / "A.cs").write_text("using Microsoft.Xrm.Client;\n", encoding="utf-8")
    linked = tmp_path / "repo" / "src" / "Linked"
    linked.parent.mkdir(parents=True)
    linked.symlink_to(shared)
    files = {CLIENT: _client('<Compile Include="..\\Linked\\**\\*.cs" />')}
    assert "Linked\\**\\*.cs" in _kept(*_convert(tmp_path, files))


def test_a_link_a_wildcard_cannot_reach_does_not_hold_the_reference(tmp_path: Path) -> None:
    link = tmp_path / "repo" / "src" / "Contoso.Client.docs"
    link.parent.mkdir(parents=True)
    link.symlink_to(tmp_path)
    files = {CLIENT: _client('<Compile Include="*.cs;Properties\\**\\*.cs" />')}
    _assert_dropped(*_convert(tmp_path, files))


def test_a_wildcard_over_a_folder_that_cannot_be_listed_keeps_the_reference(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    listing = os.scandir

    def scandir(path: str) -> object:
        if Path(path).as_posix().endswith("Contoso.Client/Gen"):
            raise PermissionError(13, "Permission denied", str(path))
        return listing(path)

    monkeypatch.setattr(os, "scandir", scandir)
    files = {
        CLIENT: _client('<Compile Include="Gen\\*.cs" />'),
        "src/Contoso.Client/Gen/A.cs": "using Microsoft.Xrm.Client;\n",
    }
    assert "Gen\\*.cs" in _kept(*_convert(tmp_path, files))


@pytest.mark.parametrize("name", ["Directory.Build.props", "directory.build.targets"])
def test_a_build_file_msbuild_imports_by_itself_is_read(tmp_path: Path, name: str) -> None:
    adds = '<Project><ItemGroup><Compile Include="a.cs" /></ItemGroup></Project>'
    reason = _kept(*_convert(tmp_path / "adds", {f"src/{name}": adds}))
    assert f"src/{name} may add" in reason
    nearest = {f"src/{name}": "<Project />", name: adds}
    _assert_dropped(*_convert(tmp_path / "nearest", nearest))


CONTEXT = (
    "namespace S { public class Ctx : Microsoft.Xrm.Client.CrmOrganizationServiceContext { } }\n"
)


@pytest.mark.parametrize("library", ["old-style", "sdk-style", "sdk-element"])
def test_a_library_that_uses_the_namespace_keeps_the_reference_of_its_users(
    tmp_path: Path, library: str
) -> None:
    """The compiler asks for the assembly of a base type wherever an inherited member is used."""
    shared = _project("Contoso.Shared", extra_reference=CLIENT_REF)
    items = f"<ItemGroup>{CLIENT_REF}</ItemGroup></Project>"
    if library == "sdk-style":
        shared = f'<Project Sdk="Microsoft.NET.Sdk">{items}'
    elif library == "sdk-element":
        shared = f'<Project><Sdk Name="Microsoft.NET.Sdk" />{items}'
    files = {
        CLIENT: _uses("Contoso.Client", "Contoso.Middle").replace(COMPILE, COMPILE + CLIENT_REF),
        "src/Contoso.Middle/Contoso.Middle.csproj": _uses("Contoso.Middle", "Contoso.Shared"),
        LIBRARY: shared,
        "src/Contoso.Shared/AccountPlugin.cs": CONTEXT,
    }
    reason = _kept(*_convert(tmp_path, files))
    assert f"it references {LIBRARY}: src/Contoso.Shared/AccountPlugin.cs names" in reason


def test_a_library_that_does_not_use_the_namespace_holds_no_reference(tmp_path: Path) -> None:
    text = _uses("Contoso.Client", "Contoso.Shared").replace(COMPILE, COMPILE + CLIENT_REF)
    shared = _project("Contoso.Shared", extra_reference=CLIENT_REF)
    _assert_dropped(*_convert(tmp_path, {CLIENT: text, LIBRARY: shared}))


def test_a_library_given_the_assembly_by_a_build_file_keeps_the_reference(tmp_path: Path) -> None:
    text = _uses("Contoso.Client", "Contoso.Shared").replace(COMPILE, COMPILE + CLIENT_REF)
    files = {
        CLIENT: text,
        LIBRARY: _project("Contoso.Shared"),
        "src/Contoso.Shared/Directory.Build.props": f"<Project><ItemGroup>{CLIENT_REF}"
        "</ItemGroup></Project>",
        "src/Contoso.Shared/AccountPlugin.cs": CONTEXT,
    }
    assert f"it references {LIBRARY}" in _kept(*_convert(tmp_path, files))


def test_a_library_project_in_an_encoding_no_parser_reads_keeps_the_reference(
    tmp_path: Path,
) -> None:
    text = _uses("Contoso.Client", "Contoso.Shared").replace(COMPILE, COMPILE + CLIENT_REF)
    shared = _project("Contoso.Shared").replace("utf-8", "gb2312")
    assert "gb2312" in shared
    world, ledger = _convert(tmp_path, {CLIENT: text, LIBRARY: shared})
    reason = "the project declares an encoding that is not supported"
    assert f"it references {LIBRARY}: {reason}" in _kept(world, ledger)


@pytest.mark.parametrize("broken", ["&", "<Unclosed>"])
def test_a_library_project_that_does_not_parse_keeps_the_reference(
    tmp_path: Path, broken: str
) -> None:
    text = _uses("Contoso.Client", "Contoso.Shared").replace(COMPILE, COMPILE + CLIENT_REF)
    shared = _project("Contoso.Shared", extra_reference=CLIENT_REF).replace(END, broken + END)
    reason = _kept(*_convert(tmp_path, {CLIENT: text, LIBRARY: shared}))
    assert f"it references {LIBRARY}: the project is not well-formed XML" in reason


def test_a_library_that_is_not_read_keeps_the_reference(tmp_path: Path) -> None:
    text = _uses("Contoso.Client", "Contoso.Gone").replace(COMPILE, COMPILE + CLIENT_REF)
    _, ledger = _convert(tmp_path, {CLIENT: text})
    kept, outside = _entry(ledger, CLIENT)["manual_review"]
    assert "Microsoft.Xrm.Client" in kept["reason"] and "Contoso.Gone" in kept["reason"]
    assert "not retargeted" in outside["reason"]


def test_a_compiled_file_with_syntax_errors_keeps_the_reference(tmp_path: Path) -> None:
    source = "class A { void M( { Xrm Client\n"
    reason = _kept(*_convert(tmp_path, {"src/Contoso.Client/AccountPlugin.cs": source}))
    assert "src/Contoso.Client/AccountPlugin.cs cannot be read" in reason


def test_an_import_that_compiles_nothing_does_not_hold_the_reference(tmp_path: Path) -> None:
    text = _client().replace(
        END,
        '\n<Import Project="..\\Sign.targets" />'
        '<Import Project="$(SolutionDir)\\.nuget\\NuGet.targets" />'
        '<Import Project="$(VSToolsPath)\\X.targets" />' + END,
    )
    files = {CLIENT: text, "src/Sign.targets": "<Project><Target Name='Sign' /></Project>"}
    _assert_dropped(*_convert(tmp_path, files))


def test_the_ledger_states_the_framework_floor_and_the_advised_version(tmp_path: Path) -> None:
    text = _project("Contoso.Client").replace("v4.0", "v4.8")
    _, ledger = _convert(tmp_path, {CLIENT: text})
    (note,) = _entry(ledger, PLUGINS)["notes"]
    assert "net462" in note and "floor" in note
    assert "advises" in note and "4.8" in note and "online" in note and "on-premises" in note
    assert "notes" not in _entry(ledger, CLIENT)


def _uses(name: str, *libraries: str) -> str:
    items = "".join(f'<ProjectReference Include="..\\{lib}\\{lib}.csproj" />' for lib in libraries)
    return _project(name).replace(END, f"\n<ItemGroup>{items}</ItemGroup>{END}")


def test_a_library_two_plugin_projects_reference_is_planned_once(tmp_path: Path) -> None:
    """The console tool is no plug-in, but the retarget of the library affects it too."""
    tool = _uses("Contoso.Tool", "Contoso.Shared").replace("Library", "Exe")
    world, ledger = _convert(
        tmp_path,
        {
            CLIENT: _uses("Contoso.Client", "contoso.shared"),
            PLUGINS: _uses("Contoso.Plugins", "Contoso.Shared"),
            LIBRARY: _project("Contoso.Shared", extra_reference=CLIENT_REF),
            "tools/Contoso.Tool/Contoso.Tool.csproj": tool.replace("..\\", "..\\..\\src\\"),
        },
    )
    entry = _entry(ledger, LIBRARY)
    assert (entry["kind"], entry["key"], entry["status"]) == ("project", LIBRARY, "patched")
    assert entry["used_by"] == [CLIENT, PLUGINS, "tools/Contoso.Tool/Contoso.Tool.csproj"]
    assert entry["package"] == _entry(ledger, PLUGINS)["package"] != "unpackaged"
    assert _patched(world, entry).get("Sdk") == "Microsoft.NET.Sdk"
    assert any("removed" in n for n in entry["notes"])
    assert len(list(world.out.rglob("*Contoso.Shared*.patched.csproj"))) == 1
    assert "used_by" not in _entry(ledger, PLUGINS)

    res = CliRunner().invoke(
        cli, ["--json", "inventory", "check-applied", str(world.out), "--repo", str(world.repo)]
    )
    rows = json.loads(res.output)["data"]["rows"]
    assert {(r["path"], r["status"]) for r in rows} >= {(LIBRARY, "not_applied")}


@pytest.mark.parametrize(
    ("include", "library"),
    [
        ('"..\\My%20Lib\\L.csproj"', "src/My Lib/L.csproj"),
        ('"..\\R&amp;D\\L.csproj"', "src/R&D/L.csproj"),
        ('"$(MSBuildProjectDirectory)\\..\\L\\L.csproj"', "src/L/L.csproj"),
        ("'..\\L\\L.csproj'", "src/L/L.csproj"),
        ('"..\\L\\L.csproj;..\\Contoso.Client\\Contoso.Client.csproj"', "src/L/L.csproj"),
        ('"..\\L\\L.csproj;\n  ..\\Contoso.Client\\Contoso.Client.csproj"', "src/L/L.csproj"),
        ('"" Condition="false" /><ProjectReference Include="..\\L\\L.csproj"', "src/L/L.csproj"),
    ],
)
def test_a_library_is_found_however_its_path_is_written(
    tmp_path: Path, include: str, library: str
) -> None:
    text = _uses("Contoso.Plugins", "X").replace('"..\\X\\X.csproj"', include)
    _, ledger = _convert(tmp_path, {PLUGINS: text, library: _project("L")})
    assert _entry(ledger, library)["used_by"] == [PLUGINS]
    assert _entry(ledger, PLUGINS)["manual_review"] == []


@pytest.mark.parametrize(
    "path", ["$(SolutionDir)src\\L\\L.csproj", "@(Libraries)", "..\\L\\*.csproj"]
)
def test_a_reference_only_a_build_resolves_says_so(tmp_path: Path, path: str) -> None:
    text = _uses("Contoso.Plugins", "X").replace("..\\X\\X.csproj", path)
    _, ledger = _convert(tmp_path, {PLUGINS: text, "src/L/L.csproj": _project("L")})
    (review,) = _entry(ledger, PLUGINS)["manual_review"]
    assert path in review["reason"] and "only a build resolves" in review["reason"]
    assert review["line"] is not None


@pytest.mark.parametrize(("include", "shared"), [("..\\L\\L.csproj", 1), ("@(Libraries)", 0)])
def test_projects_that_share_an_unresolved_reference_share_no_library(
    tmp_path: Path, include: str, shared: int
) -> None:
    """Each project sets its own item list, so the same text can name two libraries."""
    text = {p: _uses(p.split("/")[1], "L").replace("..\\L\\L.csproj", include) for p in USERS}
    world, _ = _convert(tmp_path, text)
    saved = tmp_path / "map.json"
    args = ["--json", "inventory", "map-source", str(world.inventory), "--repo", str(world.repo)]
    res = CliRunner().invoke(cli, [*args, "--out", str(saved)])
    assert res.exit_code == 0, res.output
    assert len(json.loads(saved.read_text(encoding="utf-8"))["shared_projects"]) == shared


def test_a_library_is_followed_through_a_library(tmp_path: Path) -> None:
    base = "src/Contoso.Base/Contoso.Base.csproj"
    files = {
        PLUGINS: _uses("Contoso.Plugins", "Contoso.Shared"),
        LIBRARY: _uses("Contoso.Shared", "Contoso.Base"),
        base: _uses("Contoso.Base", "Contoso.Shared"),
    }
    _, ledger = _convert(tmp_path, files)
    assert _entry(ledger, LIBRARY)["used_by"] == [base, PLUGINS]
    assert _entry(ledger, base)["used_by"] == [LIBRARY]


def test_a_referenced_plugin_project_keeps_its_one_assembly_entry(tmp_path: Path) -> None:
    _, ledger = _convert(tmp_path, {PLUGINS: _uses("Contoso.Plugins", "Contoso.Client")})
    entry = _entry(ledger, CLIENT)
    assert entry["kind"] == "plugin_assembly" and entry["used_by"] == [PLUGINS]


def test_a_reference_in_an_xml_comment_is_not_followed(tmp_path: Path) -> None:
    text = _uses("Contoso.Plugins", "Contoso.Shared")
    text = text.replace("<ProjectReference", "<!-- <ProjectReference").replace(
        "</ItemGroup>" + END, "--></ItemGroup>" + END
    )
    _, ledger = _convert(tmp_path, {PLUGINS: text, LIBRARY: _project("Contoso.Shared")})
    assert [e for e in ledger["entries"] if e["key"] == LIBRARY] == []


@pytest.mark.parametrize("written", ["Contoso.Gone", "Contoso%2EGone", "Contoso&#46;Gone"])
def test_a_referenced_project_outside_the_repository_is_a_manual_review_line(
    tmp_path: Path, written: str
) -> None:
    event = "<PropertyGroup><PreBuildEvent>a%0D%0Ab&#10;c</PreBuildEvent></PropertyGroup>"
    text = _uses("Contoso.Plugins", written).replace("<ItemGroup>", f"{event}<ItemGroup>", 1)
    _, ledger = _convert(tmp_path, {PLUGINS: text})
    (review,) = _entry(ledger, PLUGINS)["manual_review"]
    assert "src/Contoso.Gone/Contoso.Gone.csproj" in review["reason"]
    lines = text.splitlines()
    assert "<ProjectReference" in lines[review["line"] - 1]
