"""The judge, the reviewer and both front doors pin and record model and effort (#1425)."""

# pyright: basic

import json
import shlex
import sys

import pytest

from evals.skill import isolation, llm_cmd, paired, review, sandbox
from evals.skill.__main__ import FrontDoorError, build_agent_cmd
from evals.skill.judge import DEFAULT_JUDGE_CMD, make_judge, resolve_judge_cmd
from evals.skill.record import TaskRunRecord, load_records, write_record
from evals.skill.results import TrialRecord, append_trials, load_trials, stamp_run_start
from evals.skill.review import DEFAULT_REVIEW_CMD, resolve_review_cmd

_JUDGMENT = json.dumps(
    {
        "clarification_quality": {"score": 4, "note": "a"},
        "elegance": {"score": 5, "note": "b"},
    }
)
_REVIEW = json.dumps(
    {
        "axes": {
            a: {"grade": "good", "note": ""}
            for a in ("goal_reached", "command_economy", "skill_adherence")
        },
        "skill_lift": "helped",
        "skill_fix": "none",
    }
)


def _stream(reply, model="claude-opus-5-6"):
    """What ``claude -p --output-format stream-json --verbose`` prints, trimmed."""
    return "\n".join(
        json.dumps(e)
        for e in (
            {"type": "system", "subtype": "init", "model": model},
            {"type": "assistant", "parent_tool_use_id": None, "message": {"model": model}},
            {
                "type": "result",
                "subtype": "success",
                "is_error": False,
                "result": reply,
                "modelUsage": {"claude-haiku-5-5": {}, model: {}},
            },
        )
    )


@pytest.fixture(autouse=True)
def _no_operator_commands(monkeypatch):
    for var in ("CRM_EVAL_JUDGE_CMD", "CRM_EVAL_REVIEW_CMD"):
        monkeypatch.delenv(var, raising=False)


def _printing(text, tmp_path, *flags):
    """A command that prints ``text``, whatever it is asked."""
    out = tmp_path / "reply.txt"
    out.write_text(text, encoding="utf-8")
    code = f"import sys;sys.stdout.write(open({str(out)!r},encoding='utf-8').read())"
    return shlex.join([sys.executable, "-c", code, *flags])


@pytest.mark.parametrize("cmd", [DEFAULT_JUDGE_CMD, DEFAULT_REVIEW_CMD])
def test_evaluator_defaults_pin_effort_and_ask_for_the_stream(cmd):
    assert cmd == ("claude -p --model opus --effort medium --output-format stream-json --verbose")


def test_judge_records_requested_actual_and_effort(tmp_path):
    cmd = _printing(_stream(_JUDGMENT), tmp_path, "--model", "opus", "--effort", "high")
    verdict = make_judge(cmd)("p", "t")
    assert verdict["scores"]["elegance"]["score"] == 5
    assert (verdict["model"], verdict["actual_model"], verdict["effort"]) == (
        "opus",
        "claude-opus-5-6",
        "high",
    )


def test_plain_text_judge_still_parses_with_unknown_model(tmp_path):
    verdict = make_judge(_printing(f"Here:\n{_JUDGMENT}\n", tmp_path))("p", "t")
    assert verdict["scores"]["elegance"]["score"] == 5
    assert (verdict["actual_model"], verdict["effort"]) == ("unknown", "unknown")


def _review(tmp_path, cmd):
    run_dir = tmp_path / "run"
    write_record(
        run_dir,
        TaskRunRecord(
            task_id="t1",
            prompt="p",
            raw_trace="",
            commands=[],
            metrics={},
            correctness_verdict={"status": "pass"},
            skill_sha="s",
            model="sonnet",
            actual_model="claude-sonnet-5-6",
            effort="medium",
        ),
    )
    assert review.run_review_cmd(run_dir=run_dir, review_cmd=cmd, skill_reader=lambda p: "S") == 0
    return load_records(run_dir)[0]


def test_reviewed_record_names_agent_and_reviewer(tmp_path):
    cmd = _printing(_stream(_REVIEW), tmp_path, "--model", "opus", "--effort", "medium")
    rec = _review(tmp_path, cmd)
    assert (rec.model, rec.actual_model, rec.effort) == ("sonnet", "claude-sonnet-5-6", "medium")
    assert rec.efficacy_review["skill_lift"] == "helped"
    assert rec.efficacy_review["reviewer"] == {
        "model": "opus",
        "actual_model": "claude-opus-5-6",
        "effort": "medium",
    }


def test_plain_text_reviewer_still_parses_with_unknown_model(tmp_path):
    rec = _review(tmp_path, _printing(_REVIEW, tmp_path))
    assert rec.efficacy_review["skill_lift"] == "helped"
    assert rec.efficacy_review["reviewer"]["actual_model"] == "unknown"


def test_unparsed_review_keeps_the_reply_and_the_reviewer(tmp_path):
    rec = _review(tmp_path, _printing(_stream("no verdict here"), tmp_path))
    assert rec.efficacy_review["unparsed"] is True
    assert rec.efficacy_review["raw_excerpt"] == "no verdict here"
    assert rec.efficacy_review["reviewer"]["actual_model"] == "claude-opus-5-6"


def test_no_command_inherits_the_operators_effort(monkeypatch):
    """The agent gets the isolation's env; judge and reviewer both go through run_llm_cmd."""
    monkeypatch.setenv("CLAUDE_CODE_EFFORT_LEVEL", "max")
    iso = isolation.provision_isolation(install_skill=False)
    iso.cleanup()
    assert "CLAUDE_CODE_EFFORT_LEVEL" not in iso.env
    show = [sys.executable, "-c", "import os;print('CLAUDE_CODE_EFFORT_LEVEL' in os.environ)"]
    assert review.run_reviewer("p", show).strip() == "False"
    from evals.skill.judge import run_judge

    assert run_judge("p", show).strip() == "False"


def test_failed_stream_command_reports_the_final_error(tmp_path):
    failed = json.dumps(
        {"type": "result", "subtype": "success", "is_error": True, "result": "usage limit"}
    )
    code = f'print(\'{{"type": "system"}}\');print({failed!r});raise SystemExit(1)'
    with pytest.raises(RuntimeError, match="exited 1: success; usage limit"):
        llm_cmd.run_llm_cmd(
            [sys.executable, "-c", code],
            "p",
            role="judge",
            timeout_s=60,
            error=RuntimeError,
            hint="",
        )


def test_front_door_effort_default_override_and_custom_command():
    assert "--effort medium" in build_agent_cmd(None, None)
    assert "--effort high" in build_agent_cmd(None, None, "high")
    with pytest.raises(FrontDoorError, match="--effort"):
        build_agent_cmd("my-agent", None, "high")


def test_custom_evaluator_commands_still_override():
    assert resolve_judge_cmd("my-judge -x") == ["my-judge", "-x"]
    assert resolve_review_cmd("my-reviewer") == ["my-reviewer"]


_RUN_ID = "20261223T000000Z-abcd"


@pytest.fixture
def resume(tmp_path, monkeypatch):
    """Drive ``paired.main --resume`` offline on a two-task run with task ``a`` complete."""
    files = []
    for name in ("a", "b"):
        f = tmp_path / f"{name}.md"
        f.write_text(
            f"---\nid: {name}\ndomain: records\ntarget: either\nend_state:\n"
            "  query: [query]\n  expect:\n    count: 1\ncleanup: []\n---\nDo it.\n",
            encoding="utf-8",
        )
        files.append(f)
    monkeypatch.setenv("D365_E2E", "1")
    monkeypatch.setattr(paired, "resolve_tasks", lambda *a, **k: files)
    monkeypatch.setattr(paired.target_mod, "resolve_profile_name", lambda: "p")
    monkeypatch.setattr(paired.target_mod, "resolve_host", lambda name: "org.example")
    monkeypatch.setattr(paired.target_mod, "active_target", lambda: "cloud")
    monkeypatch.setattr(paired, "build_session_crm", lambda *a: "crm")
    monkeypatch.setattr(paired, "build_reset_org", lambda *a: lambda: None)

    def go(*, prior=None, observed="claude-sonnet-5-6", ran=None, flags=(), stamp=None):
        row = {"model": "sonnet", "actual_model": "claude-sonnet-5-6", "effort": "medium"}
        meta = {
            "model": "sonnet",
            "effort": "medium",
            "target": "cloud",
            "k": 1,
            "preset": "smoke",
            "paired": False,
            "subset": False,
            "sandbox": "--no-sandbox" not in flags,
            "tasks": ["a", "b"],
            **(stamp or {}),
        }
        meta = {k: v for k, v in meta.items() if v is not None}
        run_dir = stamp_run_start(tmp_path / "results", run_id=_RUN_ID, meta=meta)

        def trial(task, **identity):
            return TrialRecord(
                task, leg="skill", trial=0, passed=True, reason="", capped=False, **identity
            )

        append_trials(run_dir, [trial("a", **{**row, **(prior or {})})])
        before = (run_dir / "trials.jsonl").read_bytes()
        out = _stream("VERDICT org=200 web=SEALED", observed)
        monkeypatch.setattr(paired, "probe_enforcement", lambda host, **k: (True, True, out))
        monkeypatch.setattr(paired, "probe_agent", lambda **k: out)
        monkeypatch.setattr(
            paired, "run_pair", lambda f, **k: [trial(f.stem, **{**row, **(ran or {})})]
        )
        argv = [
            "--resume",
            _RUN_ID,
            "--preset",
            "smoke",
            "--results-dir",
            str(tmp_path / "results"),
        ]
        try:
            code, error = paired.main([*argv, *flags]), None
        except paired.RunError as exc:
            code, error = None, str(exc)
        unchanged = (run_dir / "trials.jsonl").read_bytes() == before
        return code, error, unchanged, [t.task_id for t in load_trials(run_dir)]

    return go


def test_resume_on_the_same_model_and_effort_completes_the_run(resume):
    assert resume() == (0, None, False, ["a", "b"])


@pytest.mark.parametrize("flags", [(), ("--no-sandbox",)], ids=["sandbox", "no-sandbox"])
def test_resume_refuses_an_alias_that_moved(resume, flags):
    _, error, unchanged, _ = resume(observed="claude-sonnet-6", flags=flags)
    assert "claude-sonnet-5-6" in error and "claude-sonnet-6" in error
    assert "start a new run" in error
    assert unchanged


def test_resume_refuses_when_the_completed_model_is_unknown(resume):
    _, error, unchanged, _ = resume(prior={"actual_model": "unknown"})
    assert "unknown" in error and "claude-sonnet-5-6" in error
    assert "start a new run" in error
    assert unchanged


def test_resume_refuses_when_the_current_model_cannot_be_read(resume):
    _, error, unchanged, _ = resume(observed="<synthetic>")
    assert "unknown" in error and "claude-sonnet-5-6" in error
    assert unchanged


def test_resume_refuses_another_effort(resume):
    _, error, unchanged, _ = resume(flags=("--effort", "high"))
    assert "medium" in error and "high" in error
    assert unchanged


@pytest.mark.parametrize(
    "old", [{"stamp": {"effort": "unknown"}}, {"prior": {"effort": "unknown"}}]
)
def test_resume_refuses_an_unknown_effort(resume, old):
    _, error, unchanged, _ = resume(**old)
    assert "unknown" in error and "medium" in error
    assert unchanged


def test_resume_never_saves_rows_from_a_model_that_moved_after_the_probe(resume):
    _, error, unchanged, _ = resume(ran={"actual_model": "claude-sonnet-6"})
    assert "claude-sonnet-5-6" in error and "claude-sonnet-6" in error
    assert unchanged


def test_resume_never_saves_rows_whose_model_cannot_be_read(resume):
    _, error, unchanged, _ = resume(ran={"actual_model": "unknown"})
    assert "claude-sonnet-5-6" in error and "unknown" in error and "resume it again" in error
    assert unchanged


def test_resume_of_a_run_without_a_recorded_effort_says_to_start_anew(resume):
    _, error, _, _ = resume(stamp={"effort": None})
    assert "'unknown'" in error and "start a new run" in error


def test_probe_agent_runs_the_requested_model_and_effort_and_streams():
    argv = sandbox.probe_argv("say hi", model="sonnet", effort="high")
    assert argv[argv.index("--model") + 1] == "sonnet"
    assert argv[argv.index("--effort") + 1] == "high"
    assert argv[argv.index("--output-format") + 1] == "stream-json" and "--verbose" in argv
