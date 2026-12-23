"""A turn-cap hit is a scored outcome, not an API outage (#1425, ADR 0028).

Drives ``run_pair`` through the real ``run_task`` with a stub ``crm`` and an agent command
that replays a recorded transcript, so the cap is detected where production detects it.
"""

# pyright: basic

import json
import os
import shlex

import pytest

from evals.skill import runner, trace
from evals.skill.paired import PairedRunAborted, run_pair

pytestmark = pytest.mark.skipif(os.name == "nt", reason="stub crm is a POSIX shell script")

_STUB_CRM = """#!/bin/sh
if [ "$1" = skill ]; then
  while [ "$1" != --dest ]; do shift; done
  mkdir -p "$2" && touch "$2/SKILL.md"
else
  echo '{"data": []}'
fi
"""


def _assistant(model="claude-sonnet-5-6", parent=None):
    return {
        "type": "assistant",
        "parent_tool_use_id": parent,
        "message": {"model": model, "content": []},
    }


_TURN_CAP = {
    "type": "result",
    "subtype": "error_max_turns",
    "is_error": True,
    "num_turns": 51,
    "terminal_reason": "max_turns",
    "errors": ["Reached maximum number of turns (50)"],
}
"""Recorded from ``claude -p --max-turns`` (Claude Code 2.1.357), trimmed; there is no
``result`` text on this event."""


@pytest.fixture
def replay(tmp_path, monkeypatch):
    crm = tmp_path / "bin" / "crm"
    crm.parent.mkdir()
    crm.write_text(_STUB_CRM, encoding="utf-8")
    crm.chmod(0o755)
    monkeypatch.setattr(runner.target, "seed_target", lambda home, target: "stub")
    task = tmp_path / "t1.md"
    task.write_text(
        "---\nid: t1\ndomain: records\ntarget: either\nend_state:\n"
        "  query: [query, odata, accounts]\n  expect:\n    count: 1\ncleanup: []\n---\nDo it.\n",
        encoding="utf-8",
    )
    runs = []

    def go(events, *, paired=False, agent_flags=""):
        body = tmp_path / "transcript.jsonl"
        body.write_text("\n".join(json.dumps(e) for e in events) + "\n", encoding="utf-8")
        script = tmp_path / "agent.sh"
        script.write_text(f"cat >/dev/null\ncat {shlex.quote(str(body))}\n", encoding="utf-8")
        return run_pair(
            task,
            reset_org=lambda: runs.append(1),
            paired=paired,
            agent_cmd=f"sh {shlex.quote(str(script))} {agent_flags}",
            crm_bin=str(crm),
        )

    go.runs = runs
    return go


def test_turn_cap_scores_one_capped_fail_without_retry(replay):
    [t] = replay([_assistant(), _TURN_CAP])
    assert len(replay.runs) == 1
    assert (t.passed, t.capped, t.cap) == (False, True, "turns")
    assert "turn cap" in t.reason


def test_turn_cap_stays_a_scored_fail_when_the_org_query_fails(replay, tmp_path, capsys):
    crm = tmp_path / "bin" / "crm"
    crm.write_text(_STUB_CRM.replace("echo '{\"data\": []}'", "exit 1"), encoding="utf-8")
    [t] = replay([_assistant(), _TURN_CAP])
    assert (t.passed, t.cap) == (False, "turns")
    assert "org query failed" in capsys.readouterr().err
    with pytest.raises(runner.RunError):
        replay([_assistant(), {"type": "result", "subtype": "success", "is_error": False}])


def test_analyzer_pass_does_not_overwrite_a_capped_diagnostic(replay, tmp_path, monkeypatch):
    replay([_assistant(), _TURN_CAP])
    task = tmp_path / "diag.md"
    task.write_text(
        "---\nid: diag\ndomain: records\ntarget: either\nend_state:\n"
        "  query: [query, odata, accounts]\ncleanup: []\n---\nDo it.\n",
        encoding="utf-8",
    )
    monkeypatch.setattr(runner.analyze, "run_analysis", lambda prompt, cmd: "VERDICT: PASS")
    result = runner.run_task(
        task,
        agent_cmd=f"sh {shlex.quote(str(tmp_path / 'agent.sh'))}",
        crm_bin=str(tmp_path / "bin" / "crm"),
        analyze_pass=True,
    )
    assert (result.passed, result.cap, result.analysis) == (False, "turns", "VERDICT: PASS")


def test_real_api_error_still_retries_then_aborts(replay):
    with pytest.raises(PairedRunAborted):
        replay(
            [
                _assistant(),
                {"type": "result", "subtype": "success", "is_error": True, "result": "529"},
            ]
        )
    assert len(replay.runs) == 3


def test_trial_names_requested_model_actual_model_and_effort(replay):
    [t] = replay(
        [_assistant(), {"type": "result", "subtype": "success", "is_error": False}],
        agent_flags="--model sonnet --effort=high",
    )
    assert (t.model, t.actual_model, t.effort) == ("sonnet", "claude-sonnet-5-6", "high")


def test_custom_agent_command_without_the_flags_records_unknown_effort(replay):
    [t] = replay([{"type": "result", "is_error": False}])
    assert (t.actual_model, t.effort) == ("unknown", "unknown")


def _jsonl(*events):
    return "\n".join(json.dumps(e, ensure_ascii=False) for e in events)


def test_actual_model_ignores_background_subagent_and_placeholder_models():
    raw = _jsonl(
        _assistant(),
        _assistant("claude-haiku-5-5", parent="toolu_1"),
        _assistant("<synthetic>"),
        {"type": "result", "modelUsage": {"claude-haiku-5-5": {}, "claude-sonnet-5-6": {}}},
    )
    assert trace.parse_model(raw) == "claude-sonnet-5-6"


def test_two_main_agent_models_are_mixed():
    assert trace.parse_model(_jsonl(_assistant("a-1"), _assistant("b-2"))) == "mixed"


@pytest.mark.parametrize(
    "raw",
    [
        "plain text\n",
        '{"type": "assistant", "message": "hi"}',
        '{"type": "assistant", "message": [1]}',
        '{"type": "assistant", "message": {"model": 7}}',
    ],
)
def test_no_readable_model_is_unknown(raw):
    assert trace.parse_model(raw) == "unknown"


def test_unicode_line_separator_inside_an_event_does_not_split_it():
    """JSON leaves U+2028 unescaped inside strings, and ``str.splitlines`` breaks on it."""
    assert trace.parse_metrics(
        _jsonl({"type": "result", "result": "a\u2028b", "num_turns": 2})
    ) == {"num_turns": 2}
