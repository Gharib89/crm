"""What the eval's three model commands (agent, judge, reviewer) share: identity and effort.

The runner's optional ``--analyze`` command is not one of them: no paired run uses it, so its
model and effort are neither pinned nor recorded.

All three are operator-overridable command lines whose requested model and effort are read
off the argv; the two evaluators also share one stdin-prompt subprocess call.

Both evaluators feed a composed prompt to an operator-configured command (``claude -p`` by
default) and read its stdout. They share one failure contract, so it lives here once.

The evaluator defaults ask for ``stream-json``, because plain text carries no model and
``--output-format json`` only a ``modelUsage`` map that mixes in Claude Code's background
Haiku call. :func:`parse_reply` reads the reply and the model back out of the stream.
"""

from __future__ import annotations

import os
import subprocess

from evals.skill import trace

EFFORT_LEVELS = ("low", "medium", "high", "xhigh", "max")
"""What ``claude --effort`` accepts."""

DEFAULT_EFFORT = "medium"
"""The effort every default command passes, so a changed CLI default cannot move a series."""

EFFORT_ENV = "CLAUDE_CODE_EFFORT_LEVEL"
"""Outranks ``--effort``, so it is removed from all three commands' environment: inherited, it
would make the recorded effort a lie."""

EVALUATOR_FLAGS = f"--effort {DEFAULT_EFFORT} --output-format stream-json --verbose"
"""The flags both evaluator defaults carry after their ``--model``."""


def _flag_value(cmd: list[str], flag: str) -> str | None:
    """The value ``cmd`` gives ``flag`` (``--flag v`` or ``--flag=v``; the last one wins)."""
    value = None
    for i, tok in enumerate(cmd):
        if tok == flag and i + 1 < len(cmd):
            value = cmd[i + 1]
        elif tok.startswith(f"{flag}="):
            value = tok.partition("=")[2]
    return value


def requested_identity(cmd: list[str]) -> dict[str, str]:
    """The ``model`` and ``effort`` ``cmd`` asks for, as every record names them.

    A command with no ``--model`` is named by its argv[0]; one with no ``--effort`` ran at an
    effort nobody recorded, so that is unknown.
    """
    return {
        "model": _flag_value(cmd, "--model") or cmd[0],
        "effort": _flag_value(cmd, "--effort") or trace.UNKNOWN,
    }


def parse_reply(stdout: str) -> tuple[str, str]:
    """``(reply text, actual model)`` from an evaluator's stdout.

    A custom command may print plain text: with no ``result`` event the whole output is the
    reply and the model is unknown.
    """
    results = [e for e in trace.iter_events(stdout) if e.get("type") == "result"]
    if not results:
        return stdout, trace.UNKNOWN
    return str(results[-1].get("result") or ""), trace.parse_model(stdout)


def run_llm_cmd[E: Exception](
    cmd: list[str],
    prompt: str,
    *,
    role: str,
    timeout_s: int,
    error: type[E],
    hint: str,
) -> str:
    """Feed ``prompt`` to ``cmd`` on stdin and return its stdout.

    A missing binary, a non-zero exit or a ``timeout_s`` overrun raises ``error`` naming
    ``role`` (``"judge"``, ``"reviewer"``) and the command; ``hint`` says how to point at a
    different command. ``encoding``/``errors`` are pinned rather than bare ``text=True``: a
    model transcript can carry a stray non-UTF-8 byte, and the locale codec (cp1252 on
    Windows) would crash decoding it (coding-standards §Encoding). The ``timeout`` bounds a
    stalled command so it can never hang an eval run. A failed ``stream-json`` command
    reports its error in the final event, so that is quoted before the raw stream.
    """
    try:
        proc = subprocess.run(
            cmd,
            input=prompt,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=timeout_s,
            env={k: v for k, v in os.environ.items() if k != EFFORT_ENV},
        )
    except FileNotFoundError as exc:
        raise error(f"{role} command not found: {cmd!r} — {hint} ({exc})") from exc
    except subprocess.TimeoutExpired as exc:
        raise error(f"{role} {cmd!r} timed out after {timeout_s}s") from exc
    if proc.returncode != 0:
        detail = (
            proc.stderr or trace.parse_api_error_detail(proc.stdout) or proc.stdout or ""
        ).strip()
        raise error(f"{role} {cmd!r} exited {proc.returncode}: {detail[:500]}")
    return proc.stdout
