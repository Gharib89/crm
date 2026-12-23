"""Paired walking skeleton — one do-task, both legs, a real skill-lift number (#890, ADR 0028).

This is the Machine B end-to-end thin slice: take one hand-written do-task, run it
**with-skill** and **bare** against the same live org from an identical starting state,
and emit a lift number (pass-rate delta + Hake normalized gain). It composes the pieces
built around it — :mod:`isolation` (hermetic per-leg env), :mod:`sandbox` (OS-level
outbound-web block), :mod:`runner` (one leg + caps), :mod:`results` (metrics + the
``evals/results/`` layout) — and adds the two things a *pair* needs:

- **org reset between legs** (the attribution keystone): both legs must start from
  identical org state, so the org is reset before each leg — otherwise leg B inherits
  leg A's mutations and the delta is meaningless;
- **inline lift**: the two legs are reduced to a per-task Hake gain in one run, rather
  than the post-hoc review of the earlier single-condition runner.

Only :func:`run_pair` and :func:`agent_argv` are offline-testable (the legs and reset are
injected); the front door builds a session venv, writes the built-in Bash-sandbox settings
into each leg's config dir, and drives a real ``claude -p`` against the live org — the
maintainer's hand-back run. It needs **no root**: the sandbox confines the agent's ``Bash``
to the org host while the model driver keeps normal network (see :mod:`evals.skill.sandbox`).

    D365_E2E=1 D365_E2E_PROFILE=agent-cloud python -m evals.skill.paired
"""

from __future__ import annotations

import argparse
import atexit
import json
import os
import secrets
import shlex
import shutil
import subprocess
import sys
import tempfile
import time
from collections.abc import Callable
from datetime import UTC, datetime
from pathlib import Path

from evals.skill import record as record_mod
from evals.skill import report as report_mod
from evals.skill import target as target_mod
from evals.skill import trace
from evals.skill.judge import DEFAULT_JUDGE_CMD, Judge, make_judge
from evals.skill.llm_cmd import DEFAULT_EFFORT, EFFORT_LEVELS
from evals.skill.presets import DEFAULT_SEED, PRESETS, resolve_tasks
from evals.skill.regression import RegressionReport, detect_regression, find_baseline
from evals.skill.results import (
    RESULTS_ROOT,
    TaskAggregate,
    TrialRecord,
    aggregate_task,
    append_trials,
    complete_task_ids,
    is_reportable,
    load_trials,
    rewrite_trials,
    run_identity,
    stamp_run_start,
    write_results,
)
from evals.skill.runner import RunError, RunResult, cleanup_org, run_task
from evals.skill.sandbox import (
    AAD_LOGIN_HOST,
    probe_agent,
    probe_enforcement,
    sandbox_settings,
)
from evals.skill.set_runner import should_skip
from evals.skill.taskspec import parse_task_file

DEFAULT_MODEL = "sonnet"
ALLOWED_TOOLS = "Bash,Read,Grep,Glob,Skill"
"""Guardrail pinned by ADR 0028: the only tools the agent may use."""
MAX_TURNS = 50
"""Guardrail pinned by ADR 0028: the turn cap."""
_API_ERROR_RETRIES = 2
"""Bounded per-leg retries when the agent *driver* dies on an API error (e.g. 529
Overloaded) before working the task: infrastructure, never task behavior (#943)."""

_ANSI = {"pass": "\033[32m", "fail": "\033[31m", "capped": "\033[31m"}
"""ANSI colors for the progress stream (always emitted: the run log is watched via
tail/tmux, where escapes render; the scoring stdout JSON is untouched)."""
_ANSI_RESET = "\033[0m"


class PairedRunAborted(RunError):
    """A leg exhausted its API-error retries — the run aborts instead of scoring the trial.

    Exhausting the bounded per-leg retries (:data:`_API_ERROR_RETRIES`) means the failure
    is *persistent* infrastructure — a usage-limit window that stays exhausted, an expired
    token, a sustained model-API outage — not task behavior. Recording that trial a fail
    would poison the run (every following trial burns its retries in seconds and false-fails
    the same way), so run_pair raises this instead (#943). The aborting task's trial block is
    never produced, so it stays incomplete and ``--resume`` reruns it from a fresh org reset.

    Carries ``task_id`` / ``leg`` and the best-effort ``cause`` parsed from the transcript;
    the front door (which owns the run id and the original flags) builds the resume hint.
    """

    def __init__(self, task_id: str, leg: str, cause: str | None) -> None:
        self.task_id = task_id
        self.leg = leg
        self.cause = cause
        detail = f": {cause}" if cause else ""
        super().__init__(
            f"agent infrastructure failure persisted through {_API_ERROR_RETRIES} "
            f"retries on task {task_id!r} ({leg} leg){detail}"
        )


def _colored(verdict: str) -> str:
    """The verdict word wrapped in its ANSI color (green pass, red fail/capped)."""
    return f"{_ANSI.get(verdict, '')}{verdict}{_ANSI_RESET}"


def _fmt_duration(seconds: float) -> str:
    """``93.4 → '1m33s'`` — the per-leg wall time shown beside each verdict."""
    m, s = divmod(int(seconds), 60)
    return f"{m}m{s:02d}s" if m else f"{s}s"


WALL_CLOCK_S = 600
"""Per-trial wall-clock cap (seconds): 10 minutes; a cap-hit scores as a fail."""


def agent_argv(
    *,
    model: str = DEFAULT_MODEL,
    effort: str = DEFAULT_EFFORT,
    max_turns: int = MAX_TURNS,
    claude_bin: str = "claude",
) -> list[str]:
    """The headless ``claude -p`` argv with the ADR-0028 guardrails baked in.

    ``claude_bin`` is argv[0] (defaults to ``"claude"`` on ``PATH`` — the rootless run needs
    no PATH gymnastics). ``--allowedTools`` denies the web tools (only Bash/Read/Grep/Glob/
    Skill), ``--max-turns`` is the turn cap, and ``stream-json`` is the trace :mod:`trace`
    parses for the command sequence + metrics. ``--dangerously-skip-permissions`` turns off
    the permission gate but is orthogonal to the Bash sandbox, whose enforcement stays on.
    ``--effort`` is always passed, because it is part of the run's series identity.
    The wall-clock cap is enforced by the runner, not a flag.
    """
    return [
        claude_bin,
        "-p",
        "--dangerously-skip-permissions",
        "--output-format",
        "stream-json",
        "--verbose",
        "--allowedTools",
        ALLOWED_TOOLS,
        "--max-turns",
        str(max_turns),
        "--model",
        model,
        "--effort",
        effort,
    ]


def _transcript_ref(transcripts_dir: Path, task_id: str, leg: str, trial: int, body: str) -> str:
    """Write a leg's transcript to ``transcripts/`` and return the run-dir-relative ref.

    The transcript carries live-org GUIDs, so the record references it by path and it
    stays untracked — never inlined into ``trials.jsonl`` (ADR 0028's explicit-path rule).
    """
    transcripts_dir.mkdir(parents=True, exist_ok=True)
    name = f"{task_id}.{leg}.{trial}.txt"
    (transcripts_dir / name).write_text(body, encoding="utf-8")
    return f"transcripts/{name}"


def gate_tasks(
    task_files: list[Path], active_target: str
) -> tuple[list[Path], list[tuple[Path, str]]]:
    """Split the corpus into ``(runnable, skipped)`` for ``active_target``.

    The set/both runners gate each task before scoring; the paired path must do the
    same or the run *crashes* mid-corpus (``seed_target`` raises on a target mismatch,
    ``run_task`` refuses a diagnostic task) — and paired results are only written at
    the end, so one ungated task destroys every finished trial. Skips are returned
    with their reason so the front door can report them; a skip is not a ``--tasks``/
    ``--sample`` subset and never affects reportability (mirrors the set runner).
    """
    runnable: list[Path] = []
    skipped: list[tuple[Path, str]] = []
    for task_file in task_files:
        spec = parse_task_file(task_file)
        if spec.is_diagnostic:
            skipped.append((task_file, "diagnostic (scored by --analyze, not paired)"))
        elif should_skip(spec.target, active_target):
            skipped.append((task_file, f"pinned target={spec.target!r}, active={active_target!r}"))
        else:
            runnable.append(task_file)
    return runnable, skipped


def run_pair(
    task_file: str | Path,
    *,
    reset_org: Callable[[], None],
    run_one: Callable[..., RunResult] = run_task,
    k: int = 1,
    paired: bool = True,
    transcripts_dir: Path | None = None,
    progress: Callable[[str], None] | None = None,
    judge: Judge | None = None,
    skill: str = "crm",
    **leg_kwargs: object,
) -> list[TrialRecord]:
    """Run ``task_file`` with-skill (and, when ``paired``, bare) k times each, resetting first.

    ``run_one`` (default :func:`runner.run_task`) is injectable so the orchestration is
    testable without a live org; ``reset_org`` is called **before every leg** so both legs
    start from identical, reseeded state (the attribution keystone). ``leg_kwargs`` (agent
    command, crm bin, wall-clock, sandbox wrap) are forwarded verbatim and identically to
    both legs — the treatment differs by exactly the skill install. When ``paired`` is
    ``False`` (the smoke / regression-check presets) the **bare leg is skipped** — a
    single-condition, with-skill-only run that has no lift to measure. ``progress`` (if
    given) is called with a human line as each leg starts/resolves — the front door routes
    it to stderr so a long run (up to ``2·k`` agent trials) shows live movement.

    ``judge`` (if given) is the advisory L2 judge (:mod:`evals.skill.judge`): after each leg
    it scores the transcript on ``(task_prompt, transcript)`` — **blind to the leg**, which
    is never passed — and the verdict lands on that leg's ``TrialRecord.judge``, alongside
    the L1 ``passed`` it never touches. ``skill`` is the task's shipped skill, whose
    invocation the ``invoked`` signal looks for. Returns the flat list of per-leg
    :class:`~evals.skill.results.TrialRecord`s.

    The task's prompt is parsed once, and only when judging, so the non-judge path stays
    free of a file read and the fake-file tests need no real corpus.

    An agent-level API death (e.g. 529 Overloaded) is infrastructure, not task behavior,
    and scoring it a fail poisons the run (#943). The leg is retried from a fresh org reset,
    bounded; when the retries are exhausted and the driver is still dead, that is a
    persistent infrastructure failure, so the run aborts rather than recording a poisoned
    fail (#943). The abort raises before the trial is appended, so the task stays
    incomplete for ``--resume``; callers above this frame have already durably saved every
    completed task block.

    ``invoked`` is True if the skill was loaded, False only when the run *completed* (a
    terminal result event, so non-empty metrics) without loading it, and None when the
    transcript never completed (crash/truncation): "did not invoke" is then unknown, not
    falsely asserted. The advisory L2 judge scores the transcript blind to the leg (only
    prompt and transcript are handed over) and never touches ``passed`` (see
    ``TrialRecord.judge``).
    """
    judge_prompt = parse_task_file(task_file).prompt if judge is not None else ""
    legs = (("skill", True), ("bare", False)) if paired else (("skill", True),)
    trials: list[TrialRecord] = []
    for trial in range(k):
        for leg, install in legs:
            if progress is not None:
                progress(f"trial {trial + 1}/{k} · {leg} leg · resetting org + running agent…")
            leg_started = time.monotonic()
            reset_org()
            result = run_one(task_file, install_skill=install, dry_run=False, **leg_kwargs)
            for _ in range(_API_ERROR_RETRIES):
                if not trace.parse_api_error(result.transcript):
                    break
                if progress is not None:
                    progress(f"trial {trial + 1}/{k} · {leg} leg · agent API error — retrying")
                reset_org()
                result = run_one(task_file, install_skill=install, dry_run=False, **leg_kwargs)
            if trace.parse_api_error(result.transcript):
                raise PairedRunAborted(
                    result.task_id, leg, trace.parse_api_error_detail(result.transcript)
                )
            if progress is not None:
                verdict = "capped" if result.capped else ("pass" if result.passed else "fail")
                elapsed = _fmt_duration(time.monotonic() - leg_started)
                progress(f"trial {trial + 1}/{k} · {leg} leg · {_colored(verdict)} ({elapsed})")
            ref = (
                _transcript_ref(transcripts_dir, result.task_id, leg, trial, result.transcript)
                if transcripts_dir is not None
                else ""
            )
            metrics = trace.parse_metrics(result.transcript)
            if trace.parse_invoked(result.transcript, skill):
                invoked: bool | None = True
            elif metrics:
                invoked = False
            else:
                invoked = None
            verdict = judge(judge_prompt, result.transcript) if judge is not None else None
            trials.append(
                TrialRecord(
                    task_id=result.task_id,
                    leg=leg,
                    trial=trial,
                    passed=bool(result.passed),
                    reason=result.reason,
                    capped=result.capped,
                    metrics=metrics,
                    transcript_ref=ref,
                    invoked=invoked,
                    judge=verdict,
                    cap=result.cap,
                    model=result.model,
                    actual_model=trace.parse_model(result.transcript),
                    effort=result.effort,
                )
            )
    return trials


def _make_run_id() -> str:  # pragma: no cover
    return datetime.now(UTC).strftime("%Y%m%dT%H%M%SZ") + "-" + secrets.token_hex(2)


def build_session_crm(repo_root: Path, workdir: Path) -> str:  # pragma: no cover
    """Build+install the crm wheel into a fresh venv; return its ``crm`` bin path.

    A **non-editable** ``pip install <repo_root>`` builds and installs the wheel (never an
    editable/repo install, per ADR 0028), so the eval exercises crm *as shipped*, isolated
    from the working tree. One venv per session, reused across both legs and all trials.
    """
    venv_dir = workdir / "venv"
    subprocess.run([sys.executable, "-m", "venv", str(venv_dir)], check=True)
    pip = venv_dir / "bin" / "pip"
    subprocess.run([str(pip), "install", "--quiet", str(repo_root)], check=True)
    crm_bin = venv_dir / "bin" / "crm"
    if not crm_bin.exists():
        raise RunError(f"session venv built but crm bin missing at {crm_bin}")
    return str(crm_bin)


def build_reset_org(task_file: str | Path, crm_bin: str) -> Callable[[], None]:  # pragma: no cover
    """A reset hook that returns the org to the task's clean pre-state (delete marker records).

    For the create-verify skeleton, resetting is deleting the task's marked records via its
    declared ``cleanup`` steps, so both legs start with the artifact absent. Seeds a
    throwaway ``CRM_HOME`` (read-only from the real profile) so cleanup runs with creds but
    never touches the real profile store.

    That home holds the target profile's plaintext secret (``seed_target`` writes it) and,
    unlike ``session``, is not removed in ``main()``'s ``finally``, so cleanup is registered
    here to never leave a credential-bearing dir behind, even if the reset closure is never
    called.
    """
    spec = parse_task_file(task_file)
    reset_home = Path(tempfile.mkdtemp(prefix="crm-eval-reset-"))
    atexit.register(shutil.rmtree, reset_home, ignore_errors=True)
    profile = target_mod.seed_target(reset_home, spec.target)
    env = {**os.environ, "CRM_HOME": str(reset_home)}

    def _reset() -> None:
        cleanup_org(spec, env, profile, crm_bin, str(reset_home))

    return _reset


def check_resume_identity(
    run_id: str, completed: list[TrialRecord], *, actual_model: str, effort: str
) -> None:
    """Refuse to continue a run whose completed trials ran on another model or effort.

    The requested model alone cannot show this, because an alias moves on release (#1425).
    A completed or current value that is unknown or mixed is refused too: nothing proves it
    is the same. With no completed trial there is nothing to mix with.
    """
    if not completed:
        return
    now = {"actual_model": actual_model, "effort": effort}
    for key, was in run_identity(completed).items():
        if was != now[key] or was in (trace.UNKNOWN, trace.MIXED):
            retry = now[key] == trace.UNKNOWN and was not in (trace.UNKNOWN, trace.MIXED)
            raise RunError(
                f"--resume {run_id}: {key} mismatch (completed trials ran on {was!r}, this "
                f"resume would run on {now[key]!r}) — "
                + ("resume it again" if retry else "start a new run instead")
            )


def _resume_command(run_id: str, args: argparse.Namespace) -> str:
    """The exact ``--resume`` invocation to continue an aborted run, from its own flags.

    ``--resume`` re-reads the stamped ``run.json`` and refuses any flag that would change
    the series/corpus identity (model, effort, k, preset, subset, sandbox, tasks), so the abort
    hint must replay the flags the run was launched with — only the ones that were actually
    set, to keep the line minimal (#943).
    """
    parts = [
        "D365_E2E=1",
        "python",
        "-m",
        "evals.skill.paired",
        "--resume",
        run_id,
        "--preset",
        args.preset,
        "--model",
        args.model,
        "--effort",
        args.effort,
        "--k",
        str(args.k),
    ]
    if args.tasks:
        parts += ["--tasks", args.tasks]
    if args.sample is not None:
        parts += ["--sample", str(args.sample)]
    if args.seed != DEFAULT_SEED:
        parts += ["--seed", str(args.seed)]
    if args.no_sandbox:
        parts.append("--no-sandbox")
    if args.judge:
        parts.append("--judge")
    if args.judge_cmd:
        parts += ["--judge-cmd", args.judge_cmd]
    if args.results_dir != str(RESULTS_ROOT):
        parts += ["--results-dir", args.results_dir]
    return shlex.join(parts)


def _print_abort(
    abort: PairedRunAborted, run_id: str, args: argparse.Namespace
) -> None:  # pragma: no cover
    """Loud, actionable stderr on a run-level infra abort: cause, run id, resume command."""
    print(
        f"\n[paired] ABORTED — {abort}\n"
        f"[paired]   The per-leg API-error retry budget was exhausted, so this is a "
        f"persistent infrastructure failure (usage-limit window exhausted, auth/token "
        f"expiry, or a sustained model-API outage), NOT a task result. The run was not "
        f"scored and stays never-reportable; every completed task is preserved in the run "
        f"dir.\n"
        f"[paired]   run id: {run_id}\n"
        f"[paired]   resume once the environment recovers:\n"
        f"[paired]     {_resume_command(run_id, args)}",
        file=sys.stderr,
        flush=True,
    )


def main(argv: list[str] | None = None) -> int:  # pragma: no cover
    """Drive a live paired run; exit 0 when every task's with-skill rate is above zero, else 1.

    ``host`` is intentionally NOT persisted into ``meta``: a reportable run commits
    ``run.json`` (and ``report.md``) to a public repo, and the live org host (especially
    on-prem/internal) is sensitive. It stays in the stderr summary and the transcripts,
    which are never committed.

    ``--resume`` requires the same series and corpus config, or the mixed rows would be
    meaningless. ``skill_sha`` is excluded deliberately: resuming across a skill edit is
    legitimate only if the caller accepts the mix, and the stamp records the original.
    An interrupted task reruns from scratch, so its partial rows must not double-count.
    The model an alias resolves to is only observable, so a probe agent's stream is checked
    against the completed trials (:func:`check_resume_identity`) before ``trials.jsonl`` is
    touched, and each later task's trials again before they are saved, since the alias can
    move while the run is going.
    The in-progress ``run.json`` is stamped before the first trial so an interrupted run
    leaves a valid, never-reportable record carrying the meta the resume validates.

    The agent command is built with ``shlex.join`` (not ``" ".join``) because
    ``runner._resolve_agent_cmd`` ``shlex.split``s it back, so the join must be symmetric.
    The judge command is resolved up front so a bad ``--judge-cmd`` fails before any live
    trial.

    The cloud target's OAuth client-credentials flow must reach AAD for its token, whereas
    on-prem NTLM authenticates against the org host itself (no widening). The sandbox
    preflight is fail-closed: ``failIfUnavailable`` only proves the sandbox *binaries*
    exist, not that the proxy *enforces* (a dead proxy gives a false 0%/0% null; a leaky
    one inflates lift; both were seen on WSL2), so the pair is refused unless the org is
    reachable AND a non-org host is blocked (#906).

    An infrastructure abort exits 1 (a run-level failure, like the did-nothing-pass path),
    never 2, which argparse reserves for malformed-invocation errors a caller must not
    confuse with it.

    The regression baseline is looked up BEFORE this run's own result is written, so a
    reportable run can never select itself as its own baseline. It never gates the exit
    code (ADR 0028).
    """
    parser = argparse.ArgumentParser(description="Paired skill-eval run: presets, k, selection.")
    parser.add_argument(
        "--preset",
        choices=sorted(PRESETS),
        default="full",
        help="full (paired, whole corpus), smoke (skill-only, ~8 tasks), "
        "regression-check (skill-only, whole corpus)",
    )
    parser.add_argument(
        "--model", default=DEFAULT_MODEL, help=f"agent model (default {DEFAULT_MODEL})"
    )
    parser.add_argument(
        "--effort",
        choices=EFFORT_LEVELS,
        default=DEFAULT_EFFORT,
        help=f"agent effort, part of the run's series (default {DEFAULT_EFFORT})",
    )
    parser.add_argument(
        "--k", type=int, default=1, help="trials per leg (default 1; a reportable full run is ≥3)"
    )
    parser.add_argument(
        "--tasks",
        default=None,
        metavar="IDS",
        help="comma-separated task ids to run (overrides the preset's corpus slice)",
    )
    parser.add_argument(
        "--sample",
        type=int,
        default=None,
        metavar="N",
        help="run a seeded N-task subset (overrides the preset's corpus slice)",
    )
    parser.add_argument(
        "--seed",
        type=int,
        default=DEFAULT_SEED,
        help=f"seed for --sample and the smoke slice (default {DEFAULT_SEED})",
    )
    parser.add_argument(
        "--results-dir", default=str(RESULTS_ROOT), help="root under which <run-id>/ is written"
    )
    parser.add_argument(
        "--no-sandbox",
        action="store_true",
        help="don't write the sandbox settings (NOT ADR-compliant; for local wiring checks only)",
    )
    parser.add_argument(
        "--judge",
        action="store_true",
        help="run the advisory blind L2 judge per trial (extra model calls; never gates, "
        "never enters lift/regression — recorded on the trial for human reading)",
    )
    parser.add_argument(
        "--judge-cmd",
        default=None,
        metavar="CMD",
        help=f"judge command (default: $CRM_EVAL_JUDGE_CMD, else {DEFAULT_JUDGE_CMD!r})",
    )
    parser.add_argument(
        "--resume",
        default=None,
        metavar="RUN_ID",
        help="continue an interrupted run: tasks already complete in its trials.jsonl are "
        "kept and skipped; a partially-run task reruns whole (flags must match the run's "
        "stamped meta)",
    )
    args = parser.parse_args(argv)
    preset = PRESETS[args.preset]
    only = [t.strip() for t in args.tasks.split(",")] if args.tasks else None
    task_files = resolve_tasks(args.preset, only=only, sample=args.sample, seed=args.seed)

    if os.environ.get("D365_E2E") != "1":
        raise RunError(
            "live paired run requires D365_E2E=1 (live-e2e-style gate); never runs offline"
        )

    repo_root = Path(__file__).resolve().parents[2]
    profile_name = target_mod.resolve_profile_name()
    host = target_mod.resolve_host(profile_name)
    active = target_mod.active_target()
    task_files, gated_out = gate_tasks(task_files, active)
    subset = only is not None or args.sample is not None
    meta: dict[str, object] = {
        "model": args.model,
        "effort": args.effort,
        "target": active,
        "k": args.k,
        "preset": args.preset,
        "paired": preset.paired,
        "subset": subset,
        "sandbox": not args.no_sandbox,
        "tasks": sorted(f.stem for f in task_files),
        "skill_sha": record_mod.skills_stamp(
            (parse_task_file(f).skill for f in task_files), repo_root
        ),
    }

    prior_trials: list[TrialRecord] = []
    done_tasks: set[str] = set()
    if args.resume:
        run_id = args.resume
        run_dir = Path(args.results_dir) / run_id
        stamp_path = run_dir / "run.json"
        if not stamp_path.exists():
            raise RunError(f"--resume {run_id}: no run.json under {run_dir} — not a resumable run")
        stamped = json.loads(stamp_path.read_text(encoding="utf-8")).get("meta", {})
        stamped.setdefault("effort", trace.UNKNOWN)
        for key in (
            "model",
            "effort",
            "target",
            "k",
            "preset",
            "paired",
            "subset",
            "sandbox",
            "tasks",
        ):
            if stamped.get(key) != meta[key]:
                advice = (
                    "start a new run instead"
                    if stamped.get(key) == trace.UNKNOWN
                    else "rerun with the original flags"
                )
                raise RunError(
                    f"--resume {run_id}: {key} mismatch (run was {stamped.get(key)!r}, "
                    f"flags say {meta[key]!r}) — {advice}"
                )
        prior_trials = load_trials(run_dir)
        done_tasks = complete_task_ids(prior_trials, k=args.k, paired=preset.paired)
        prior_trials = [t for t in prior_trials if t.task_id in done_tasks]
    else:
        run_id = _make_run_id()
    print(
        f"[paired] run {run_id}: preset={args.preset} tasks={len(task_files)} model={args.model} "
        f"effort={args.effort} target={active} host={host} k={args.k} paired={preset.paired}"
        + (f" resume(complete={len(done_tasks)})" if args.resume else ""),
        file=sys.stderr,
    )
    for task_file, why in gated_out:
        print(f"[paired] skip {task_file.stem}: {why}", file=sys.stderr)

    session = Path(tempfile.mkdtemp(prefix="crm-eval-session-"))
    try:
        crm_bin = build_session_crm(repo_root, session)
        leg_kwargs: dict[str, object] = {
            "agent_cmd": shlex.join(agent_argv(model=args.model, effort=args.effort)),
            "crm_bin": crm_bin,
            "wall_clock_s": WALL_CLOCK_S,
        }
        run_dir = Path(args.results_dir) / run_id

        def _stderr(msg: str) -> None:
            print(f"[paired] {msg}", file=sys.stderr, flush=True)

        judge = make_judge(args.judge_cmd) if args.judge else None
        if judge is not None:
            _stderr("advisory L2 judge ON (per-trial; never gates, never enters lift stats)")

        def _go() -> list[TrialRecord]:
            trials: list[TrialRecord] = list(prior_trials)
            total = len(task_files)
            per_task = args.k * (2 if preset.paired else 1)
            goal = total * per_task
            for pos, task_file in enumerate(task_files, 1):
                task_id = task_file.stem
                if task_id in done_tasks:
                    _stderr(f"task {pos}/{total} {task_id}: already complete — skipped (resume)")
                    continue
                _stderr(f"task {pos}/{total} {task_id}… [{len(trials)}/{goal} trials done]")
                records = run_pair(
                    task_file,
                    reset_org=build_reset_org(task_file, crm_bin),
                    k=args.k,
                    paired=preset.paired,
                    transcripts_dir=run_dir / "transcripts",
                    progress=_stderr,
                    judge=judge,
                    skill=parse_task_file(task_file).skill,
                    **leg_kwargs,
                )
                if prior_trials:
                    for model in {r.actual_model for r in records}:
                        check_resume_identity(
                            run_id, prior_trials, actual_model=model, effort=args.effort
                        )
                trials.extend(records)
                append_trials(run_dir, records)
                passed = sum(1 for r in records if r.passed)
                color = _ANSI["pass"] if passed == len(records) else _ANSI["fail"]
                _stderr(
                    f"task {pos}/{total} {task_id} done: "
                    f"{color}{passed}/{len(records)} legs passed{_ANSI_RESET} "
                    f"[{len(trials)}/{goal} trials, {len(trials) * 100 // goal}%]"
                )
            return trials

        if args.no_sandbox:
            print("[paired] WARNING: --no-sandbox — outbound web is NOT blocked", file=sys.stderr)
            probe_out = probe_agent(model=args.model, effort=args.effort) if prior_trials else ""
        else:
            leg_kwargs["sandbox_settings"] = sandbox_settings(
                host, auth_hosts=(AAD_LOGIN_HOST,) if active == "cloud" else ()
            )
            _stderr("preflight: verifying sandbox network enforcement (one probe agent)…")
            org_reachable, web_blocked, probe_out = probe_enforcement(
                host, model=args.model, effort=args.effort
            )
            if not (org_reachable and web_blocked):
                raise RunError(
                    f"sandbox preflight failed for {host} "
                    f"(org_reachable={org_reachable}, web_blocked={web_blocked}): the built-in "
                    f"Bash sandbox is not enforcing network isolation, so the pair would "
                    f"measure a false null / inflated lift (#906). Run on a host where the "
                    f"sandbox network proxy is reliable, or pass --no-sandbox for an "
                    f"explicitly-unsandboxed wiring check."
                )
        if args.resume:
            check_resume_identity(
                run_id,
                prior_trials,
                actual_model=trace.parse_model(probe_out),
                effort=args.effort,
            )
            rewrite_trials(run_dir, prior_trials)
        else:
            stamp_run_start(args.results_dir, run_id=run_id, meta=meta)
        try:
            trials = _go()
        except PairedRunAborted as abort:
            _print_abort(abort, run_id, args)
            return 1

        aggregates = [aggregate_task(t, trials) for t in dict.fromkeys(x.task_id for x in trials)]
        identity = run_identity(trials)
        meta.update(identity)
        baseline = find_baseline(args.results_dir, **identity, target=active, k=args.k)
        write_results(
            args.results_dir, run_id=run_id, meta=meta, trials=trials, aggregates=aggregates
        )
        regression = detect_regression(aggregates, baseline, k=args.k)
        _print_summary(run_id, run_dir, aggregates, paired=preset.paired)
        _print_regression(regression)
        if is_reportable(
            preset=args.preset,
            paired=preset.paired,
            k=args.k,
            subset=subset,
            sandbox=not args.no_sandbox,
            **identity,
        ):
            _finalize_reporting(
                repo_root, args.results_dir, run_dir, run_id, meta, aggregates, trials, regression
            )
        return 0 if all(a.pass_skill_rate > 0 for a in aggregates) else 1
    finally:
        shutil.rmtree(session, ignore_errors=True)


def _finalize_reporting(
    repo_root: Path,
    results_dir: str,
    run_dir: Path,
    run_id: str,
    meta: dict[str, object],
    aggregates: list[TaskAggregate],
    trials: list[TrialRecord],
    regression: RegressionReport,
) -> None:  # pragma: no cover
    """Write ``report.md``, (re)derive ``matrix.md``, and force-add the named artifacts.

    Called only for a reportable run. ``matrix.md`` is rebuilt from the committed
    ``run.json`` records (which now include this run's), so it always reflects the newest
    reportable run per series. The commit stages **only** the ADR-0028 named paths — the
    transcripts and ``run.log`` are never staged because they are never named.
    """
    report_md = report_mod.build_report(
        run_id=run_id, meta=meta, aggregates=aggregates, trials=trials, regression=regression
    )
    (run_dir / "report.md").write_text(report_md, encoding="utf-8")

    matrix_path = Path(results_dir) / report_mod.MATRIX_NAME
    matrix_path.write_text(
        report_mod.build_matrix(report_mod.collect_reportable(results_dir)), encoding="utf-8"
    )

    artifacts = [str(p) for p in report_mod.artifact_paths(run_dir)]
    add_named = subprocess.run(["git", "-C", str(repo_root), "add", "-f", *artifacts], check=False)
    add_matrix = subprocess.run(["git", "-C", str(repo_root), "add", str(matrix_path)], check=False)
    if add_named.returncode == 0 and add_matrix.returncode == 0:
        print(
            f"  staged for commit: {', '.join(report_mod.ARTIFACT_NAMES)}, {report_mod.MATRIX_NAME}"
        )
    else:
        print(
            f"  WARNING: git add failed (rc {add_named.returncode}/{add_matrix.returncode}); "
            f"artifacts written to {run_dir} but NOT staged — stage them manually",
            file=sys.stderr,
        )


def _print_summary(
    run_id: str, run_dir: Path, aggregates: list, *, paired: bool
) -> None:  # pragma: no cover
    print(f"\n=== skill-eval {run_id} ===")
    for a in aggregates:
        if paired:
            gain = "N/A" if a.hake_gain is None else f"{a.hake_gain:+.2f}"
            print(
                f"  {a.task_id}: skill {a.pass_skill_rate:.0%} vs bare {a.pass_bare_rate:.0%}  "
                f"→ lift {a.pass_skill_rate - a.pass_bare_rate:+.0%}  Hake gain {gain}"
            )
        else:
            print(f"  {a.task_id}: skill {a.pass_skill_rate:.0%} ({a.passes_skill}/{a.k})")
    print(f"  results: {run_dir}/run.json")


def _print_regression(report: RegressionReport) -> None:  # pragma: no cover
    if report.baseline_run_id is None:
        print("  regression: no reportable baseline for this series yet (advisory)")
        return
    verdict = "⚠ FLAGGED" if report.flagged else "ok"
    drop = report.macro_drop_pp or 0.0
    base = report.baseline_macro or 0.0
    print(
        f"  regression vs {report.baseline_run_id} [{verdict}, advisory]: with-skill macro "
        f"{report.current_macro:.0%} vs baseline {base:.0%} (drop {drop:+.1f} pp)"
    )
    if report.flipped_tasks:
        print(f"    all-pass→all-fail flips: {', '.join(report.flipped_tasks)}")


if __name__ == "__main__":  # pragma: no cover
    sys.exit(main())
