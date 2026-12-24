"""`crm inventory check-edit`: the Web API names of one script against a target inventory.

Every test goes through the CLI: a script file and a target inventory in, the envelope and the
exit code out.
"""

# pyright: basic

from __future__ import annotations

import json
from collections.abc import Callable
from dataclasses import replace
from pathlib import Path

import pytest
from click.testing import CliRunner

from crm.cli import cli
from crm.core import inventory as inv
from crm.tests.test_inventory_convert_odata import _entity, _lookup, _write

KINDS = ("entity", "attribute", "relationship")
ID = "11111111-1111-1111-1111-111111111111"
API = "/api/data/v9.2"


def _one_to_many(schema: str, to: str, entity: str, attribute: str, nav: str, back: str | None):
    """A one-to-many record; *back* is the collection's name, None as an older extract left it."""
    record = _lookup(schema, to, entity, attribute, nav)
    if back is None:
        return record
    return replace(record, fields={**record.fields, "referenced_navigation_property": back})


def _many_to_many(schema: str, one: str, two: str) -> inv.Record:
    fields = {
        "schema_name": schema,
        "type": "many_to_many",
        "entity1": one,
        "entity2": two,
        "intersect_entity": schema,
    }
    return inv.Record("relationship", schema, None, None, "system", False, "published", fields, ())


TABLES = [
    *_entity(
        "account",
        "accounts",
        {
            "accountid": "Uniqueidentifier",
            "name": "String",
            "primarycontactid": "Lookup",
            "primarycontactidname": "String",
            "ownerid": "Owner",
            "owneridtype": "EntityName",
            "statuscode": "Status",
            "createdon": "DateTime",
        },
    ),
    *_entity(
        "contact",
        "contacts",
        {
            "contactid": "Uniqueidentifier",
            "fullname": "String",
            "parentcustomerid": "Customer",
        },
    ),
    *_entity("activitypointer", "activitypointers", {"activityid": "Uniqueidentifier",
                                                     "senton": "DateTime"}),
    *_entity("task", "tasks", {"activityid": "Uniqueidentifier", "subject": "String"}),
    *_entity("list", "lists", {"listname": "String"}),
    *_entity("systemuser", "systemusers", {"fullname": "String"}),
    *_entity("owner", "owners", {"ownerid": "Uniqueidentifier", "name": "String"}),
    *_entity("annotation", "annotations", {"documentbody": "Memo"}),
    *_entity("knowledgearticle", "KnowledgeArticles", {"title": "String"}),
]  # fmt: skip
RELATIONS = [
    _one_to_many("account_primary_contact", "contact", "account", "primarycontactid",
                 "primarycontactid", "account_primary_contact"),
    _one_to_many("contact_customer_accounts", "account", "contact", "parentcustomerid",
                 "parentcustomerid_account", "contact_customer_accounts"),
    _one_to_many("lk_account_owner", "owner", "account", "ownerid", "ownerid", "owner_accounts"),
    _many_to_many("listaccount_association", "list", "account"),
]  # fmt: skip


@pytest.fixture
def check(tmp_path: Path) -> Callable:
    """Run the command on *script* against a target; returns the exit code and the envelope."""

    def go(script: str, records=None, scope=None, partial=None, args=("--json",)):
        target = tmp_path / "target"
        _write(target, "cloud", TABLES + RELATIONS if records is None else records, KINDS, scope)
        if partial is not None:
            manifest = json.loads((target / inv.MANIFEST_NAME).read_text(encoding="utf-8"))
            manifest["coverage"][partial]["status"] = "partial"
            (target / inv.MANIFEST_NAME).write_text(json.dumps(manifest), encoding="utf-8")
        path = tmp_path / "script.js"
        path.write_text(script, encoding="utf-8")
        argv = [*args, "inventory", "check-edit", str(path), "--target-inventory", str(target)]
        res = CliRunner().invoke(cli, argv)
        if "--json" not in args:
            return res.exit_code, res.output
        return res.exit_code, json.loads(res.stdout)

    return go


def _names(envelope: dict, state: str) -> list[tuple]:
    (found,) = envelope["data"]["checks"]
    return [
        (n["line"], n["kind"], n["name"], n["looked_up_on"])
        for n in found["names"]
        if n["state"] == state
    ]


def _status(envelope: dict) -> str:
    (found,) = envelope["data"]["checks"]
    assert found["check"] == "web_api_names"
    return found["status"]


GOOD = {
    "url": f'fetch(base + "{API}/accounts({ID})?$select=name,_primarycontactid_value");',
    "url-options": f'fetch("{API}/accounts?$select=name&$filter=contains(name,\'nope\') and '
    "createdon ge 2026-01-01T00:00:00Z&$orderby=createdon desc&$expand=primarycontactid("
    "$select=fullname;$expand=parentcustomerid_account($select=name)),"
    'contact_customer_accounts($select=fullname)&$top=5");',
    "encoded": f"fetch(\"{API}/accounts?$filter=name%20eq%20'x'%20and%20statuscode%20eq%201\");",
    "segments": f'fetch("{API}/accounts({ID})/primarycontactid/fullname/$value");',
    "collection-ref": f'fetch("{API}/accounts({ID})/contact_customer_accounts/$ref");',
    "alternate-key": f"fetch(\"{API}/accounts(name='x')?$select=createdon\");",
    "many-to-many": f'fetch("{API}/accounts?$expand=listaccount_association($select=listname)");',
    "lambda": f'fetch("{API}/accounts?$filter='
    'contact_customer_accounts/any(o:o/fullname eq \'x\')");',
    "query-function": f"fetch(\"{API}/accounts?$filter=Microsoft.Dynamics.CRM.In("
    "PropertyName='name',PropertyValues=['a','b'])\");",
    "path-filter": f'fetch("{API}/accounts?$filter=primarycontactid/fullname ne null");',
    "type-cast": f'fetch("{API}/activitypointers/Microsoft.Dynamics.CRM.task?$select=subject");',
    "activity-base": f'fetch("{API}/tasks?$select=subject,senton");',
    "owner-of-user": f'fetch("{API}/systemusers?$expand=owner_accounts($select=name)");',
    "lower-cased-set": f'fetch("{API}/knowledgearticles?$select=title");',
    "value-holes": f'fetch("{API}/accounts'
    '(" + id + ")?$select=name&$filter=name eq \'" + n + "\' and'
    ' statuscode eq " + code + "&$top=" + n);',
    "template": f"fetch(`${{base}}{API}/accounts(${{id}})?$select=name`);",
    "variable": f'var root = url + "{API}/";\n'
    'var q = root + "accounts";\nfetch(q + "?$select=name");',
    "variable-in-template": f'var root = "{API}";\nfetch(`${{root}}/accounts?$select=name`);',
    "escape": f"fetch('{API}/accounts?$filter=name eq \\'x\\'');",
    "webapi": 'Xrm.WebApi.retrieveRecord("account", id, "?$select=name&$expand=primarycontactid");',
    "webapi-many": 'Xrm.WebApi.online.retrieveMultipleRecords("contact", "?$filter=fullname eq '
    "'x'\", 10);",
    "webapi-create": 'var data = {name: "x", '
    '"primarycontactid@odata.bind": "/contacts(" + id + ")"};\n'
    'data.statuscode = 1;\ndata["ownerid@odata.bind"] = "/systemusers(" + id + ")";\n'
    'Xrm.WebApi.createRecord("account", data);',
    "webapi-deep": 'parent.Xrm.WebApi.createRecord("account", {contact_customer_accounts: '
    '[{fullname: "x"}], primarycontactid: {fullname: "y"}});',
    "webapi-alias": 'var api = Xrm.WebApi;\napi.deleteRecord("account", id);',
    "webapi-by-index": 'Xrm.WebApi["deleteRecord"]("account", id);',
    "no-leading-slash": f'fetch(root + "{API[1:]}/accounts?$select=name");',
    "batch-line": f'send("GET " + u + "{API}/accounts?$select=name HTTP/1.1\\r\\nAccept: x");',
    "fragment": f'fetch("{API}/accounts?$select=name#top");',
    "two-addresses": f'fetch("{API}/lists(1)/listaccount_association/$ref?@odata.id=" + u + '
    f'"{API}/accounts(1)");',
    "plus-for-space": f'fetch("{API}/accounts?$orderby=name+desc&$select=name,+createdon");',
    "delimiters-in-a-value": f"fetch(\"{API}/accounts?$filter=name eq 'a/b (c), d' and "
    'statuscode eq 1");',
    "expand-all": f'fetch("{API}/accounts?$select=*&$expand=*");',
    "binary-column": f'fetch("{API}/annotations(1)/documentbody_binary/$value");',
    "lookup-in-select": f'fetch("{API}/accounts?$select=primarycontactid");',
    "lookup-against-null": f'fetch("{API}/accounts?$filter=primarycontactid eq null");',
    "expand-cast": f'fetch("{API}/lists?$expand=listaccount_association/'
    'Microsoft.Dynamics.CRM.account($select=name)");',
    "bind-list": 'Xrm.WebApi.createRecord("account", {"contact_customer_accounts@odata.bind": '
    '["/contacts(1)", `/contacts(${id})`]});',
    "nested-variable": 'var c = {fullname: "x"};\n'
    'Xrm.WebApi.createRecord("account", {primarycontactid: c});',
    "address-only-measured": f'var u = "{API}/accounts";\nlog(u.length);\nfetch(u);',
    "record-only-read": 'var d = {name: "x"};\nObject.keys(d);\nObject.assign({}, d);\n'
    'Xrm.WebApi["createRecord"]("account", d);',
    "run-time-version": 'fetch("/api/data/v" + v + "/accounts?$select=name");\n'
    'fetch("/api/data/v9." + minor + "/accounts?$select=name");\n'
    'fetch("/api/data/" + v + "/accounts?$select=name");\n'
    'fetch("/api/data/v" + p[0] + "." + p[1] + "/accounts?$select=name");\n'
    'fetch(`/api/data/v${p[0]}.0/accounts?$select=name`);',
    "feature-test": 'if (Xrm.WebApi && Xrm.WebApi.createRecord) {\n'
    'Xrm.WebApi.deleteRecord("account", id); }',
    "logged-record": 'var d = {name: "x"};\nconsole.log(JSON.stringify(d));\n'
    'Xrm.WebApi.createRecord("account", d);',
    "comment": f'// fetch("{API}/nopes")\nXrm.WebApi.deleteRecord("account", id);',
}  # fmt: skip


@pytest.mark.parametrize("case", GOOD)
def test_a_script_whose_names_all_exist_passes(check, case):
    code, envelope = check(GOOD[case])
    (found,) = envelope["data"]["checks"]
    assert (code, found["status"], found["names"]) == (0, "pass", [])
    assert found["checked"] > 0


A, C = "table account", "table contact"
PROP, NAV, SET = "column", "navigation property", "entity set"
BAD = {
    "set": (f'\nfetch("{API}/acounts?$top=1");', [(2, SET, "acounts", "the target")]),
    "set-by-key": (f'fetch("{API}/new_Things({ID})");', [(1, SET, "new_Things", "the target")]),
    "set-case": (f'fetch("{API}/Accounts");', [(1, SET, "Accounts", "the target")]),
    "select": (f'fetch("{API}/accounts?$select=name,nope");', [(1, PROP, "nope", A)]),
    "select-case": (f'fetch("{API}/accounts?$select=Name");', [(1, PROP, "Name", A)]),
    "select-label-column": (
        f'fetch("{API}/accounts?$select=primarycontactidname,owneridtype");',
        [(1, PROP, "owneridtype", A), (1, PROP, "primarycontactidname", A)],
    ),
    "orderby": (f'fetch("{API}/accounts?$orderby=nope desc");', [(1, PROP, "nope", A)]),
    "filter": (
        f'fetch("{API}/accounts?$filter=(name eq \'gone\' and '
    'nope eq 1) or startswith(nop2,\'x\')");',
        [(1, PROP, "nop2", A), (1, PROP, "nope", A)],
    ),
    "filter-path": (
        f'fetch("{API}/accounts?$filter=primarycontactid/name eq \'x\'");',
        [(1, PROP, "name", C)],
    ),
    "filter-lambda": (
        f'fetch("{API}/accounts?$filter=contact_customer_accounts/any(o:o/name eq \'x\')");',
        [(1, PROP, "name", C)],
    ),
    "query-function": (
        f"fetch(\"{API}/accounts?$filter=Microsoft.Dynamics.CRM.In(PropertyName='nope',"
        "PropertyValues=['a'])\");",
        [(1, PROP, "nope", A)],
    ),
    "expand": (f'fetch("{API}/accounts?$expand=nope($select=x)");', [(1, NAV, "nope", A)]),
    "expand-column": (f'fetch("{API}/accounts?$expand=name");', [(1, NAV, "name", A)]),
    "expand-nested": (
        f'fetch("{API}/accounts?$expand=primarycontactid($select=name;$expand=nope)");',
        [(1, PROP, "name", C), (1, NAV, "nope", C)],
    ),
    "segment": (f'fetch("{API}/accounts({ID})/nope");', [(1, PROP, "nope", A)]),
    "alternate-key": (f"fetch(\"{API}/accounts(nope='x')\");", [(1, PROP, "nope", A)]),
    "alternate-key-on-a-later-segment": (
        f"fetch(\"{API}/accounts({ID})/contact_customer_accounts(nope='x')\");",
        [(1, PROP, "nope", C)],
    ),
    "line-of-the-literal": (
        f'var o = "?$select=name" +\n  ",nope";\nfetch("{API}/accounts" + o);',
        [(2, PROP, "nope", A)],
    ),
    "template-lines": (f"fetch(`{API}/accounts\n?$select=nope`);", [(2, PROP, "nope", A)]),
    "webapi-table": (
        'Xrm.WebApi.deleteRecord("accounts", id);',
        [(1, "table", "accounts", "the target")],
    ),
    "webapi-options": (
        'Xrm.WebApi.retrieveMultipleRecords("account",\n "?$select=nope");',
        [(2, PROP, "nope", A)],
    ),
    "webapi-body": (
        'var data = {nope: 1};\ndata.nop2 = 2;\nXrm.WebApi.updateRecord("account", id, data);',
        [(1, PROP, "nope", A), (2, PROP, "nop2", A)],
    ),
    "bind-navigation": (
        'Xrm.WebApi.createRecord("contact", '
    '{"parentcustomerid@odata.bind": "/accounts(" + id + ")"});',
        [(1, NAV, "parentcustomerid", C)],
    ),
    "bind-set": (
        'Xrm.WebApi.createRecord("account", '
    '{"primarycontactid@odata.bind": "/contact(" + id + ")"});',
        [(1, SET, "contact", "the target")],
    ),
    "lookup-compared": (
        f'fetch("{API}/accounts?$filter=primarycontactid eq {ID}&$orderby=primarycontactid");',
        [(1, PROP, "primarycontactid", A)],
    ),
    "filter-cast": (
        f'fetch("{API}/activitypointers?$filter=Microsoft.Dynamics.CRM.task/nope eq 1");',
        [(1, PROP, "nope", "table task")],
    ),
    "expand-cast": (
        f'fetch("{API}/lists?$expand=listaccount_association/Microsoft.Dynamics.CRM.nope");',
        [(1, "table", "nope", "the target")],
    ),
    "no-leading-slash": (f'fetch("{API[1:]}/nopes(1)");', [(1, SET, "nopes", "the target")]),
    "batch-line": (
        f"send(`GET {API}/accounts?$select=nope HTTP/1.1\n\nGET {API}/nopes HTTP/1.1\n`);",
        [(1, PROP, "nope", A), (3, SET, "nopes", "the target")],
    ),
    "split-version": (
        'fetch(u + "/api/data/v" + p[0] + "." + p[1] + "/nopes?$select=nope");',
        [(1, SET, "nopes", "the target")],
    ),
    "beside-a-deleted-key": (
        'var d = {name: "x", nope: 1};\ndelete d["@odata.etag"];\n'
        'd["primarycontactid@odata.bind"] = "/contactz(1)";\n'
        'Xrm.WebApi.updateRecord("account", id, d);',
        [(1, PROP, "nope", A), (3, SET, "contactz", "the target")],
    ),
    "nested-key-set-before-the-call": (
        "var c = {};\nvar d = {primarycontactid: c};\nc.nope = 1;\n"
        'Xrm.WebApi.createRecord("account", d);',
        [(3, PROP, "nope", C)],
    ),
    "key-set-in-a-helper-below": (
        'var d = {};\nfunction save() { fill(); Xrm.WebApi.createRecord("account", d); }\n'
        "function fill() { d.nope = 1; }",
        [(3, PROP, "nope", A)],
    ),
    "webapi-nested-body": (
        'Xrm.WebApi.createRecord("account", {primarycontactid: {nope: 1}});',
        [(1, PROP, "nope", C)],
    ),
    "webapi-nested-variable": (
        'var c = {nope: 1};\nXrm.WebApi.createRecord("account", {primarycontactid: c});',
        [(1, PROP, "nope", C)],
    ),
    "webapi-lookup-in-body": (
        'Xrm.WebApi.createRecord("contact", {parentcustomerid: id});',
        [(1, PROP, "parentcustomerid", C)],
    ),
    "webapi-augmented": (
        'var d = {name: "x"};\nd.nope += 1;\nXrm.WebApi.createRecord("account", d);',
        [(2, PROP, "nope", A)],
    ),
    "bind-list": (
        'Xrm.WebApi.createRecord("account", {"contact_customer_accounts@odata.bind": '
        '["/contacts(1)", "/contactz(1)"]});',
        [(1, SET, "contactz", "the target")],
    ),
    "bind-without-a-table": (
        'var body = {};\nbody["nope@odata.bind"] = "/contacts(" + id + ")";\nsend(body);',
        [(2, NAV, "nope", "any table")],
    ),
}  # fmt: skip


@pytest.mark.parametrize("case", BAD)
def test_an_unknown_name_fails_with_its_line_and_what_it_was_looked_up_on(check, case):
    script, expected = BAD[case]
    code, envelope = check(script)
    assert (code, envelope["ok"], _status(envelope)) == (1, False, "fail")
    assert sorted(_names(envelope, "unknown")) == sorted(expected)


def test_a_name_in_another_case_says_how_the_target_spells_it(check):
    _, envelope = check(f'fetch("{API}/accounts?$select=Name");')
    (name,) = envelope["data"]["checks"][0]["names"]
    assert "case-sensitive" in name["reason"] and "`name`" in name["reason"]


OK_CALL = 'Xrm.WebApi.deleteRecord("account", id);\n'
RUN_TIME = {
    "set": f'fetch("{API}/" + set + "?$select=name");',
    "part-of-a-name": f'fetch("{API}/accounts?$select=new_" + suffix);',
    "select": f'fetch("{API}/accounts?$select=" + columns);',
    "filter-start": f'fetch("{API}/accounts?$filter=" + filter);',
    "filter-name": f'fetch("{API}/accounts?$filter=" + column + " eq 1");',
    "options": 'Xrm.WebApi.retrieveMultipleRecords("account", options());',
    "table": 'Xrm.WebApi.retrieveRecord(table, id, "?$select=name");',
    "base-in-a-parameter": 'function f(u) { fetch(u + "/accounts?$select=nope"); }',
    "base-returned": f'function root() {{ return "{API}/"; }}\nfetch(root() + "nopes");',
    "changed-variable": f'var u = "{API}/accounts";\nu += "?$select=nope";\nfetch(u);',
    "body": 'function f(data) { Xrm.WebApi.createRecord("account", data); }',
    "computed-key": 'Xrm.WebApi.createRecord("account", {[key]: 1});',
    "bind-key": 'var d = {};\nd[nav + "@odata.bind"] = "/contacts(1)";',
    "bind-value": 'Xrm.WebApi.createRecord("account", {"primarycontactid@odata.bind": ref});',
    "bind-table-not-known": 'send({"primarycontactid@odata.bind": "/contacts(1)"});',
    "function": f'fetch("{API}/WhoAmI()");',
    "action": f'fetch("{API}/new_Approve", {{method: "POST"}});',
    "lower-case-action": f'fetch("{API}/new_approve", {{method: "POST"}});',
    "function-with-arguments": f"fetch(\"{API}/new_getrate(Code='x')\");",
    "function-with-run-time-arguments": f'fetch("{API}/RetrieveNope(" + args + ")");',
    "format-placeholders": f'format("{API}/{{0}}({{1}})?$select=name", set, id);',
    "replaced-placeholder": f'fetch("{API}/accounts?$select=%COLS%".replace("%COLS%", c));',
    "prose": f'log("see {API}/accounts, then stop");',
    "concat": f'fetch("{API}/accounts".concat("(", id, ")/nope"));',
    "join": f'fetch(["{API}/accounts", "nope"].join("/"));',
    "option-set-apart": 'url.searchParams.set("$select", "nope");',
    "webapi-in-a-parameter": 'function f(api) { api.deleteRecord("nope", id); }',
    "webapi-in-a-property": 'this.api.deleteRecord("nope", id);',
    "webapi-destructured": 'const {WebApi: w} = Xrm;\nw.deleteRecord("nope", id);',
    "path-after-the-version": f'fetch(b + "{API}" + path + "?$select=nope");',
    "path-for-the-version": 'fetch(b + "/api/data/" + path + "?$filter=nope eq 1");',
    "prefix-after-the-version": f'fetch("{API}" + prefix + "nopes(1)");',
    "replaced-word": f'fetch("{API}/accounts?$select=COLS".replace("COLS", c));',
    "replaced-set": f'fetch("{API}/entity(1)?$select=name".replace("entity", c));',
    "nested-key-set-later": "var d = {primarycontactid: {}};\nd.primarycontactid.nope = 1;\n"
    'Xrm.WebApi.createRecord("account", d);',
    "nested-record-pushed": "var d = {contact_customer_accounts: []};\n"
    'd.contact_customer_accounts.push({nope: 1});\nXrm.WebApi.createRecord("account", d);',
    "method-destructured": 'const {deleteRecord} = Xrm.WebApi;\ndeleteRecord("nope", id);',
    "method-in-a-variable": 'var del = Xrm.WebApi.deleteRecord;\ndel("nope", id);',
    "method-by-call": 'Xrm.WebApi.deleteRecord.call(Xrm.WebApi, "nope", id);',
    "record-with-a-default-name": "var d = {};\nvar e = d || {};\ne.nope = 1;\n"
    'Xrm.WebApi.createRecord("account", d);',
    "record-that-holds-itself": 'var c = {fullname: "x"};\nc.parentcustomerid_account = '
    '{primarycontactid: c};\nXrm.WebApi.createRecord("contact", c);',
    "record-in-another": "var d = {};\nvar r = {data: d};\nr.data.nope = 1;\n"
    'Xrm.WebApi.createRecord("account", d);',
    "option-as-a-key": f'$.ajax({{url: "{API}/accounts", data: {{$select: "nope"}}}});',
    "version-and-path": 'fetch(u + "/api/data/v" + v + path + "?$select=nope");',
    "version-returned": 'function base() { return u + "/api/data/v" + v; }',
    "replaced-in-place": f'var u = "{API}/accounts?$select=COLS";\n'
    'u = u.replace("COLS", c);\nfetch(u);',
    "method-off-an-alias": 'var api = Xrm.WebApi;\nvar del = api.deleteRecord;\ndel("nope", id);',
    "key-set-in-a-callback": 'var d = {name: "x"};\nXrm.WebApi.createRecord("account", d)'
    ".then(function (r) { d.result = r.id; });",
    "deleted-run-time-key": 'var d = {name: "x", tmp: 1};\nfor (var k in d) delete d[k];\n'
    'Xrm.WebApi.createRecord("account", d);',
    "deleted-key": 'var d = {name: "x", tmp: 1};\ndelete d.tmp;\n'
    'Xrm.WebApi.createRecord("account", d);',
    "key-set-after-the-call": 'var d = {name: "x"};\nXrm.WebApi.createRecord("account", d);\n'
    "d.result = 1;",
    "record-filled-by-a-call": "var d = {};\nObject.assign(d, {nope: 1});\n"
    'Xrm.WebApi.createRecord("account", d);',
    "record-with-a-second-name": "var d = {};\nvar e = d;\ne.nope = 1;\n"
    'Xrm.WebApi.createRecord("account", d);',
    "query-function-parameter": f'fetch("{API}/accounts?$filter=Microsoft.Dynamics.CRM.On('
    "PropertyName=@p1,PropertyValue=@p2)&@p1='nope'\");",
    "bound-operation": f'fetch("{API}/accounts({ID})/Microsoft.Dynamics.CRM.new_Do");',
    "metadata": f"fetch(\"{API}/EntityDefinitions(LogicalName='account')?$select=LogicalName\");",
    "execute": "Xrm.WebApi.online.execute(request);",
    "fetchxml": 'Xrm.WebApi.retrieveMultipleRecords("account", "?fetchXml=<fetch/>");',
}


@pytest.mark.parametrize("case", RUN_TIME)
def test_a_name_the_script_does_not_spell_out_is_listed_as_unchecked(check, case):
    code, envelope = check(OK_CALL + RUN_TIME[case])
    assert (code, _status(envelope)) == (0, "pass")
    assert _names(envelope, "unchecked") and not _names(envelope, "unknown")


APPENDED = {
    "number-in-a-filter": "accounts?$filter=statuscode eq 1",
    "literal-in-a-filter": "accounts?$filter=name eq null",
    "expand-item": "accounts?$expand=primarycontactid($select=fullname)",
    "nested-options-left-open": "accounts?$expand=primarycontactid($select=",
    "option-name": "accounts?$",
    "option-with-another-value": "accounts?$select=name&$top=5",
    "count-segment": "accounts/$count",
    "expand-count": "accounts?$expand=contact_customer_accounts/$count",
    "record-key": "accounts(1)/primarycontactid(1)",
    "alternate-key": "accounts(name='x'",
    "query-function": "accounts?$filter=Microsoft.Dynamics.CRM.",
}


@pytest.mark.parametrize("case", APPENDED)
def test_run_time_text_joined_to_the_end_of_finished_text_is_listed(check, case):
    tail = {"option-name": "=nope", "alternate-key": ")", "nested-options-left-open": ""}
    script = f'fetch("{API}/{APPENDED[case]}" + more + "{tail.get(case, "")}");'
    code, envelope = check(OK_CALL + script)
    assert (code, _status(envelope)) == (0, "pass")
    assert _names(envelope, "unchecked") and not _names(envelope, "unknown")


def test_an_annotation_key_that_ends_at_run_time_is_listed(check):
    script = 'Xrm.WebApi.createRecord("account", {["primarycontactid@" + bind]: "/contacts(1)"});'
    code, envelope = check(OK_CALL + script)
    assert (code, _status(envelope)) == (0, "pass")
    assert _names(envelope, "unchecked")


@pytest.mark.parametrize(
    "query",
    [
        '$filter=statuscode eq " + v + "',
        '$filter=createdon ge 2024-" + m + "-01',
        '$filter=createdon ge " + d + "T00:00:00Z',
        "$filter=name eq '\" + v + \"'",
        '$select=name&$top=" + n + "',
        '$expand=primarycontactid($select=fullname;$top=" + n + ")',
    ],
)
def test_a_value_built_at_run_time_is_not_listed(check, query):
    code, envelope = check(f'fetch("{API}/accounts?{query}");')
    assert (code, _status(envelope)) == (0, "pass")
    assert not _names(envelope, "unchecked")


LATER = {
    "added-to-a-variable": 'var u = URL;\nu += "(1)/nope";\nfetch(u);',
    "variable-and-text": 'var u = URL;\nu = u + "(1)/nope";\nfetch(u);',
    "second-value": 'var u = URL;\nif (x) u = other;\nfetch(u + "(1)/nope");',
    "second-value-in-a-template": "var u = URL;\nif (x) u = other;\nfetch(`${u}(1)/nope`);",
    "property": 'var o = {url: URL};\nfetch(o.url + "(1)/nope");',
    "assigned-property": 'this.url = URL;\nthis.url += "(1)/nope";',
    "returned": 'function root() { return URL; }\nfetch(root() + "(1)/nope");',
    "arrow": 'var root = () => URL;\nfetch(root() + "(1)/nope");',
    "method": 'var o = {root: function () { return URL; }};\nfetch(o.root() + "(1)/nope");',
    "parameter": 'function get(u) { fetch(u + "(1)/nope"); }\nget(URL);',
    "choice": 'fetch((x ? URL : other) + "(1)/nope");',
    "returned-then-held": "function root() { return URL; }\nvar u = root();\n"
    'fetch(u + "(1)/nope");',
    "property-then-held": 'var o = {url: URL};\nvar u = o.url;\nfetch(u + "(1)/nope");',
    "parameter-then-held": 'function get(p) { var u = p; fetch(u + "(1)/nope"); }\nget(URL);',
    "bare-parameter": 'var get = u => fetch(u + "(1)/nope");\nget(URL);',
    "parameter-with-a-default": 'function get(u = "") { fetch(u + "(1)/nope"); }\nget(URL);',
    "parameter-after-a-comment": 'function get(/* the url */ u) { fetch(u + "(1)/nope"); }\n'
    "get(URL);",
    "function-with-two-names": "N.root = function N_root() { return URL; };\n"
    'fetch(N.root() + "(1)/nope");',
    "awaited": 'async function root() { return URL; }\nfetch((await root()) + "(1)/nope");',
    "undeclared": 'u = URL;\nfetch(u + "(1)/nope");',
    "guarded": 'var u = x && URL;\nfetch(u + "(1)/nope");',
    "shorthand": 'var url = URL;\nvar o = {url};\nfetch(o.url + "(1)/nope");',
    "default": 'var u = given || URL;\nfetch(u + "(1)/nope");',
}


@pytest.mark.parametrize("case", LATER)
def test_an_address_that_gets_more_text_out_of_sight_is_listed(check, case):
    code, envelope = check(LATER[case].replace("URL", f'"{API}/accounts"'))
    assert (code, _status(envelope)) == (0, "pass")
    assert _names(envelope, "unchecked") and not _names(envelope, "unknown")


@pytest.mark.parametrize(
    "script",
    [
        "var u;\nif (x) u = URL; else u = URL;\nfetch(u);",
        "var o = {url: URL};\n$.ajax(o);\nlog(o.url);",
        "function root() { return URL; }\nfetch(root());",
        'function get(u) { fetch(u); }\nget(URL);\nlog("a" + u);',
        'var o = {url: URL, name: "a"};\nvar name = o.url && o.name;\nlog(name + ".");',
        'var urls = [], names = ["a"];\nurls[0] = URL;\nlog(names[0] + "." + names[1] + ".");',
        'var u = x ? URL : URL;\nlog("GET " + u);',
    ],
)
def test_an_address_that_gets_no_more_text_is_not_listed(check, script):
    code, envelope = check(script.replace("URL", f'"{API}/accounts?$select=name"'))
    assert (code, _status(envelope)) == (0, "pass")
    assert not _names(envelope, "unchecked")


def test_an_address_handed_on_as_a_shorthand_property_is_read(check):
    script = f'var url = "{API}/nopes?$select=name";\n$.ajax({{url, method: "GET"}});'
    code, envelope = check(OK_CALL + script)
    assert (code, _status(envelope)) == (1, "fail")
    assert _names(envelope, "unknown") == [(2, SET, "nopes", "the target")]


def test_a_script_with_only_run_time_names_is_not_run_rather_than_passed(check):
    code, envelope = check(f'fetch("{API}/" + set);')
    assert (code, _status(envelope)) == (0, "not_run")
    assert envelope["data"]["checks"][0]["checked"] == 0


def test_a_target_with_no_entity_set_names_gives_not_run_and_says_why(check):
    records = _entity("account", None, {"name": "String"})
    code, envelope = check(BAD["select"][0], records)
    assert (code, envelope["ok"], _status(envelope)) == (0, True, "not_run")
    assert "records no entity set names" in envelope["data"]["checks"][0]["reasons"][0]


STOCK_OUT = inv.Scope("org", (), system="excluded")
SOLUTION = inv.Scope("solutions", ("contoso",))


@pytest.mark.parametrize(
    ("scope", "says"), [(STOCK_OUT, "stock components"), (SOLUTION, "--solution")]
)
def test_a_table_left_out_of_the_target_gives_not_run(check, scope, says):
    script = OK_CALL + 'Xrm.WebApi.deleteRecord("incident", id);'
    code, envelope = check(script, scope=scope)
    assert (code, _status(envelope)) == (0, "not_run")
    assert _names(envelope, "not_answered") == [(2, "table", "incident", "the target")]
    assert says in " ".join(envelope["data"]["checks"][0]["reasons"])


@pytest.mark.parametrize(
    ("query", "kind"), [("$select=nope", PROP), ("$expand=nope", NAV)], ids=["column", "navigation"]
)
def test_a_solution_target_can_hold_a_table_in_part(check, query, kind):
    code, envelope = check(OK_CALL + f'fetch("{API}/accounts?{query}");', scope=SOLUTION)
    assert (code, _status(envelope)) == (0, "not_run")
    assert _names(envelope, "not_answered") == [(2, kind, "nope", A)]


def test_a_kind_the_extract_did_not_completely_read_does_not_rule_a_name_out(check):
    script = OK_CALL + f'fetch("{API}/accounts?$select=nope");'
    code, envelope = check(script, partial="attribute")
    assert (code, _status(envelope)) == (0, "not_run")
    assert "not completely read" in envelope["data"]["checks"][0]["reasons"][0]


def test_a_name_the_target_can_rule_out_still_fails_beside_one_it_cannot(check):
    script = OK_CALL + f'fetch("{API}/incidents");\nfetch("{API}/accounts?$select=Name");'
    code, envelope = check(script, scope=SOLUTION)
    assert (code, _status(envelope)) == (1, "fail")
    assert _names(envelope, "unknown") == [(3, PROP, "Name", A)]
    assert _names(envelope, "not_answered") == [(2, SET, "incidents", "the target")]


def test_a_target_from_before_collection_names_were_recorded_does_not_rule_one_out(check):
    old = _one_to_many("contact_customer_accounts", "account", "contact", "parentcustomerid",
                       "parentcustomerid_account", None)  # fmt: skip
    script = f'fetch("{API}/accounts?$expand=contact_customer_accounts,nope");'
    code, envelope = check(script, [*TABLES, old])
    assert (code, _status(envelope)) == (0, "not_run")
    assert _names(envelope, "not_answered") == [
        (1, NAV, "contact_customer_accounts", A),
        (1, NAV, "nope", A),
    ]
    assert "extract it again" in envelope["data"]["checks"][0]["reasons"][0]


@pytest.mark.parametrize(
    ("path", "column"),
    [
        (f"accounts({ID})/primarycontactid", "primarycontactid"),
        ("accounts?$filter=primarycontactid/fullname eq 'x'", "primarycontactid"),
        ("accounts?$select=primarycontactid", "primarycontactid"),
    ],
)
def test_a_lookup_whose_navigation_property_was_not_recorded_is_not_answered(check, path, column):
    script = OK_CALL + f'fetch("{API}/{path}");'
    code, envelope = check(script, [*TABLES, *RELATIONS[1:]], partial="relationship")
    assert (code, _status(envelope)) == (0, "not_run")
    assert _names(envelope, "not_answered") == [(2, PROP, column, A)]


def test_a_lookup_with_a_recorded_navigation_property_of_another_name_still_fails(check):
    script = f'fetch("{API}/contacts?$select=parentcustomerid");'
    code, envelope = check(script, partial="relationship")
    assert (code, _status(envelope)) == (1, "fail")


def test_a_collection_name_the_server_returned_as_null_is_not_the_schema_name(check):
    none = _one_to_many("contact_customer_accounts", "account", "contact", "parentcustomerid",
                        "parentcustomerid_account", None)  # fmt: skip
    none = replace(none, fields={**none.fields, "referenced_navigation_property": None})
    script = f'fetch("{API}/accounts?$expand=contact_customer_accounts");'
    code, envelope = check(script, [*TABLES, none])
    assert (code, _status(envelope)) == (1, "fail")


def test_a_name_in_another_case_on_no_known_table_can_be_one_outside_the_scope(check):
    script = 'send({"PrimaryContactId@odata.bind": "/contacts(1)"});'
    code, envelope = check(script, scope=SOLUTION)
    assert (code, _status(envelope)) == (0, "not_run")
    assert _names(envelope, "not_answered") == [(1, NAV, "PrimaryContactId", "any table")]


def test_a_name_the_target_cannot_answer_stays_so_where_the_script_changes_it(check):
    script = f'fetch("{API}/incidents(1)?$select=COLS".replace("COLS", c));'
    code, envelope = check(OK_CALL + script, scope=SOLUTION)
    assert (code, _status(envelope)) == (0, "not_run")


def test_a_surrogate_escape_does_not_break_the_terminal_output(check):
    code, text = check(f'fetch("{API}/accounts?$select=no\\uD83Dpe");', args=())
    assert code == 0
    assert "not spelled as a name" in text


def test_the_output_gives_no_score_and_nothing_is_written(check, tmp_path):
    _, envelope = check(BAD["select"][0])
    assert set(envelope["data"]) == {
        "script",
        "target_inventory",
        "result",
        "not_run",
        "checks",
        "note",
    }
    assert set(envelope["data"]["checks"][0]) == {
        "check",
        "status",
        "reasons",
        "checked",
        "names",
        "failures",
    }
    assert sorted(p.name for p in tmp_path.rglob("*")) == ["manifest.json", "script.js", "target"]
    assert (tmp_path / "script.js").read_text(encoding="utf-8") == BAD["select"][0]


def test_the_terminal_output_lists_the_same_rows_and_exit_code(check):
    code, text = check(BAD["select"][0], args=())
    assert code == 1
    assert "unknown" in text and "nope" in text and "web_api_names" in text


@pytest.mark.parametrize("script", ["fetch(;", "<!DOCTYPE html><p>a</p>"])
def test_a_script_that_does_not_parse_is_an_error(check, script):
    code, envelope = check(script)
    assert (code, envelope["ok"]) == (1, False)
    assert "does not parse" in envelope["error"]


@pytest.mark.parametrize("name", ["page.html", "page.HTM"])
def test_an_html_page_is_refused(check, tmp_path, name):
    check("x();")
    page = tmp_path / name
    page.write_text(f'<html><script>fetch("{API}/nopes");</script></html>', encoding="utf-8")
    argv = ["--json", "inventory", "check-edit", str(page), "--target-inventory"]
    res = CliRunner().invoke(cli, [*argv, str(tmp_path / "target")])
    assert res.exit_code == 1
    assert "HTML page" in json.loads(res.stdout)["error"]


def test_an_unreadable_target_is_an_error(tmp_path):
    script = tmp_path / "a.js"
    script.write_text("x();", encoding="utf-8")
    argv = ["--json", "inventory", "check-edit", str(script), "--target-inventory", str(tmp_path)]
    res = CliRunner().invoke(cli, argv)
    assert res.exit_code == 1
    assert json.loads(res.stdout)["ok"] is False
