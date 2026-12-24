"""`crm inventory convert`: context calls in HTML pages and through ``parent.Xrm`` (#1443).

One inventory holds a page per case, with a form, a dashboard and a sitemap that open them. It
runs through `assess`, `packages` and the `convert` CLI, then each test asserts the ledger and
the files under `--out`.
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
from crm.core.inventory_source_map import map_source
from crm.tests.test_inventory_convert import _record as _web
from crm.tests.test_inventory_convert_odata import SVC, _entity, _write
from crm.tests.test_inventory_packages import _record

GC = "Xrm.Utility.getGlobalContext()"
CTX = "Xrm.Page.context"
PAGE_RULE, URL_RULE = "web-resource-xrm-page", "web-resource-get-server-url"
SETTINGS_RULE = "web-resource-context-settings"
CLIENT_CONTEXT = '<script src="../ClientGlobalContext.js.aspx"></script>'
READ = (
    "var req = new XMLHttpRequest();\n"
    f'req.open("GET", "{SVC}/AccountSet?$select=Name", false);\nreq.send();\n'
)


def _html(*scripts: str, head: str = "", body: str = "<body></body>") -> str:
    code = "\n".join(f"<script>\n{s}</script>" for s in scripts)
    return f"<html>\n<head>\n{head}\n{code}\n</head>\n{body}\n</html>\n"


def _src(library: str) -> str:
    return f'<script src="../scripts/{library}.js"></script>'


CALLS = (
    f"var u = parent.{CTX}.getServerUrl();\n"
    f"var n = window.parent.{CTX}.getUserName();\n"
    f"var v = parent.{CTX}.getVersion();\n"
)
FORM_PAGES = {
    "calls": _html(CALLS),
    "mixed": _html(
        "var a = 1;\n",
        f"var v = parent.{CTX}.getVersion();\nvar x = parent.Xrm.Page.getAttribute('name');\n"
        "var p = parent.Xrm.Page;\n",
    ),
    "both": _html(f"var v = parent.{CTX}.getVersion();\n"),
    "shadow": _html("var parent = {};\n", f"var v = parent.{CTX}.getVersion();\n"),
    "others": _html(
        f"var a = top.{CTX}.getVersion();\nvar b = window.{CTX}.getVersion();\n"
        f"var c = parent.parent.{CTX}.getVersion();\nvar d = opener.{CTX}.getVersion();\n"
        f"var e = parent?.{CTX}.getVersion();\n"
    ),
    "handler": _html(
        f"var v = parent.{CTX}.getVersion();\n",
        body=f'<body>\n<!-- {CTX} -->\n<a onclick="go(parent.{CTX}.getVersion())">x</a></body>',
    ),
    "comment": _html(f"// parent.{CTX}.getVersion()\n"),
    "odata": _html(f"var v = parent.{CTX}.getVersion();\n{READ}"),
    "sets": _html(f"parent.Xrm = fake;\nvar v = parent.{CTX}.getVersion();\n"),
    "reframed": _html(f"window.parent = fake;\nvar v = parent.{CTX}.getVersion();\n"),
    "loads": _html(f"var v = parent.{CTX}.getVersion();\n", head=_src("frame")),
    "loads-opener": _html(f"var v = parent.{CTX}.getVersion();\n", head=_src("opener")),
    "local": _html(f"var v = parent.{CTX}.getVersion();\n", head=_src("local")),
    "half": _html(f"var v = parent.{CTX}.getVersion();\nvar w = {CTX}.getVersion();\n"),
    "attribute": _html(body=f'<body><a onclick="go(parent.{CTX}.getVersion())">x</a></body>'),
    "navigated": _html(f"var v = parent.{CTX}.getVersion();\n"),
    "templated": _html(f"var v = parent.{CTX}.getVersion();\n"),
    "quoted": _html(f"var v = parent.{CTX}.getVersion();\n"),
}
FRAME = "WebResources/new_/scripts/frame.js"
FORM_PAGES |= {
    f"address-{n}": _html(f"var v = parent.{CTX}.getVersion();\n", head=head)
    for n, head in {
        "org": f'<script src="/Contoso/{FRAME}"></script>',
        "host": f'<script src="https://internalcrm.contoso.local/Contoso/{FRAME}?v=1"></script>',
        "base": '<base href="/Contoso/WebResources/new_/"><script src="scripts/frame.js"></script>',
    }.items()
}
LIBRARIES = {
    "frame": "var parent = {};\n",
    "alias": "(function () { window.Xrm = window.parent.Xrm; })();\n",
    "opener": "(function () { parent = window.opener; })();\n",
    "undeclared": "function init() { var a; Xrm = window.opener.Xrm; }\ninit();\n",
    "subscript": "window['Xrm'] = window.opener.Xrm;\n",
    "getter": "window.GetGlobalContext = other;\n",
    "template": "Xrm.Navigation.openWebResource(`new_/html/templated.htm`);\n",
    "navigate": (
        'Xrm.Navigation.navigateTo({pageType: "webresource",'
        ' webresourceName: "new_/html/navigated.htm"});\n'
    ),
    "local": (
        "(function (window) { var parent = 1; function Xrm() {}\n"
        "  function up(el) { parent = el; for (var Xrm in el) {} } })(window);\n"
    ),
}
DASHBOARDS = {"board": 0, "interactive": 10, "contextual": 13, "powerbi": 103}
OTHER_PAGES = {
    "linker": _html(
        body='<body><a onclick="Xrm.Navigation.navigateTo({pageType: &quot;webresource&quot;,'
        ' webresourceName: &quot;new_/html/quoted.htm&quot;})">x</a></body>'
    ),
    "map": _html(f"var v = parent.{CTX}.getVersion();\n"),
    "alone": _html(f"var v = parent.{CTX}.getVersion();\n"),
    **{n: _html(f"var v = parent.{CTX}.getVersion();\n") for n in DASHBOARDS},
    **{
        f"loads-{n}": _html(f"var v = {CTX}.getVersion();\n", head=CLIENT_CONTEXT + _src(n))
        for n in ("alias", "undeclared", "subscript", "empty")
    },
    "loads-getter": _html("var u = GetGlobalContext().getServerUrl();\n", head=_src("getter")),
    "unread-getter": _html("var u = GetGlobalContext().getServerUrl();\n", head=_src("empty")),
    "two-links-swapped": _html(
        body='<body><a onclick="z(parent.Xrm.Page.getAttribute(1))">z</a>\n'
        '<a onclick="x(GetGlobalContext().getServerUrl())">x</a></body>'
    ),
    "two-links": _html(
        body='<body><a onclick="x(GetGlobalContext().getServerUrl())">x</a>\n'
        '<a onclick="z(parent.Xrm.Page.getAttribute(1))">z</a></body>'
    ),
    "global": _html(
        f"var v = {CTX}.getVersion();\nvar u = GetGlobalContext().getServerUrl();\n",
        head=CLIENT_CONTEXT,
    ),
    "bare": _html(f"var v = {CTX}.getVersion();\nvar u = GetGlobalContext().getServerUrl();\n"),
    "alias": _html(
        "window.Xrm = window.parent.Xrm;\n", f"var v = {CTX}.getVersion();\n", head=CLIENT_CONTEXT
    ),
}
SCRIPT = f"function f() {{\n  return parent.{CTX}.getServerUrl();\n}}\n"


def _url(page: str) -> str:
    return f"<control><parameters><Url>new_/html/{page}.htm</Url></parameters></control>"


def _run(
    root: Path,
    *flags: str,
    drop: str | None = None,
    text: str | None = None,
    coverage: tuple[str, str] | None = None,
    scope: inv.Scope | None = None,
    form: str | None = None,
    app_map: str | None = None,
    gap: str | None = None,
) -> dict:
    """*drop* names a form, a script or the sitemap whose artifact to delete, or to overwrite
    with *text*, after the packages are made. *coverage* is a kind and its status, and a
    ``failed`` one leaves no record of it. *form* adds a form with that XML, or with no stored
    content when it is empty; *app_map* does so for a second site map. *gap* describes a
    ``ribbon_diff`` the extract could not read.
    """
    folder = root / "inv"
    folder.mkdir(parents=True)
    records = [
        _web(f"new_/html/{n}.htm", text, folder, code=1, ext="htm")
        for n, text in {**FORM_PAGES, **OTHER_PAGES}.items()
    ]
    records.append(_web("new_/scripts/lib.js", SCRIPT, folder))
    records += [_web(f"new_/scripts/{n}.js", text, folder) for n, text in LIBRARIES.items()]
    empty = {"name": "new_/scripts/empty.js", "web_resource_type": 3}
    records.append(_record("web_resource", empty, folder))
    boards = [(name, code, (name,)) for name, code in DASHBOARDS.items()]
    for name, code, pages in (("Main", 2, FORM_PAGES), *boards):
        fields = {"entity": "account", "form_type": code, "name": name}
        fields |= {"handlers": [], "libraries": []}
        xml = f"<form>{''.join(map(_url, pages))}</form>"
        records.append(_record("form", fields, folder, files=[("form.xml", xml)]))
    areas = "".join(f'<SubArea Url="$webresource:new_/html/{p}.htm" />' for p in ("map", "both"))
    sitemap = f"<SiteMap>{areas}</SiteMap>"
    records.append(
        _record("sitemap", {"unique_name": None}, folder, files=[("sitemap.xml", sitemap)])
    )
    if form is not None:
        fields = {"entity": "contact", "form_type": 2, "name": "Broken"}
        fields |= {"handlers": [], "libraries": []}
        records.append(_record("form", fields, folder, files=[("form.xml", form)] if form else []))
    if app_map is not None:
        files = [("sitemap.xml", app_map)] if app_map else []
        records.append(_record("sitemap", {"unique_name": "app"}, folder, files=files))
    kind, status = coverage or ("", "")
    if status == "failed":
        records = [r for r in records if r.kind != kind]
    kinds = ("web_resource", "form", "sitemap", "ribbon", "ribbon_diff")
    _write(folder, "crm2011", records, kinds, scope)
    if gap is not None:
        path = folder / "manifest.json"
        manifest = json.loads(path.read_text(encoding="utf-8"))
        entry = {"kind": "ribbon_diff", "key": None, "description": gap, "reason": "managed"}
        manifest["gaps"].append(entry)
        path.write_text(json.dumps(manifest), encoding="utf-8")
    if coverage is not None:
        path = folder / "manifest.json"
        manifest = json.loads(path.read_text(encoding="utf-8"))
        manifest["coverage"][kind] |= {"status": status, "errors": ["HTTP 500"]}
        path.write_text(json.dumps(manifest), encoding="utf-8")
    target = _entity("account", "accounts", {"name": "String", "accountid": "Uniqueidentifier"})
    _write(root / "target", "onprem", target, ("entity", "attribute"))
    findings = root / "findings.json"
    findings.write_text(assess.dump_findings(assess.assess(folder, "online")), encoding="utf-8")
    (root / "repo").mkdir()
    source = map_source(folder, root / "repo")
    built = build_packages(folder, source, None, assess.read_findings(findings))
    write_packages(built, root / "packages")
    if drop is not None:
        gone = next(r for r in records if drop in (r.kind, r.fields.get("name")))
        artifact = folder / gone.artifacts[0].path
        artifact.unlink() if text is None else artifact.write_text(text, encoding="utf-8")
    args = ["--json", "inventory", "convert", str(folder), "--findings", str(findings)]
    args += ["--packages", str(root / "packages"), "--target-inventory", str(root / "target")]
    res = CliRunner().invoke(cli, [*args, "--out", str(root / "out"), *flags])
    assert res.exit_code == 0, res.output
    ledger = json.loads((root / "out" / "ledger.json").read_text(encoding="utf-8"))
    return {"out": root / "out", "entries": ledger["entries"]}


@pytest.fixture(scope="module")
def run(tmp_path_factory: pytest.TempPathFactory) -> dict:
    return _run(tmp_path_factory.mktemp("page-context"))


def _entries(run: dict, page: str) -> dict[str, dict]:
    name = page if "/" in page else f"new_/html/{page}.htm"
    return {e["rule"]: e for e in run["entries"] if e["name"] == name}


def _patched(run: dict, entry: dict) -> str:
    assert entry["status"] == "patched"
    return (run["out"] / entry["files"]["patched"]).read_text(encoding="utf-8")


def _reviews(run: dict, page: str, rule: str = PAGE_RULE) -> list[tuple[int | None, str]]:
    return [(m["line"], m["reason"]) for m in _entries(run, page)[rule]["manual_review"]]


def test_a_page_on_a_form_gets_its_qualified_context_calls_rewritten(run):
    entries = _entries(run, "calls")
    assert set(entries) == {PAGE_RULE, URL_RULE, SETTINGS_RULE}
    assert all(e["status"] == "patched" and not e["manual_review"] for e in entries.values())
    assert _patched(run, entries[PAGE_RULE]) == _html(
        f"var u = parent.{GC}.getClientUrl();\n"
        f"var n = window.parent.{GC}.userSettings.userName;\n"
        f"var v = parent.{GC}.getVersion();\n"
    )


def test_a_script_keeps_the_qualifier_too(run):
    entry = _entries(run, "new_/scripts/lib.js")[PAGE_RULE]
    assert _patched(run, entry) == f"function f() {{\n  return parent.{GC}.getClientUrl();\n}}\n"


@pytest.mark.parametrize("page", ["calls", "mixed", "map", "new_/scripts/lib.js"])
def test_the_ledger_says_parent_xrm_is_deprecated(run, page):
    (note,) = _entries(run, page)[PAGE_RULE]["notes"]
    assert "parent.Xrm" in note and "deprecated" in note


def test_an_entry_without_a_note_has_no_notes_field(run):
    assert "notes" not in _entries(run, "bare")[PAGE_RULE]


def test_form_access_stays_manual_review_at_its_own_line(run):
    entry = _entries(run, "mixed")[PAGE_RULE]
    text = _patched(run, entry)
    assert f"parent.{GC}.getVersion()" in text and "parent.Xrm.Page.getAttribute" in text
    lines = text.split("\n")
    assert [lines[m["line"] - 1] for m in entry["manual_review"]] == [
        "var x = parent.Xrm.Page.getAttribute('name');",
        "var p = parent.Xrm.Page;",
    ]
    assert all("form access" in m["reason"] for m in entry["manual_review"])


@pytest.mark.parametrize(
    ("page", "said"),
    [
        ("map", "sitemap"),
        ("both", "sitemap"),
        ("alone", "no form"),
        ("navigated", "new_/scripts/navigate.js"),
        ("templated", "new_/scripts/template.js"),
        ("quoted", "new_/html/linker.htm"),
        *((name, "dashboard") for name in DASHBOARDS),
    ],
)
def test_a_page_opened_another_way_keeps_an_entry_that_says_so(run, page, said):
    assert _entries(run, page)[PAGE_RULE]["status"] == "manual-review"
    ((line, reason),) = _reviews(run, page)
    assert line == 5 and "parent.Xrm" in reason and said in reason


def test_any_other_qualifier_stays_manual_review(run):
    assert _entries(run, "others")[PAGE_RULE]["status"] == "manual-review"
    assert [line for line, _ in _reviews(run, "others")] == [5, 6, 7, 8, 9]


def test_a_name_another_script_of_the_page_binds_is_not_the_frame(run):
    ((_, reason),) = _reviews(run, "shadow")
    assert "parent is bound" in reason
    ((_, reason),) = _reviews(run, "alias")
    assert "Xrm is bound" in reason


@pytest.mark.parametrize("page", ["sets", "reframed"])
def test_a_page_that_replaces_the_parent_or_its_xrm_is_not_rewritten(run, page):
    ((_, reason),) = _reviews(run, page)
    assert "parent is bound" in reason


@pytest.mark.parametrize(
    ("page", "said"),
    [
        ("loads", "parent may be set by new_/scripts/frame.js"),
        ("loads-opener", "parent may be set by new_/scripts/opener.js"),
        ("loads-alias", "Xrm may be set by new_/scripts/alias.js"),
        ("loads-undeclared", "Xrm may be set by new_/scripts/undeclared.js"),
        ("loads-subscript", "Xrm may be set by new_/scripts/subscript.js"),
    ],
)
def test_a_library_that_sets_the_name_for_the_page_stops_the_rewrite(run, page, said):
    ((_, reason),) = _reviews(run, page)
    assert said in reason


@pytest.mark.parametrize("address", ["org", "host", "base"])
def test_a_library_is_found_by_file_name_when_its_address_does_not_resolve(run, address):
    ((_, reason),) = _reviews(run, f"address-{address}")
    assert "may be set by new_/scripts/frame.js" in reason


def test_a_library_that_replaces_get_global_context_stops_the_rename(run):
    ((_, reason),) = _reviews(run, "loads-getter", URL_RULE)
    assert "GetGlobalContext may be set by new_/scripts/getter.js" in reason
    ((_, reason),) = _reviews(run, "unread-getter", URL_RULE)
    assert "empty.js" in reason and "no content" in reason


def test_a_library_that_only_binds_the_name_inside_a_function_does_not(run):
    assert _entries(run, "local")[PAGE_RULE]["status"] == "patched"


def test_a_note_names_only_what_the_entry_relies_on(run):
    entry = _entries(run, "half")[PAGE_RULE]
    assert entry["edits"] == 1 and len(entry["manual_review"]) == 1
    (note,) = entry["notes"]
    assert "deprecated" in note
    (note,) = _entries(run, "attribute")[PAGE_RULE]["notes"]
    assert "deprecated" in note
    for page in ("two-links", "two-links-swapped"):
        entries = _entries(run, page)
        assert "notes" in entries[PAGE_RULE] and "notes" not in entries[URL_RULE]


def test_an_unqualified_xrm_needs_the_client_context_script(run):
    entries = _entries(run, "global")
    text = _patched(run, entries[PAGE_RULE])
    assert f"var v = {GC}.getVersion();\nvar u = GetGlobalContext().getClientUrl();" in text
    assert "ClientGlobalContext.js.aspx" in entries[PAGE_RULE]["notes"][0]
    ((line, reason),) = _reviews(run, "bare")
    assert line == 5 and "ClientGlobalContext.js.aspx" in reason
    assert _entries(run, "bare")[URL_RULE]["status"] == "patched"


def test_a_call_outside_the_inline_scripts_is_listed_at_its_line(run):
    entry = _entries(run, "handler")[PAGE_RULE]
    assert _patched(run, entry).count(GC) == 1
    ((line, reason),) = _reviews(run, "handler")
    assert line is not None
    assert FORM_PAGES["handler"].split("\n")[line - 1].startswith("<a onclick=")
    assert "outside" in reason


def test_a_match_that_is_only_a_comment_is_not_silent(run):
    ((line, _),) = _reviews(run, "comment")
    assert line is None


def test_a_page_whose_adapter_cannot_register_keeps_its_context_edits(run, tmp_path):
    entries = _entries(run, "odata")
    assert f"parent.{GC}.getVersion()" in _patched(run, entries[PAGE_RULE])
    assert "OrganizationData.svc/AccountSet" in _patched(run, entries[PAGE_RULE])
    assert entries["web-resource-odata-v2"]["status"] == "manual-review"
    named = _run(tmp_path, "--adapter-resource", "new_/adapter.js")
    text = _patched(named, _entries(named, "odata")["web-resource-odata-v2"])
    assert f"parent.{GC}.getVersion()" in text and '<script src="../adapter.js">' in text
    assert "<script src=" not in _patched(named, _entries(named, "calls")[PAGE_RULE])


@pytest.mark.parametrize(
    ("drop", "text", "said"),
    [("Main", None, "unreadable"), ("sitemap", "<SiteMap />", "changed")],
)
def test_an_unproven_graph_leaves_the_qualified_calls(tmp_path, drop, text, said):
    run = _run(tmp_path, drop=drop, text=text)
    ((_, reason),) = _reviews(run, "both")
    assert "graph cannot be read" in reason and said in reason


@pytest.mark.parametrize(
    ("kind", "status", "page"),
    [
        ("sitemap", "failed", "both"),
        ("ribbon", "failed", "odata"),
        ("form", "partial", "odata"),
        ("web_resource", "partial", "odata"),
    ],
)
def test_an_opener_kind_not_read_in_full_leaves_the_qualified_calls(tmp_path, kind, status, page):
    ((_, reason),) = _reviews(_run(tmp_path, coverage=(kind, status)), page)
    assert f"{kind} coverage is {status}" in reason


SOLUTION = inv.Scope("solutions", ("Contoso",))


@pytest.mark.parametrize(
    ("scope", "status", "patched"),
    [
        (SOLUTION, "failed", False),
        (SOLUTION, "partial", False),
        (SOLUTION, "unsupported", False),
        (SOLUTION, "complete", True),
        (None, "partial", True),
    ],
)
def test_a_ribbon_diff_counts_only_where_no_merged_ribbon_holds_it(
    tmp_path, scope, status, patched
):
    run = _run(tmp_path, coverage=("ribbon_diff", status), scope=scope)
    entry = _entries(run, "odata")[PAGE_RULE]
    assert (entry["status"] == "patched") is patched
    if not patched:
        assert f"ribbon_diff coverage is {status}" in entry["manual_review"][0]["reason"]


def test_a_managed_solution_whose_ribbon_diff_is_a_gap_leaves_the_qualified_calls(tmp_path):
    gap = "the ribbon diff of managed solution Contoso"
    ((_, reason),) = _reviews(_run(tmp_path, scope=SOLUTION, gap=gap), "odata")
    assert f"{gap} was not read" in reason


@pytest.mark.parametrize("app_map", ["", '<SiteMap><SubArea Url="http://[x/a.htm" /></SiteMap>'])
def test_a_site_map_not_read_in_full_leaves_the_qualified_calls(tmp_path, app_map):
    ((_, reason),) = _reviews(_run(tmp_path, app_map=app_map), "odata")
    assert "sitemap:app cannot be read in full" in reason


@pytest.mark.parametrize("form", ["<form><Url>", "<form><Url>http://[x/a.htm</Url></form>", ""])
def test_a_form_not_read_in_full_leaves_the_qualified_calls(tmp_path, form):
    run = _run(tmp_path, form=form)
    ((_, reason),) = _reviews(run, "odata")
    assert "cannot be read in full" in reason and "broken" in reason.lower()


@pytest.mark.parametrize(("text", "said"), [(None, "unreadable"), ("var a;", "changed")])
def test_an_unreadable_library_leaves_the_calls_of_the_page_that_loads_it(tmp_path, text, said):
    run = _run(tmp_path, drop="new_/scripts/alias.js", text=text)
    ((_, reason),) = _reviews(run, "loads-alias")
    assert "alias.js" in reason and said in reason


def test_a_library_with_no_stored_content_leaves_the_calls_too(run):
    ((_, reason),) = _reviews(run, "loads-empty")
    assert "empty.js" in reason and "no content" in reason
