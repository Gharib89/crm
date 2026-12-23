"""`crm inventory results`: start a verification results file and record outcomes in it."""

# pyright: basic

from __future__ import annotations

import hashlib
import json
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import jsonschema
import pytest
from click.testing import CliRunner

from crm.cli import cli
from crm.core import inventory_results
from crm.core.inventory_convert import LEDGER_NAME
from crm.core.inventory_packages import (
    Edge,
    PackagesResult,
    Requirement,
    Unknown,
    WorkPackage,
    read_packages,
    write_packages,
)
from crm.core.inventory_results import record_result
from crm.tests.test_inventory_convert_handlers import (
    BASIC_JS,
    LIB,
    _event,
    _handler,
    _pipeline,
    _xml,
)
from crm.tests.test_inventory_verify import ENV, PACKAGES, SCHEMA, _result, _write_packages

PKG, REQ, OTHER_REQ = "pkg-00000000000a", "req-00000000000000a1", "req-00000000000000a2"
MANIFEST = "c" * 64


def _run(*args: str | Path):
    return CliRunner().invoke(cli, ["--json", "inventory", *map(str, args)])


def _data(res) -> dict:
    assert res.exit_code == 0, res.output
    return json.loads(res.output)["data"]


def _refused(res) -> str:
    assert res.exit_code == 1, res.output
    return json.loads(res.output)["error"]


def _load(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def _sha(body: bytes) -> str:
    return hashlib.sha256(body).hexdigest()


@pytest.fixture
def packages(tmp_path: Path) -> Path:
    return _write_packages(tmp_path / "packages")


@pytest.fixture
def results(packages: Path, tmp_path: Path) -> Path:
    path = tmp_path / "run" / "results.json"
    _data(_run("results", "init", packages, "--out", path))
    return path


@pytest.fixture
def log(tmp_path: Path) -> Path:
    path = tmp_path / "elsewhere" / "approve.log"
    path.parent.mkdir()
    path.write_bytes(b"budget locked\n")
    return path


def _record(packages: Path, results: Path, requirement: str, outcome: str, *extra: str | Path):
    return _run(
        "results", "record", packages, "--results", results,
        "--requirement", requirement, "--outcome", outcome, *extra,
    )  # fmt: skip


def _report(packages: Path, results: Path) -> dict:
    out = results.parent.parent / "report.json"
    _data(_run("verify", packages, "--results", results, "--out", out))
    return _load(out)


def test_init_writes_every_requirement_not_tested_and_verify_accepts_it(packages, tmp_path):
    path = tmp_path / "new" / "results.json"

    data = _data(_run("results", "init", packages, "--out", path))

    assert data == {
        "out": str(path),
        "packages_sha256": read_packages(packages).sha256,
        "packages": 6,
        "requirements": 8,
        "touched": None,
        "untouched": None,
        "undetermined": None,
    }
    written = _load(path)
    jsonschema.Draft202012Validator(_load(SCHEMA)).validate(written)
    assert written["results"] == [
        {"package": pid, "requirement": rid, "outcome": "not_tested", "evidence": []}
        for pid, rids in PACKAGES.items()
        for rid in rids
    ]
    report = _report(packages, path)
    assert report["counts"] == {"failed": 0, "blocked": 0, "not_tested": 6, "complete": 0}
    reasons = {r["reason"] for p in report["packages"] for r in p["requirements"]}
    assert reasons == {"recorded"}


def test_init_never_overwrites_a_file_or_writes_into_an_input(packages, results, tmp_path):
    before = results.read_bytes()

    assert "already exists" in _refused(_run("results", "init", packages, "--out", results))
    assert "is inside" in _refused(
        _run("results", "init", packages, "--out", packages / "results.json")
    )

    assert results.read_bytes() == before
    assert not (packages / "results.json").exists()


def test_init_does_not_overwrite_a_file_that_appears_while_it_reads(
    packages, tmp_path, monkeypatch
):
    path = tmp_path / "results.json"

    def read_slowly(folder):
        path.write_text("recorded", encoding="utf-8")
        return read_packages(folder)

    monkeypatch.setattr(inventory_results, "read_packages", read_slowly)

    assert "already exists" in _refused(_run("results", "init", packages, "--out", path))
    assert path.read_text(encoding="utf-8") == "recorded"


def _graph(tmp_path: Path) -> Path:
    """One requirement per way a patch can reach it, or not."""
    requirements = {
        "req-step": ("plugin_step", "step:s"),
        "req-page": ("form_script", "form:page"),
        "req-form": ("form_script", "form:itself"),
        "req-ribbon": ("ribbon_command", "ribbon:account"),
        "req-lib-user": ("form_script", "form:other"),
        "req-process": ("process_trigger", "process:p"),
        "req-sitemap": ("sitemap_entry", "sitemap:"),
    }
    edges = (
        Edge("step:s", "plugin_type:t", "step_plugin_type"),
        Edge("plugin_type:t", "plugin_assembly:a", "plugin_type_assembly"),
        Edge("form:page", "web_resource:page.htm", "form_library"),
        Edge("web_resource:page.htm", "web_resource:patched.js", "web_resource_reference"),
        Edge("web_resource:patched.js", "web_resource:lib.js", "web_resource_reference"),
        Edge("form:other", "web_resource:lib.js", "form_library"),
        Edge("form:other", None, "unknown", "not_in_inventory", "x"),
        Edge("sitemap:", None, "unknown", "dynamic", "x"),
        Edge("sitemap:", "web_resource:menu.js", "sitemap_reference"),
    )
    package = WorkPackage(
        id=PKG,
        members=("form:page",),
        edges=edges,
        source=(Unknown("synthetic"),),
        consumers=(Unknown("synthetic"),),
        findings=(Unknown("synthetic"),),
        expected_behavior=(Unknown("synthetic"),),
        verification=tuple(Requirement(i, k, m, {}) for i, (k, m) in requirements.items()),
        scenarios=(),
    )
    out = tmp_path / "graph"
    write_packages(PackagesResult({"manifest_sha256": MANIFEST}, (package,), (), (), (), {}), out)
    return out


def _ledger(folder: Path, *entries: tuple[str, str, str], manifest: str = MANIFEST) -> Path:
    folder.mkdir()
    rows = [{"kind": kind, "key": key, "status": status} for kind, key, status in entries]
    data = {"schema_version": 1, "inventory": {"manifest_sha256": manifest}, "entries": rows}
    (folder / LEDGER_NAME).write_text(json.dumps(data), encoding="utf-8")
    return folder


@pytest.mark.parametrize(
    ("patched", "touched"),
    [
        (("plugin_assembly", "a"), {"req-step"}),
        (("web_resource", "patched.js"), {"req-page"}),
        (("web_resource", "lib.js"), {"req-page", "req-lib-user"}),
        (("web_resource", "menu.js"), {"req-sitemap"}),
        (("form", "itself"), {"req-form"}),
        (("ribbon_diff", "account"), {"req-ribbon"}),
        (("ribbon_diff", ""), {"req-ribbon"}),
        (("ribbon_diff", "contact"), set()),
    ],
)
def test_init_marks_what_a_patch_reaches_and_leaves_it_all_not_tested(tmp_path, patched, touched):
    packages, path = _graph(tmp_path), tmp_path / "run" / "results.json"
    convert = _ledger(
        tmp_path / "convert", (*patched, "patched"), ("process", "p", "manual-review")
    )

    data = _data(_run("results", "init", packages, "--out", path, "--convert", convert))

    rows = _load(path)["results"]
    assert {r["requirement"] for r in rows if r["touched_by_patch"] is True} == touched
    unsettled = {r["requirement"] for r in rows if r["touched_by_patch"] is None}
    assert unsettled == {"req-sitemap"} - touched
    assert {r["outcome"] for r in rows} == {"not_tested"}
    assert (data["touched"], data["undetermined"]) == (len(touched), len(unsettled))
    assert data["untouched"] == 7 - len(touched) - len(unsettled)
    jsonschema.Draft202012Validator(_load(SCHEMA)).validate(_load(path))
    assert _report(packages, path)["counts"]["not_tested"] == 1


def test_init_marks_the_requirements_of_a_real_convert_output(tmp_path):
    clean = "new_/scripts/tidy.js"
    forms = {
        "Main": _xml(_event("onload", _handler("onLoad"))),
        "Clean": _xml(_event("onload", _handler("onClean", library=clean))),
    }
    run = _pipeline(tmp_path, {LIB: BASIC_JS, clean: "function onClean() {}\n"}, forms)
    path = tmp_path / "run" / "results.json"

    _data(_run("results", "init", tmp_path / "packages", "--out", path, "--convert", run["out"]))

    requirements = read_packages(tmp_path / "packages").requirements
    libraries = {q.id: q.details["libraries"] for reqs in requirements.values() for q in reqs}
    marks = [(libraries[r["requirement"]], r["touched_by_patch"]) for r in _load(path)["results"]]
    assert sorted(marks) == [([LIB], True), ([clean], False)]


@pytest.mark.parametrize(
    ("entry", "manifest", "match"),
    [
        (("form", "itself", "patched"), "d" * 64, "another inventory"),
        (("form", None, "patched"), MANIFEST, "malformed entry"),
        (("form", "itself", "Patched"), MANIFEST, "malformed entry"),
    ],
)
def test_init_refuses_a_convert_output_it_cannot_trust(tmp_path, entry, manifest, match):
    packages, path = _graph(tmp_path), tmp_path / "results.json"
    convert = _ledger(tmp_path / "convert", entry, manifest=manifest)

    error = _refused(_run("results", "init", packages, "--out", path, "--convert", convert))

    assert match in error
    assert not path.exists()


def _with_edge(packages: Path, **edge) -> Path:
    file = packages / f"{PKG}.json"
    document = _load(file)
    document["edges"].append(edge)
    file.write_text(json.dumps(document), encoding="utf-8")
    return packages


@pytest.mark.parametrize("edge", [{}, {"reason": "a reason of a later version"}])
def test_init_leaves_the_mark_open_for_a_reference_it_cannot_classify(tmp_path, edge):
    packages = _with_edge(_graph(tmp_path), **{"from": "process:p", "to": None}, **edge)
    convert, path = _ledger(tmp_path / "convert"), tmp_path / "results.json"

    _data(_run("results", "init", packages, "--out", path, "--convert", convert))

    marks = {r["requirement"]: r["touched_by_patch"] for r in _load(path)["results"]}
    assert marks["req-process"] is None
    assert marks["req-form"] is False


@pytest.mark.parametrize("reason", [["dynamic"], {}, 1])
def test_init_refuses_an_edge_whose_reason_is_no_text(tmp_path, reason):
    packages = _with_edge(_graph(tmp_path), **{"from": "process:p", "to": None}, reason=reason)
    convert, path = _ledger(tmp_path / "convert"), tmp_path / "results.json"

    error = _refused(_run("results", "init", packages, "--out", path, "--convert", convert))

    assert "malformed edges" in error
    assert not path.exists()


@pytest.mark.parametrize("outcome", ["pass", "fail", "blocked", "not_tested"])
def test_record_stores_the_outcome_with_a_hashed_copy_of_its_evidence(
    packages, results, log, outcome
):
    data = _data(_record(packages, results, REQ, outcome, "--evidence", log))

    (evidence,) = data["evidence"]
    copy = results.parent / evidence["path"]
    assert copy.read_bytes() == b"budget locked\n"
    assert evidence["sha256"] == _sha(b"budget locked\n")
    assert (data["package"], data["requirement"], data["outcome"]) == (PKG, REQ, outcome)
    row = _report(packages, results)["packages"][0]["requirements"][0]
    assert (row["id"], row["status"]) == (REQ, outcome)
    assert len(_load(results)["results"]) == 8


def test_record_refuses_a_pass_with_no_evidence(packages, results):
    before = results.read_bytes()

    assert "evidence" in _refused(_record(packages, results, REQ, "pass"))
    assert "evidence" in _refused(_record(packages, results, REQ, "pass", "--negative-control"))

    assert results.read_bytes() == before


def test_record_names_an_unknown_requirement_and_writes_nothing(packages, results, log):
    before = results.read_bytes()

    error = _refused(_record(packages, results, "req-ffff", "pass", "--evidence", log))

    assert "req-ffff" in error
    assert results.read_bytes() == before
    assert [p.name for p in results.parent.iterdir()] == ["results.json"]


def test_record_adds_a_negative_control_beside_the_check(packages, results, log):
    for requirement in (REQ, OTHER_REQ):
        _data(_record(packages, results, requirement, "pass", "--evidence", log))

    held = _data(_record(packages, results, REQ, "fail", "--negative-control"))
    first = _report(packages, results)["packages"][0]
    escaped = _data(
        _record(packages, results, REQ, "pass", "--negative-control", "--evidence", log)
    )
    second = _report(packages, results)["packages"][0]

    assert (held["negative_control"], held["replaced"]) == (True, [])
    assert (first["verdict"], first["requirements"][0]["controls"]) == ("complete", ["held"])
    assert escaped["replaced"] == ["fail"]
    assert second["verdict"] == "not_tested"
    assert second["requirements"][0]["controls"] == ["escaped"]


def test_a_second_record_replaces_the_first_and_says_so(packages, results, log):
    first = _data(_record(packages, results, REQ, "fail", "--actual", "stayed editable"))
    second = _data(_record(packages, results, REQ, "pass", "--evidence", log))

    assert first["replaced"] == ["not_tested"]
    assert second["replaced"] == ["fail"]
    rows = [r for r in _load(results)["results"] if r["requirement"] == REQ]
    assert [(r["outcome"], r.get("actual")) for r in rows] == [("pass", None)]


def test_record_replaces_every_hand_written_row_of_the_requirement(packages, results, log):
    data = _load(results)
    data["results"] += [_result(PKG, REQ, "fail"), _result(PKG, REQ, "fail", negative_control=True)]
    results.write_text(json.dumps(data), encoding="utf-8")

    replaced = _data(_record(packages, results, REQ, "pass", "--evidence", log))["replaced"]

    assert replaced == ["not_tested", "fail"]
    row = _report(packages, results)["packages"][0]["requirements"][0]
    assert (row["status"], row["controls"]) == ("pass", ["held"])


def test_record_keeps_the_patch_mark_and_fields_it_does_not_know(tmp_path, log):
    packages, path = _graph(tmp_path), tmp_path / "run" / "results.json"
    convert = _ledger(tmp_path / "convert", ("form", "itself", "patched"))
    _data(_run("results", "init", packages, "--out", path, "--convert", convert))
    path.write_text(json.dumps({**_load(path), "note": "ours"}), encoding="utf-8")

    _data(_record(packages, path, "req-form", "pass", "--evidence", log))

    written = _load(path)
    row = next(r for r in written["results"] if r["requirement"] == "req-form")
    assert written["note"] == "ours"
    assert (row["outcome"], row["touched_by_patch"]) == ("pass", True)


def test_same_named_evidence_of_two_checks_is_kept_apart(packages, results, tmp_path):
    for requirement, body in ((REQ, b"one"), (OTHER_REQ, b"two")):
        shot = tmp_path / requirement / "shot.png"
        shot.parent.mkdir()
        shot.write_bytes(body)
        _data(_record(packages, results, requirement, "pass", "--evidence", shot))

    assert _report(packages, results)["packages"][0]["verdict"] == "complete"


def test_evidence_named_with_characters_the_format_refuses_still_verifies(
    packages, results, tmp_path
):
    odd = tmp_path / "step log (10 %) é.txt"
    odd.write_bytes(b"x")

    _data(_record(packages, results, REQ, "pass", "--evidence", odd))

    row = _report(packages, results)["packages"][0]["requirements"][0]
    assert row["status"] == "pass"


def test_a_file_name_as_long_as_the_file_system_allows_is_recorded(packages, results, tmp_path):
    long = tmp_path / f"{'a' * 251}.log"
    try:
        long.write_bytes(b"x")
    except OSError:
        pytest.skip("this file system refuses a 255-byte name")

    (evidence,) = _data(_record(packages, results, REQ, "pass", "--evidence", long))["evidence"]

    assert evidence["path"].endswith("a.log")
    assert (results.parent / evidence["path"]).read_bytes() == b"x"


@pytest.mark.skipif(sys.platform == "win32", reason="folder_lock is POSIX only")
def test_records_running_at_the_same_time_lose_no_result(packages, results):
    ids = [rid for rids in PACKAGES.values() for rid in rids]

    def record(rid: str) -> None:
        record_result(packages, results, rid, "blocked", (), {})

    with ThreadPoolExecutor(len(ids)) as pool:
        for _ in range(5):
            list(pool.map(record, ids))
            assert {r["outcome"] for r in _load(results)["results"]} == {"blocked"}
            for rid in ids:
                record_result(packages, results, rid, "not_tested", (), {})


@pytest.mark.parametrize(
    "flags",
    [
        ("--error", ""),
        ("--open-decision", ""),
        ("--environment", "", "org"),
        ("--deployed", "", "a" * 64),
    ],
)
def test_record_refuses_an_empty_value(packages, results, flags):
    before = results.read_bytes()

    refused = _record(packages, results, REQ, "blocked", *flags)

    assert refused.exit_code == 2
    assert flags[0] in refused.output
    assert results.read_bytes() == before


def test_evidence_is_never_copied_through_a_link_out_of_the_folder(
    packages, results, log, tmp_path
):
    outside = tmp_path / "outside"
    outside.mkdir()
    try:
        (results.parent / "evidence").symlink_to(outside, target_is_directory=True)
    except OSError:
        pytest.skip("this account cannot create symlinks")

    error = _refused(_record(packages, results, REQ, "pass", "--evidence", log))

    assert "outside" in error
    assert list(outside.iterdir()) == []


def test_record_refuses_a_linked_results_file(packages, results, log, tmp_path):
    link = tmp_path / "elsewhere" / "results.json"
    try:
        link.symlink_to(results)
    except OSError:
        pytest.skip("this account cannot create symlinks")
    before = results.read_bytes()

    error = _refused(_record(packages, link, REQ, "pass", "--evidence", log))

    assert f"is a link; give the file it points to, {results.resolve()}" in error
    assert results.read_bytes() == before
    assert not (link.parent / "evidence").exists()


def test_verify_judges_a_recorded_file_like_the_same_content_written_by_hand(
    packages, results, log
):
    component, digest = "web_resource:new_/scripts/a.js", "a" * 64
    details = (
        "--expected", "Saving locks the budget", "--actual", "Locked", "--error", "trace 1",
        "--error", "trace 2", "--open-decision", "Confirm the lock", "--deployed", component,
        digest, "--environment", ENV["profile"], ENV["org"],
    )  # fmt: skip
    _data(_record(packages, results, REQ, "pass", "--evidence", log, *details))
    _data(_record(packages, results, OTHER_REQ, "blocked", "--error", "org down"))
    _data(_record(packages, results, REQ, "fail", "--negative-control"))
    name = _load(results)["results"][0]["evidence"][0]["path"]
    evidence = [{"path": name, "sha256": _sha(b"budget locked\n")}]
    by_hand = {
        "schema_version": 1,
        "packages_sha256": read_packages(packages).sha256,
        "results": [
            _result(
                PKG,
                REQ,
                "pass",
                evidence,
                expected="Saving locks the budget",
                actual="Locked",
                errors=["trace 1", "trace 2"],
                open_decisions=["Confirm the lock"],
                deployed=[{"component": component, "sha256": digest}],
            ),
            _result(PKG, OTHER_REQ, "blocked", errors=["org down"]),
            _result(PKG, REQ, "fail", negative_control=True),
            *(
                _result(pid, rid, "not_tested")
                for pid, rids in PACKAGES.items()
                for rid in rids
                if pid != PKG
            ),
        ],
    }
    hand_file = results.parent / "by-hand.json"
    hand_file.write_text(json.dumps(by_hand), encoding="utf-8")

    jsonschema.Draft202012Validator(_load(SCHEMA)).validate(_load(results))
    assert _load(results)["results"][0] == by_hand["results"][0]
    assert _report(packages, results) == _report(packages, hand_file)


@pytest.mark.parametrize(
    ("change", "match"),
    [
        ({"packages_sha256": "0" * 64}, "another packages output"),
        ({"results": [{"package": 1}]}, "results[0]"),
    ],
)
def test_record_refuses_a_file_it_cannot_trust(packages, results, change, match):
    results.write_text(json.dumps({**_load(results), **change}), encoding="utf-8")
    before = results.read_bytes()

    assert match in _refused(_record(packages, results, REQ, "blocked"))
    assert results.read_bytes() == before


def test_record_refuses_a_deployed_hash_the_format_refuses(packages, results):
    before = results.read_bytes()

    error = _refused(_record(packages, results, REQ, "blocked", "--deployed", "form:x", "nope"))

    assert "sha256" in error
    assert results.read_bytes() == before


def test_human_output_says_what_was_started_and_replaced(packages, tmp_path):
    path = tmp_path / "results.json"

    def human(*args: str | Path) -> str:
        res = CliRunner().invoke(cli, ["inventory", "results", *map(str, args)])
        assert res.exit_code == 0, res.output
        return res.output

    assert str(path) in human("init", packages, "--out", path)
    output = human(
        "record", packages, "--results", path, "--requirement", REQ, "--outcome", "blocked"
    )
    assert REQ in output and "blocked" in output
    assert "replaced" in output and "not_tested" in output
