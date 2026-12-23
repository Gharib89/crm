# pyright: basic
"""E2E tests for `crm inventory extract` against a live v9 or Dataverse online org (read-only).

The whole-org read takes about 20 minutes on a Dataverse trial org (one
RetrieveEntity and one ribbon read per entity), so this test scopes the run to
one small unmanaged solution with --solution; the same code reads the whole org.
"""

from __future__ import annotations

import json
from collections import Counter
from pathlib import Path

import pytest

from crm.tests.e2e.coverage import covers

_BUILT_IN = {"Default", "Active", "Basic"}
_SECURITY_KINDS = (
    "security_role", "field_security_profile", "duplicate_rule", "email_template", "connection_role"
)  # fmt: skip
_V6_KINDS = (
    "sla", "app_module", "alternate_key", "environment_variable", "connection_reference"
)  # fmt: skip


def _solution(cli) -> str:
    rows = json.loads(cli(["--json", "solution", "list"]).stdout)["data"]
    names = sorted(
        r["uniquename"] for r in rows if not r["ismanaged"] and r["uniquename"] not in _BUILT_IN
    )
    if not names:
        pytest.skip("the org holds no unmanaged solution to scope the inventory to")
    return names[0]


def _solution_with_entity(cli) -> str:
    """The first unmanaged solution holding an entity, so its columns are in scope."""
    fetch = (
        '<fetch aggregate="true"><entity name="solutioncomponent">'
        '<attribute name="solutioncomponentid" alias="n" aggregate="count"/>'
        '<filter><condition attribute="componenttype" operator="eq" value="1"/></filter>'
        '<link-entity name="solution" from="solutionid" to="solutionid" alias="s">'
        '<attribute name="uniquename" alias="u" groupby="true"/>'
        '<filter><condition attribute="ismanaged" operator="eq" value="0"/></filter>'
        "</link-entity></entity></fetch>"
    )
    rows = json.loads(cli(["--json", "query", "fetchxml", "--xml", fetch]).stdout)["data"]
    names = sorted(r["u"] for r in rows if r["u"] not in _BUILT_IN)
    if not names:
        pytest.skip("the org holds no unmanaged solution with an entity to read columns of")
    return names[0]


def _extract(cli, out: Path, solution: str, *, quiet: bool = False) -> dict:
    proc = cli(
        ["--json", "inventory", "extract", "--out", str(out), "--solution", solution]
        + (["-q"] if quiet else []),
        check=False,
    )
    assert proc.returncode == 0, proc.stdout + proc.stderr
    assert ("[crm] extract stage=source" in proc.stderr) is not quiet, proc.stderr
    assert "[crm] extract" not in proc.stdout
    summary = json.loads(proc.stdout)["data"]
    assert summary["complete"] is True, proc.stdout
    return json.loads((out / "manifest.json").read_text(encoding="utf-8"))


@covers("inventory extract")
def test_inventory_extract_is_valid_and_repeatable(cli, tmp_path):
    """The extract validates against the manifest schema, covers every kind, and repeats.

    Progress goes to stderr only, and `-q` silences it. The named solution's export is
    read for its ribbon diffs. Each report is read with its data provider, and its kind
    is complete unless a read faulted. Security roles, field security profiles,
    duplicate rules, email templates and connection roles are read in the same scope
    (#1340), and so are SLAs, apps, alternate keys, environment variables and
    connection references (#1344). Each assembly records the registration facts
    `inventory assess` judges. A String column records the length a rebuild needs
    (#1156). The v9 extract names each entity's set, which `inventory convert` reads
    (#1167), and what a converted OData v2 write needs: each attribute's schema name,
    each date's behaviour, and each lookup's navigation property (#1320).

    A record of a covered kind gets an assess finding; a kind no rule covers
    (`solution`, `solution_membership`) is listed once in uncovered_kinds with its
    count (#1301). Two consecutive runs differ only in the header's extraction time.
    No credential of the throwaway e2e profile reaches any output file, and the
    assertion message names the file only, so a failure never prints a secret.
    """
    import jsonschema

    from crm.core import connection as conn_mod
    from crm.core import inventory

    solution = _solution(cli)
    first = _extract(cli, tmp_path / "one", solution)
    schema_path = Path(inventory.__file__).parent.parent / "schemas"
    schema = json.loads(
        (schema_path / "inventory-manifest-v6.schema.json").read_text(encoding="utf-8")
    )
    jsonschema.Draft202012Validator(schema).validate(first)
    parsed = inventory.read_inventory(tmp_path / "one")
    assert parsed.source.platform in ("onprem", "cloud")
    assert parsed.scope.solutions == (solution,)
    assert [r.key for r in parsed.records if r.kind == "solution"] == [solution]
    assert parsed.coverage["ribbon_diff"].status == "complete"
    assert parsed.coverage["report"].status == "complete"
    assert all(
        r.fields["data_provider"] in ("fetch", "sql", "unknown")
        for r in parsed.records
        if r.kind == "report"
    )
    for kind in _SECURITY_KINDS:
        assert parsed.coverage[kind].status == "complete", kind
    for kind in _V6_KINDS:
        assert parsed.coverage[kind].status == "complete", kind

    assemblies = [r for r in parsed.records if r.kind == "plugin_assembly"]
    assert all({"source_type", "isolation_mode"} <= set(r.fields) for r in assemblies)

    strings = [r for r in parsed.records if r.kind == "attribute" and r.fields["type"] == "String"]
    assert all(isinstance(r.fields.get("max_length"), int) for r in strings)

    entities = [r for r in parsed.records if r.kind == "entity"]
    assert all(r.fields.get("entity_set_name") for r in entities)
    attributes = [r for r in parsed.records if r.kind == "attribute"]
    assert all(r.fields.get("schema_name") for r in attributes)
    dates = [r for r in attributes if r.fields["type"] == "DateTime"]
    assert all(r.fields.get("date_behavior") for r in dates)
    lookups = [r for r in parsed.records if r.kind == "relationship"
               and r.fields.get("type") == "one_to_many"]  # fmt: skip
    assert all("navigation_property" in r.fields for r in lookups)
    assert all("referenced_navigation_property" in r.fields for r in lookups)
    findings_file = tmp_path / "findings.json"
    proc = cli(
        ["--json", "inventory", "assess", str(tmp_path / "one"), "--target", "online",
         "--out", str(findings_file)],
        check=False,
    )  # fmt: skip
    assert proc.returncode == 0, proc.stdout + proc.stderr
    assessed = json.loads(findings_file.read_text(encoding="utf-8"))
    uncovered = {u["kind"]: u["records"] for u in assessed["uncovered_kinds"]}
    records = {(r.kind, r.key) for r in parsed.records}
    found = {(f["kind"], f["key"]) for f in assessed["findings"]}
    assert found <= records
    assert {k for k in records if k[0] not in uncovered} == {
        k for k in found if k[0] not in uncovered
    }
    assert uncovered == dict(Counter(r.kind for r in parsed.records if r.kind in uncovered))

    second = _extract(cli, tmp_path / "two", solution, quiet=True)
    assert {k for k in first if first[k] != second[k]} <= {"extracted_at"}

    resolved = conn_mod.resolve_credentials(profile_name="e2e")
    secrets = [v.encode().lower() for v in (resolved.password, resolved.profile.username) if v]
    for path in (tmp_path / "one").rglob("*"):
        if path.is_file():
            data = path.read_bytes().lower()
            assert not any(s in data for s in secrets), f"a credential appears in {path}"


@covers("inventory extract")
def test_inventory_extract_with_usage_records_usage_and_changes_nothing_else(cli, tmp_path):
    """A usage stage prints only when the scope holds rows of its group."""
    from crm.core import inventory

    solution = _solution(cli)
    plain = _extract(cli, tmp_path / "plain", solution, quiet=True)
    proc = cli(
        ["--json", "inventory", "extract", "--out", str(tmp_path / "usage"),
         "--solution", solution, "--with-usage"],
        check=False,
    )  # fmt: skip
    assert proc.returncode == 0, proc.stdout + proc.stderr
    parsed = inventory.read_inventory(tmp_path / "usage")
    assert parsed.scope.usage_read is True
    if any(r.kind == "entity" for r in parsed.records):
        assert "[crm] extract stage=usage-entity" in proc.stderr, proc.stderr
    with_usage = {"entity", "plugin_assembly", "plugin_type", "step", "process"}
    assert {r.kind for r in parsed.records if r.usage} <= with_usage
    assert all(r.usage for r in parsed.records if r.kind == "entity")
    stripped = json.loads((tmp_path / "usage" / "manifest.json").read_text(encoding="utf-8"))
    for record in stripped["records"]:
        record.pop("usage", None)
    stripped["scope"].pop("usage_read")
    assert {k for k in plain if plain[k] != stripped[k]} <= {"extracted_at", "gaps"}


@covers("inventory extract")
def test_inventory_extract_with_fill_counts_records_column_fill(cli, tmp_path):
    from crm.core import inventory

    solution = _solution_with_entity(cli)
    proc = cli(
        ["--json", "inventory", "extract", "--out", str(tmp_path / "fill"),
         "--solution", solution, "--with-fill-counts"],
        check=False,
    )  # fmt: skip
    assert proc.returncode == 0, proc.stdout + proc.stderr
    parsed = inventory.read_inventory(tmp_path / "fill")
    assert parsed.scope.usage_read is True
    custom = [r for r in parsed.records if r.kind == "attribute" and r.origin == "custom"]
    if not custom:
        pytest.skip(f"solution {solution} holds no custom column to read")
    assert "[crm] extract stage=usage-fill" in proc.stderr, proc.stderr
    assert {r.kind for r in parsed.records if r.usage} == {"attribute"}
    assert all(r.usage for r in custom)
    for r in custom:
        u = r.usage
        assert u is not None
        assert u["signal"] == "column_fill", u
        if u["state"] == "unused":
            assert u["value"] == 0, u
        elif u["state"] == "used":
            assert (u["value"] or 0) > 0 or u["reason"], u
        else:
            assert u["state"] == "unknown" and u["reason"], u
