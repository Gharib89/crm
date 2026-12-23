"""`crm inventory convert`: the warnings on a target inventory that cannot support the OData v2
rewrite, through the CLI seam (ADR 0034).

One source inventory is converted once per target inventory; each test reads the envelope, the
terminal output and the ledger.
"""

# pyright: basic

from __future__ import annotations

import json
from collections.abc import Callable
from types import SimpleNamespace

import pytest
from click.testing import CliRunner

from crm.cli import cli
from crm.core import inventory as inv
from crm.core import inventory_assess as assess
from crm.core.inventory_packages import build_packages, write_packages
from crm.core.inventory_source_map import map_source
from crm.tests.test_inventory_convert import _record
from crm.tests.test_inventory_convert_odata import SVC, _entity, _write

ODATA = "web-resource-odata-v2"
STOCK_OUT = inv.Scope("org", (), system="excluded")


def _get(url: str) -> str:
    return f'var req = new XMLHttpRequest();\nreq.open("GET", {url}, false);\n'


SCRIPTS = {
    "account": _get(f'"{SVC}/AccountSet?$select=Name"'),
    "attribute": _get(f'"{SVC}/AccountSet?$select=Name,Fax"'),
    "contact": _get(f'"{SVC}/ContactSet?$select=FullName"'),
    "split": _get(f'"{SVC}" + "/new_SplitSet?$select=new_Name"'),
    "variable": f'var base = "{SVC}";\nvar path = "/new_VarSet?$select=new_Name";\n'
    + _get("base + path"),
    "ajax": f'$.ajax({{ url: "{SVC}/new_AjaxSet?$select=new_Name" }});\n',
    "ajax-split": f'var root = "{SVC}";\n$.ajax({{ url: root + "/new_JoinSet" }});\n',
    "ajax-variable": f'var root = "{SVC}", url = root + "/new_HeldSet";\n$.ajax({{ url: url }});\n',
    "ajax-either": f'var url = given || "{SVC}/new_EitherSet";\n$.ajax({{ url: url }});\n',
    "ajax-or": f'var b = "{SVC}";\n$.ajax({{ url: given || b + "/new_OrSet" }});\n',
    "template": f"$.ajax({{ url: `{SVC}/new_TickSet(guid'${{id}}')` }});\n",
    "comment": f"// {SVC}/new_CommentSet\n" + _get(f'"{SVC}/AccountSet?$select=Name"'),
    "long-chain": f'var root = "{SVC}";\nvar html = "a"' + ' + "b"' * 3000 + ";\n",
    "long-url": f'$.ajax({{ url: "{SVC}/new_LongSet?"' + ' + "b"' * 3000 + " });\n",
    "context": "var u = Xrm.Page.context.getClientUrl();\n",
}
PAGE = (
    "<html><head><script>\n"
    + _get(f'"{SVC}/new_PageSet?$select=new_Name"')
    + "</script></head></html>\n"
)

MISSING = (
    "contact, new_ajax, new_either, new_held, new_join, new_long, new_or, new_page, new_split,"
    " new_tick, new_var"
)
"""Every table the scripts name that `COMPLETE` lacks, as the warning lists them."""

ATTRS = {"name": "String", "accountid": "Uniqueidentifier"}
COMPLETE = _entity("account", "accounts", ATTRS)
NO_NAMES = _entity("account", None, ATTRS) + _entity("contact", None, {"fullname": "String"})


def _name(case: str) -> str:
    return f"new_/scripts/{case}.js"


Convert = Callable[..., SimpleNamespace]


@pytest.fixture(scope="module")
def convert(tmp_path_factory: pytest.TempPathFactory) -> Convert:
    """Run convert on the source with the given target records and extract scope."""
    root = tmp_path_factory.mktemp("target-check")
    folder = root / "inv"
    folder.mkdir()
    records = [_record(_name(c), text, folder) for c, text in SCRIPTS.items()]
    records.append(_record("new_/page.htm", PAGE, folder, code=1, ext="htm"))
    _write(folder, "crm2011", records, ("web_resource",))
    findings = root / "findings.json"
    findings.write_text(assess.dump_findings(assess.assess(folder, "online")), encoding="utf-8")
    repo = root / "repo"
    repo.mkdir()
    built = build_packages(folder, map_source(folder, repo), None, assess.read_findings(findings))
    write_packages(built, root / "packages")
    base = ["inventory", "convert", str(folder), "--findings", str(findings)]
    base += ["--packages", str(root / "packages")]

    def go(records: list[inv.Record] | None, scope: inv.Scope | None = None) -> SimpleNamespace:
        run = tmp_path_factory.mktemp("run")
        args = list(base)
        if records is not None:
            _write(run / "target", "onprem", records, ("entity", "attribute"), scope)
            args += ["--target-inventory", str(run / "target")]
        res = CliRunner().invoke(cli, ["--json", *args, "--out", str(run / "json")])
        assert res.exit_code == 0, res.output
        text = CliRunner().invoke(cli, [*args, "--out", str(run / "text")])
        assert text.exit_code == 0, text.output
        envelope = json.loads(res.stdout)
        return SimpleNamespace(
            envelope=envelope,
            warnings=envelope.get("meta", {}).get("warnings", []),
            text=" ".join(text.output.split()),
            ledger=json.loads((run / "json" / "ledger.json").read_text(encoding="utf-8")),
        )

    return go


def _reason(got: SimpleNamespace, case: str) -> str:
    (entry,) = [e for e in got.ledger["entries"] if e["key"] == _name(case) and e["rule"] == ODATA]
    (review,) = entry["manual_review"]
    return review["reason"]


def _points(got: SimpleNamespace, case: str) -> bool:
    return "target_warnings" in _reason(got, case)


def _status(got: SimpleNamespace, case: str) -> set[str]:
    return {e["status"] for e in got.ledger["entries"] if e["key"] == _name(case)}


def test_a_target_with_no_entity_set_names_says_to_re_extract_it(convert):
    got = convert(NO_NAMES)
    (warning,) = got.warnings
    assert "records no entity set names" in warning and "current crm" in warning
    assert got.ledger["target_warnings"] == got.warnings
    assert warning in got.text
    assert _points(got, "account") and _points(got, "contact")


def test_a_target_without_the_stock_components_names_the_extract_option(convert):
    got = convert(COMPLETE, STOCK_OUT)
    (warning,) = got.warnings
    assert "--include-system" in warning
    assert got.ledger["target_warnings"] == got.warnings
    assert warning in got.text
    assert _points(got, "contact") and _points(got, "attribute")
    assert _status(got, "account") == {"patched"}


def test_a_target_with_both_problems_gives_both_warnings(convert):
    got = convert(NO_NAMES, STOCK_OUT)
    assert ["entity set names" in w for w in got.warnings] == [True, False]
    assert "--include-system" in got.warnings[1]


def test_a_stock_free_target_with_no_tables_is_not_blamed_on_an_old_crm(convert):
    (warning,) = convert([], STOCK_OUT).warnings
    assert "--include-system" in warning


def test_the_tables_the_calls_name_and_the_target_lacks_are_listed_once(convert):
    got = convert(COMPLETE)
    (warning,) = got.warnings
    assert f": {MISSING}." in warning
    assert got.ledger["target_warnings"] == got.warnings
    assert warning in got.text
    assert _points(got, "contact") and _points(got, "split") and _points(got, "variable")


def test_a_refusal_the_target_check_does_not_explain_points_to_no_warning(convert):
    assert "Fax is not an attribute" in _reason(convert(COMPLETE), "attribute")
    assert not _points(convert(COMPLETE), "attribute")
    assert not _points(convert(COMPLETE), "ajax")


def test_a_target_that_holds_every_table_gives_no_warning(convert):
    records = list(COMPLETE)
    for table in MISSING.split(", "):
        records += _entity(table, f"{table}s", {})
    got = convert(records)
    assert got.warnings == [] and got.ledger["target_warnings"] == []


def test_a_transform_that_needs_no_target_still_runs(convert):
    for got in (convert(NO_NAMES), convert(COMPLETE, STOCK_OUT), convert(COMPLETE)):
        assert _status(got, "context") == {"patched"}


def test_with_no_target_inventory_there_is_no_check(convert):
    got = convert(None)
    assert got.warnings == [] and "target_warnings" not in got.ledger
    assert "no --target-inventory" in _reason(got, "account")
    assert not _points(got, "account")
