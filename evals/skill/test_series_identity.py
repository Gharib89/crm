"""Runs are matched by the model that answered and the effort, not by alias (#1425, ADR 0028)."""

# pyright: basic

import dataclasses
import json

import pytest

from evals.skill.regression import detect_regression, find_baseline
from evals.skill.report import build_matrix, build_report, collect_reportable
from evals.skill.results import (
    RESULTS_ROOT,
    TrialRecord,
    aggregate_task,
    iter_run_records,
    load_trials,
    write_results,
)

_AUGUST = "20260804T093635Z-5183"

_TRIAL = TrialRecord(
    "t1",
    leg="skill",
    trial=0,
    passed=True,
    reason="ok",
    capped=False,
    model="sonnet",
    actual_model="claude-sonnet-5-6",
    effort="medium",
)


def _write(root, run_id, *, last=None, **identity):
    """A full paired k=3 run on one task; ``last`` overrides its final trial's identity."""
    base = dataclasses.replace(_TRIAL, **identity)
    trials = [
        dataclasses.replace(base, leg=leg, trial=i) for leg in ("skill", "bare") for i in range(3)
    ]
    if last:
        trials[-1] = dataclasses.replace(trials[-1], **last)
    meta = {
        "model": "sonnet",
        "target": "cloud",
        "k": 3,
        "preset": "full",
        "paired": True,
        "subset": False,
        "sandbox": True,
    }
    run_dir = write_results(
        root, run_id=run_id, meta=meta, trials=trials, aggregates=[aggregate_task("t1", trials)]
    )
    return json.loads((run_dir / "run.json").read_text(encoding="utf-8"))


def _baseline(root, model="claude-sonnet-5-6", effort="medium"):
    return find_baseline(root, actual_model=model, effort=effort, target="cloud", k=3)


def test_run_record_names_the_one_actual_model_and_effort(tmp_path):
    run = _write(tmp_path, "r1")
    assert run["reportable"] is True
    assert (run["meta"]["model"], run["meta"]["actual_model"], run["meta"]["effort"]) == (
        "sonnet",
        "claude-sonnet-5-6",
        "medium",
    )


@pytest.mark.parametrize(
    "other", [{"actual_model": "claude-sonnet-6"}, {"effort": "high"}], ids=["model", "effort"]
)
def test_same_alias_with_another_model_or_effort_is_another_series(tmp_path, other):
    _write(tmp_path, "r1")
    _write(tmp_path, "r2", **other)
    want = {"actual_model": "claude-sonnet-5-6", "effort": "medium", **other}
    assert _baseline(tmp_path)["run_id"] == "r1"
    assert _baseline(tmp_path, want["actual_model"], want["effort"])["run_id"] == "r2"
    matrix = build_matrix(collect_reportable(tmp_path))
    assert "`r1`" in matrix and "`r2`" in matrix
    assert want["actual_model"] in matrix and want["effort"] in matrix


@pytest.mark.parametrize(
    ("last", "stamped"),
    [
        ({"actual_model": "mixed"}, "mixed"),
        ({"actual_model": "claude-sonnet-6"}, "mixed"),
        ({"actual_model": "unknown"}, "unknown"),
    ],
)
def test_run_without_one_known_model_is_never_reportable(tmp_path, last, stamped):
    run = _write(tmp_path, "r1", last=last)
    assert run["meta"]["actual_model"] == stamped
    assert run["reportable"] is False
    assert _baseline(tmp_path, stamped) is None


def test_run_with_unknown_effort_is_never_reportable(tmp_path):
    assert _write(tmp_path, "r1", effort="unknown")["reportable"] is False


def test_committed_august_run_loads_as_unknown_and_is_no_baseline():
    [august] = [r for r in iter_run_records(RESULTS_ROOT) if r["run_id"] == _AUGUST]
    assert august["reportable"] is True
    trials = load_trials(RESULTS_ROOT / _AUGUST)
    assert len(trials) == 180
    assert {(t.actual_model, t.effort) for t in trials} == {("unknown", "unknown")}
    for model in ("sonnet", "unknown", "None"):
        assert _baseline(RESULTS_ROOT, model, "unknown") is None
    [row] = [ln for ln in build_matrix([august]).splitlines() if _AUGUST in ln]
    assert row.startswith("| unknown | unknown | sonnet | cloud |")


def test_two_unknown_runs_keep_separate_matrix_rows():
    [august] = [r for r in iter_run_records(RESULTS_ROOT) if r["run_id"] == _AUGUST]
    matrix = build_matrix([august, {**august, "run_id": "20260805T000000Z-ffff"}])
    assert _AUGUST in matrix and "20260805T000000Z-ffff" in matrix


def test_committed_matrix_matches_the_committed_records():
    committed = (RESULTS_ROOT / "matrix.md").read_text(encoding="utf-8")
    assert committed == build_matrix(collect_reportable(RESULTS_ROOT))


def test_report_counts_capped_trials_by_leg_and_cap():
    def capped(leg, trial, cap):
        return dataclasses.replace(_TRIAL, leg=leg, trial=trial, passed=False, capped=True, cap=cap)

    trials = [
        capped("skill", 0, "turns"),
        capped("skill", 1, "turns"),
        dataclasses.replace(_TRIAL, trial=2),
        capped("bare", 0, "wall-clock"),
        capped("bare", 1, None),
        dataclasses.replace(_TRIAL, leg="bare", trial=2),
    ]
    aggregates = [aggregate_task("t1", trials)]
    md = build_report(
        run_id="r1",
        meta={"model": "sonnet", "actual_model": "claude-sonnet-5-6", "effort": "medium"},
        aggregates=aggregates,
        trials=trials,
        regression=detect_regression(aggregates, None, k=3),
    )
    assert "| skill | 2 | 0 |" in md
    assert "| bare | 0 | 2 |" in md
    assert "**actual_model**: claude-sonnet-5-6" in md
    assert "**effort**: medium" in md
