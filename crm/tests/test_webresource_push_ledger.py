"""`crm webresource push --ledger`: the patched web resources of one work package.

Each ledger is written by the real `assess`, `packages` and `convert` pipeline; the org is
mocked at the HTTP layer.
"""

# pyright: basic

from __future__ import annotations

import base64
import json
from pathlib import Path

import pytest
import requests_mock
from click.testing import CliRunner

from crm.cli import cli
from crm.tests.test_inventory_convert_adapter_registration import READ, _lib, _pipeline, _xml
from crm.tests.test_webresource import _WR_ID, _patches, _posts, _wr_get_cb
from crm.utils.d365_backend import ConnectionProfile, D365Backend

SCRIPT, PLAIN = "new_account_main", "new_account_helper"
ADAPTER = "new_odata_adapter"
SCRIPTS = {
    SCRIPT: READ,
    PLAIN: "function g() {\n  return Xrm.Page.context.getVersion();\n}\n",
}
FORMS = {"Main": _xml(_lib(PLAIN, 1), _lib(SCRIPT, 2))}


class Org:
    """A convert output and a mocked org to push it to."""

    def __init__(self, root: Path, monkeypatch, profile, *, flag: str | None = ADAPTER) -> None:
        run = _pipeline(root, FORMS, scripts=SCRIPTS, flag=flag)
        assert run["res"].exit_code == 0, run["res"].output
        self.out: Path = run["out"]
        self.path = self.out / "ledger.json"
        self.ledger = run["ledger"]
        (self.package,) = {e["package"] for e in self.ledger["entries"]}
        self.monkeypatch, self.profile = monkeypatch, profile
        self.live: dict[str, dict] = {}

    def entry(self, key: str) -> dict:
        return next(e for e in self.ledger["entries"] if e["key"] == key and e["files"])

    def patched(self, key: str) -> Path:
        return self.out / self.entry(key)["files"]["patched"]

    def save(self) -> None:
        self.path.write_text(json.dumps(self.ledger), encoding="utf-8")

    def push(self, *flags: str, package: str | None = None, json_mode: bool = True):
        """Run the push; returns the CLI result and the org's request log."""
        dry = "--dry-run" in flags
        backend = D365Backend(self.profile, password="pw", dry_run=dry)
        self.monkeypatch.setattr("crm.cli.CLIContext.backend", lambda _self: backend)
        args = ["--json"] if json_mode else []
        args += ["--dry-run"] if dry else []
        args += ["webresource", "push", "--ledger", str(self.path)]
        args += ["--package", package or self.package, "--solution", "cwx_sol"]
        args += [f for f in flags if f != "--dry-run"]
        with requests_mock.Mocker() as m:
            url = backend.url_for("webresourceset")
            m.get(url, json=_wr_get_cb(self.live))
            m.post(url, status_code=204, headers={"OData-EntityId": f"{url}({_WR_ID})"})
            m.patch(f"{url}({_WR_ID})", status_code=204)
            m.post(backend.url_for("PublishAllXml"), status_code=204)
            res = CliRunner().invoke(cli, args)
        return res, m


@pytest.fixture
def org(tmp_path, monkeypatch, profile) -> Org:
    return Org(tmp_path, monkeypatch, profile)


def _created(m) -> dict[str, dict]:
    return {r.json()["name"]: r.json() for r in _posts(m) if "PublishAllXml" not in r.url}


def _data(res) -> dict:
    return json.loads(res.output)["data"]


def test_a_name_with_no_extension_is_pushed_exactly_with_its_recorded_type(org):
    res, m = org.push("--publish")
    assert res.exit_code == 0, res.output
    body = _created(m)[SCRIPT]
    assert body["webresourcetype"] == 3
    assert base64.b64decode(body["content"]) == org.patched(SCRIPT).read_bytes()
    assert _data(res)["pushed"] == 3 and _data(res)["published"] is True
    assert sum("PublishAllXml" in r.url for r in _posts(m)) == 1
    creates = [r for r in _posts(m) if "PublishAllXml" not in r.url]
    assert {r.headers["MSCRM.SolutionUniqueName"] for r in creates} == {"cwx_sol"}


def test_the_adapter_goes_first_under_the_name_the_ledger_records(org):
    res, m = org.push()
    assert res.exit_code == 0, res.output
    created = _created(m)
    assert next(iter(created)) == ADAPTER and created[ADAPTER]["webresourcetype"] == 3
    adapter = org.out / org.ledger["adapters"][org.package]["file"]
    assert base64.b64decode(created[ADAPTER]["content"]) == adapter.read_bytes()


def test_an_adapter_with_no_recorded_name_is_reported_not_pushed(tmp_path, monkeypatch, profile):
    org = Org(tmp_path, monkeypatch, profile, flag=None)
    res, m = org.push()
    assert res.exit_code == 0, res.output
    assert set(_created(m)) == {SCRIPT, PLAIN}
    (item,) = [i for i in _data(res)["not_deployed"] if i["kind"] == "odata_adapter"]
    assert "--adapter-resource" in item["reason"]
    assert "--adapter-resource" in json.loads(res.output)["meta"]["warnings"][0]


def test_a_file_that_differs_from_its_ledger_hash_is_refused_and_the_rest_pushed(org):
    org.patched(PLAIN).write_text("// edited after review\n", encoding="utf-8")
    res, m = org.push()
    assert res.exit_code == 1, res.output
    assert set(_created(m)) == {ADAPTER, SCRIPT}
    (failed,) = _data(res)["failed"]
    assert failed["name"] == PLAIN and "hash" in failed["error"]


def test_a_changed_adapter_holds_back_the_scripts_that_call_it(org):
    (org.out / org.ledger["adapters"][org.package]["file"]).write_text("// edited\n")
    res, m = org.push()
    assert res.exit_code == 1, res.output
    assert set(_created(m)) == {PLAIN}
    errors = {f["name"]: f["error"] for f in _data(res)["failed"]}
    assert "hash" in errors[ADAPTER] and ADAPTER in errors[SCRIPT]


def test_dry_run_lists_creates_and_updates_and_writes_nothing(org):
    org.live[SCRIPT] = {"webresourceid": _WR_ID, "name": SCRIPT, "content": "b2xk"}
    same = base64.b64encode(org.patched(PLAIN).read_bytes()).decode()
    org.live[PLAIN] = {"webresourceid": _WR_ID, "name": PLAIN, "content": same}
    res, m = org.push("--dry-run", "--publish")
    assert res.exit_code == 0, res.output
    data = _data(res)
    assert data["would_create"] == [ADAPTER] and data["would_update"] == [SCRIPT]
    assert data["skipped"] == 1
    assert {r.method for r in m.request_history} == {"GET"}


def test_an_existing_resource_is_updated_once_though_two_rules_patched_it(org):
    twin = dict(org.entry(SCRIPT), rule="another-rule")
    org.ledger["entries"].append(twin)
    org.save()
    org.live[SCRIPT] = {"webresourceid": _WR_ID, "name": SCRIPT, "content": "b2xk"}
    res, m = org.push()
    assert res.exit_code == 0, res.output
    assert _data(res)["updated"] == 1 and len(_patches(m)) == 1


def test_the_packages_patched_forms_and_ribbon_diffs_are_listed(org):
    form = next(e for e in org.ledger["entries"] if e["kind"] == "form")
    org.ledger["entries"].append(dict(form, kind="ribbon_diff", key="account"))
    org.ledger["entries"].append(dict(form, key="other", status="manual-review", files={}))
    org.save()
    res, _ = org.push()
    assert _data(res)["not_deployed"] == [
        {"kind": "form", "key": form["key"], "file": form["files"]["patched"]},
        {"kind": "ribbon_diff", "key": "account", "file": form["files"]["patched"]},
    ]
    human, _ = org.push(json_mode=False)
    assert human.exit_code == 0 and form["key"] in " ".join(human.output.split())


def _refused(monkeypatch, *args: str):
    def boom(_self):
        raise AssertionError("backend resolved before the input was checked")

    monkeypatch.setattr("crm.cli.CLIContext.backend", boom)
    res = CliRunner().invoke(cli, ["--json", "webresource", "push", *args])
    assert res.exit_code == 2, res.output
    return json.loads(res.output)["error"]


def test_the_sources_exclude_each_other(org, tmp_path, monkeypatch):
    ledger = ["--ledger", str(org.path)]
    package = ["--package", org.package]
    sol = ["--solution", "cwx_sol"]
    where = str(tmp_path)
    assert "DIRECTORY" in _refused(monkeypatch, where, *ledger, *package, *sol)
    assert "DIRECTORY" in _refused(monkeypatch, *sol)
    assert "--prefix" in _refused(monkeypatch, *ledger, *package, "--prefix", "cwx", *sol)
    assert "--package" in _refused(monkeypatch, *ledger, *sol)
    assert "--package" in _refused(monkeypatch, where, "--prefix", "cwx", *package, *sol)
    assert "--prefix" in _refused(monkeypatch, where, *sol)
    assert "--solution" in _refused(monkeypatch, *ledger, *package)


def test_a_package_the_ledger_does_not_hold_is_a_usage_error(org, monkeypatch):
    args = ["--ledger", str(org.path), "--package", "pkg-nope", "--solution", "cwx_sol"]
    assert "pkg-nope" in _refused(monkeypatch, *args)


@pytest.mark.parametrize(
    ("field", "value", "says"),
    [
        ("web_resource_type", None, "crm inventory convert"),
        ("web_resource_type", "3", "web_resource_type"),
        ("name", 7, "name"),
        ("patched_sha256", None, "patched_sha256"),
        ("files", [], "files"),
        ("status", None, "status"),
        ("kind", ["web_resource"], "kind"),
    ],
)
def test_a_malformed_or_older_ledger_is_a_usage_error(org, monkeypatch, field, value, says):
    entry = org.entry(SCRIPT)
    if value is None:
        del entry[field]
    else:
        entry[field] = value
    org.save()
    args = ["--ledger", str(org.path), "--package", org.package, "--solution", "cwx_sol"]
    assert says in _refused(monkeypatch, *args)


@pytest.mark.parametrize("path", ["../findings.json", "a\x00b"])
def test_a_patched_path_that_is_not_in_the_convert_folder_is_a_usage_error(org, monkeypatch, path):
    org.entry(SCRIPT)["files"]["patched"] = path
    org.save()
    args = ["--ledger", str(org.path), "--package", org.package, "--solution", "cwx_sol"]
    assert "ledger's folder" in _refused(monkeypatch, *args)


@pytest.mark.parametrize("field", ["name", "patched", "web_resource"])
def test_a_ledger_string_that_is_not_valid_unicode_is_a_usage_error(org, monkeypatch, field):
    script = org.entry(SCRIPT)
    owners = {"name": script, "patched": script["files"]}
    owners.get(field, org.ledger["adapters"][org.package])[field] = "a\ud800b"
    org.save()
    args = ["--ledger", str(org.path), "--package", org.package, "--solution", "cwx_sol"]
    assert "not valid Unicode text" in _refused(monkeypatch, *args)


def test_a_script_needing_an_adapter_the_ledger_does_not_list_is_a_usage_error(org, monkeypatch):
    org.ledger["adapters"] = {}
    org.save()
    args = ["--ledger", str(org.path), "--package", org.package, "--solution", "cwx_sol"]
    assert "adapters" in _refused(monkeypatch, *args)


def test_a_form_with_no_key_is_a_usage_error(org, monkeypatch):
    del next(e for e in org.ledger["entries"] if e["kind"] == "form")["key"]
    org.save()
    args = ["--ledger", str(org.path), "--package", org.package, "--solution", "cwx_sol"]
    assert "key of a form entry" in _refused(monkeypatch, *args)


def test_a_ledger_saved_with_a_byte_order_mark_is_read(org):
    org.path.write_text(json.dumps(org.ledger), encoding="utf-8-sig")
    assert org.push()[0].exit_code == 0


def test_a_read_only_profile_is_refused(tmp_path, monkeypatch, profile: ConnectionProfile):
    profile.read_only = True
    res, m = Org(tmp_path, monkeypatch, profile).push()
    assert res.exit_code == 1 and "read-only" in res.output
    assert {r.method for r in m.request_history} == {"GET"}
