#!/usr/bin/env bash
# Ship library: the runtime map's script half. Sourced by ../_lib.sh, never run.
#
# The agent runtime is the coding-agent program a run executes in: Claude Code
# or Codex. Every value a script needs that differs between them is answered
# here, and no other file under ship's scripts reads a runtime's environment
# variable or names a runtime's own skill or config folder. The prose half, ../../reference/runtime-map.md, lists each role with both
# runtimes' values; a role added here gets its row there.

# Every runtime the map has a column for.
SHIP_RUNTIMES='claude-code codex'

# ship_runtime: prints `claude-code` or `codex`, read from the markers each
# runtime sets in the shell it runs a command in: Claude Code's `CLAUDECODE`, or
# `CLAUDE_CODE_REMOTE=true` in its cloud sandbox; Codex's `CODEX_THREAD_ID` or
# `CODEX_CI` (both measured as set under Codex 0.173.0, even with the parent
# environment stripped). When neither runtime's markers are set, or both
# are (one runtime started inside the other), prints the detail of preflight's
# `runtime unknown` reason, naming what it looked for, and returns 1: a wrong
# default would apply the wrong runtime's rules.
ship_runtime() {
  local cc=false cx=false
  { [ -n "${CLAUDECODE:-}" ] || [ "${CLAUDE_CODE_REMOTE:-}" = true ]; } && cc=true
  { [ -n "${CODEX_THREAD_ID:-}" ] || [ -n "${CODEX_CI:-}" ]; } && cx=true
  case $cc$cx in
    truefalse) echo claude-code; return 0 ;;
    falsetrue) echo codex; return 0 ;;
    truetrue) printf "both runtimes' markers are set" ;;
    *) printf "no runtime's marker is set" ;;
  esac
  printf '; looked for CLAUDECODE or CLAUDE_CODE_REMOTE=true (Claude Code), CODEX_THREAD_ID or CODEX_CI (Codex)\n'
  return 1
}

# ship_project_root: the root of the checkout the caller runs in, from git on
# every runtime. Codex sets no project-dir variable (measured), and
# Claude Code's names the main checkout even from inside a worktree, where a
# run is governed by its own branch's files.
ship_project_root() { git rev-parse --show-toplevel 2>/dev/null; }

# ship_cloud_sandbox: true inside a cloud sandbox, which Claude Code on the web
# marks with CLAUDE_CODE_REMOTE=true. Ship runs Codex only locally, so no
# Codex marker counts; `CODEX_CI` is set even locally. Read without
# ship_runtime, so a sandbox is told apart even where the runtime is not.
ship_cloud_sandbox() { [ "${CLAUDE_CODE_REMOTE:-}" = true ]; }
# Claude Code's shell tool, as its allow rules (`Bash(<command>:*)`) and its
# hook matcher name it; Codex has neither.
# shellcheck disable=SC2034  # read by lib/skills.sh
SHIP_SHELL_TOOL=Bash
# The marker as a stop reason names it.
# shellcheck disable=SC2034  # read by ship_merge_handoff
SHIP_CLOUD_SANDBOX_MARKER='CLAUDE_CODE_REMOTE=true'

# ship_runtime_merges: false only on a run known to be Codex, which stops at the
# merge gate and hands the merge to a human or a Claude Code session (#1510). A
# run whose runtime is unknown is not refused here: preflight already stopped it,
# and CI runs the merge tests with no marker set.
ship_runtime_merges() { [ "$(_ship_by_runtime '' yes no)" != no ]; }

# ship_sandbox_mode [<runtime>]: the sandbox mode a run on <runtime> (default:
# this run's) needs, named in preflight's stop when its git-directory write or
# host call fails; empty for a runtime with no sandbox to set. Codex's
# `workspace-write` sandbox alone leaves both git directories read-only and `gh`
# with no network (measured, #1510), so a commit and every host call fail there.
ship_sandbox_mode() {
  _ship_by_runtime "${1:-}" '' \
    "run Codex in auto-review mode: the workspace-write sandbox, each approval request judged by Codex's automatic reviewer"
}

# ship_record_root_fix <folder>: how a run on this runtime makes <folder>, the
# parent of every repo's record root, writable, named in preflight's `record
# root not writable` stop; empty for a runtime with no sandbox to set. Codex
# drops XDG_STATE_HOME and leaves ~/.local/state read-only outside its writable
# roots, and keeps a listed root read-only until it exists (measured, #1553).
ship_record_root_fix() {
  _ship_by_runtime '' '' \
    "add \"$1\" to sandbox_workspace_write.writable_roots in .codex/config.toml (setup-skills writes it), create that folder outside the sandbox, and trust the project (Codex reads .codex/config.toml only in a trusted project)"
}

# _ship_by_runtime <runtime> <claude-code value> <codex value>: prints the
# value for <runtime>, this run's when <runtime> is empty, and returns 1 for a
# runtime the map has no column for or a run whose runtime is unknown.
_ship_by_runtime() {
  local rt=$1
  [ -n "$rt" ] || rt=$(ship_runtime) || return 1
  case $rt in
    claude-code) echo "$2" ;;
    codex) echo "$3" ;;
    *) return 1 ;;
  esac
}

# ship_skill_dir [<runtime>]: the folder, relative to a project root or to the
# home directory, that <runtime> (default: this run's) loads skills from: the
# project's derived copies, and a user's personal skills under $HOME.
ship_skill_dir() { _ship_by_runtime "${1:-}" .claude/skills .agents/skills; }

# ship_skill_dirs: every runtime's skill folder, one per line. A file under one
# in a project is an installed copy of a skill (derived from `skills/<name>/` or
# vendored), never a source, whichever runtime this run is.
ship_skill_dirs() {
  local rt
  for rt in $SHIP_RUNTIMES; do ship_skill_dir "$rt"; done
}

# ship_skill_copy_dir <path>: prints the skill folder of ship_skill_dirs that
# the repo-relative <path> sits under, and returns 1 for a path under none.
ship_skill_copy_dir() {
  local d
  while IFS= read -r d; do
    case $1 in "$d"/*) echo "$d"; return 0 ;; esac
  done < <(ship_skill_dirs)
  return 1
}

# ship_worktree_dir: the folder, relative to the main checkout, that holds the
# worktrees isolate makes. It sits in Claude Code's config folder because
# `EnterWorktree` enters a worktree there with no permission prompt (measured,
# Claude Code 2.1.296); Codex has no worktree tool, so both runtimes share it
# and a worktree made under either is found by the other.
ship_worktree_dir() { echo .claude/worktrees; }

# ship_skills_link_step: the shell step the skills CLI install line starts with,
# the same under either runtime. It links the Codex skill folder to Claude
# Code's, since without the link the CLI writes a second, untracked copy into
# the Codex folder and leaves the tracked tree stale (measured, skills 1.8.1);
# it fails where the Codex folder is a real folder. setup-skills prints the
# same text.
ship_skills_link_step() {
  echo 'mkdir -p .claude/skills .agents && { [ -e .agents/skills ] || ln -s ../.claude/skills .agents/skills; } && [ "$(readlink .agents/skills)" = ../.claude/skills ]'
}

# ship_project_config_dir [<runtime>]: the folder, relative to a project root,
# holding <runtime>'s project settings.
ship_project_config_dir() { _ship_by_runtime "${1:-}" .claude .codex; }

# ship_user_config_dir [<runtime>]: the absolute folder holding <runtime>'s user
# settings, each runtime's override variable first, /nonexistent standing in for
# an unset HOME so a read finds nothing rather than the filesystem root.
ship_user_config_dir() {
  _ship_by_runtime "${1:-}" "${CLAUDE_CONFIG_DIR:-${HOME:-/nonexistent}/.claude}" \
    "${CODEX_HOME:-${HOME:-/nonexistent}/.codex}"
}

# ship_guard_home [<runtime>]: the detail of preflight's `guard not live`
# reason: where <runtime> (default: this run's) wires the merge-form guard, and
# the step that makes it fire. Codex skips an untrusted project hook without a
# warning, a new or changed hook starting untrusted (measured: Codex 0.173.0's
# "Hooks need review" prompt and its `/hooks` view), and keys its trust by the
# hook file's absolute path (read from its config's hooks.state), so a new
# checkout path starts untrusted too (inferred).
ship_guard_home() {
  _ship_by_runtime "${1:-}" \
    "the merge-form guard did not refuse the canary; it is the PreToolUse hook in ship-run's SKILL.md frontmatter, which fires only while the skill is loaded through the skill loader and finds hooks/merge-form-guard.sh in the project copy" \
    "the merge-form guard did not refuse the canary; it is the PreToolUse hook in this checkout's .codex/hooks.json running .agents/skills/ship-run/hooks/merge-form-guard.sh: add it there if missing, then trust it with Codex's /hooks (a new or changed hook, and a checkout at a new path, starts untrusted and is skipped without a warning)"
}
