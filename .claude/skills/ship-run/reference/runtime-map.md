# The runtime map: each role in each agent runtime

Ship names what it needs by role, and this file, with its script half
[`scripts/lib/runtime.sh`](../scripts/lib/runtime.sh), translates each role
into the **agent runtime**'s own tool, variable or path, so a role's runtime
names live in one place. Preflight refuses `runtime unknown: <detail>` where
neither runtime's markers are set, or both: a wrong default would apply the
wrong runtime's rules. Every Codex value is labelled **measured** (on Codex
0.173.0), **inferred**, or **not measured**.

## Script roles (answered by `lib/runtime.sh`)

| Role | Helper | Claude Code | Codex |
|---|---|---|---|
| Runtime markers | `ship_runtime` | `CLAUDECODE`, or `CLAUDE_CODE_REMOTE=true` | `CODEX_THREAD_ID` or `CODEX_CI` (measured, set even with the parent environment stripped) |
| Project root | `ship_project_root` | git's top level (`CLAUDE_PROJECT_DIR` names the main checkout even from a worktree) | git's top level; no project-dir variable is set (measured) |
| Cloud-sandbox marker | `ship_cloud_sandbox` | `CLAUDE_CODE_REMOTE=true` | none: Codex runs only locally, and `CODEX_CI` is set locally too (measured) |
| Project skill folder, and the personal one | `ship_skill_dir` | `.claude/skills`, `~/.claude/skills` | `.agents/skills` (measured: Codex does not read `.claude/skills`); `~/.agents/skills`, and `$CODEX_HOME/skills` beside it (measured: `codex debug prompt-input` lists both) |
| Every runtime's skill folder, for derived-copy readers | `ship_skill_dirs`, `ship_skill_copy_dir` | `.claude/skills` and `.agents/skills` | the same on every runtime (inferred: `ship_skill_dirs` reads no runtime marker) |
| Worktree container, under the main checkout | `ship_worktree_dir` | `.claude/worktrees`, where `EnterWorktree` enters with no prompt | `.claude/worktrees` too (measured: Codex's tool list has no worktree tool), so a worktree made under either runtime is found by the other |
| Skills CLI install line's link step | `ship_skills_link_step` | `.agents/skills` linked to `.claude/skills` before the install, for both agents | the same line (measured: without it skills 1.8.1 writes a second, untracked copy into `.agents/skills`) |
| Project config folder | `ship_project_config_dir` | `.claude` | `.codex` (measured: its `hooks.json` is read) |
| Where the merge-form guard is wired, for the canary's `guard not live` detail | `ship_guard_home` | `SKILL.md`'s frontmatter hook, firing while the skill is loaded through the skill loader | `.codex/hooks.json` running `.agents/skills/ship-run/hooks/merge-form-guard.sh`, trusted with `/hooks` (measured: an untrusted hook is skipped without a warning; inferred from the trust keys in Codex's config, which name the hook file's absolute path: a checkout at a new path starts untrusted) |
| Whether `merge` runs, else the `codex-runtime` stop | `ship_runtime_merges` | it runs | refused: the run stops at the merge gate and a human, or a Claude Code session the owner hands the PR to, merges |
| Sandbox mode a run needs, named when preflight's git-directory write or host call fails | `ship_sandbox_mode` | none: nothing is probed | auto-review mode: `workspace-write`, each approval request judged by the automatic reviewer (measured: under `workspace-write` alone both git directories are read-only and `gh` has no network) |
| The record roots' parent folder writable under the sandbox, named in preflight's `record root not writable` | `ship_record_root_fix` | nothing to set: nothing is probed | `.codex/config.toml`'s `[sandbox_workspace_write]` `writable_roots = ["~/.local/state/ship"]`, written by setup-skills (measured on 0.174.0 with `codex exec --trust --sandbox workspace-write` under a scratch `CODEX_HOME`: Codex drops `XDG_STATE_HOME` and leaves `~/.local/state` read-only; the project file is honored once the project is trusted, and ignored with "Untrusted project-local configuration is disabled" before; `~` expands; the entry made `~/.local/state/ship` writable and a sibling under `~/.local/state` stayed read-only; a listed root that does not exist yet stays read-only, so the folder is created first) |
| User config folder | `ship_user_config_dir` | `$CLAUDE_CONFIG_DIR`, else `~/.claude` | `$CODEX_HOME`, else `~/.codex` (inferred: the Codex binary's own default) |

## Prose roles

| Role | Claude Code | Codex |
|---|---|---|
| Dispatch a subagent and collect its result | the `Agent` tool | `spawn_agent`, then `wait_agent` (measured on Codex 0.174.0, `codex debug prompt-input`: `wait` waits on exec cells, not agents); the result comes back through the prompt's Report file |
| Load a composed skill | the `Skill` tool | read its `SKILL.md` at the path the session's skill list gives; there is no skill tool (measured: `codex debug prompt-input`) |
| Enter and leave the run's worktree | `EnterWorktree` with `path` set to the printed path; `ExitWorktree` with `action: "keep"` | none: the session works at the printed path (inferred) |
| The edit guard an isolated session runs under | `EnterWorktree`'s guard, inherited by every subagent: it refuses an Edit or Write to a path in the main checkout, and a Bash command running git it cannot prove targets the worktree | the `workspace-write` sandbox under auto-review; its config, agents and git folders are read-only to children (measured) |
| Show the phases as tasks | `TaskCreate`, `TaskUpdate` | `update_plan` (inferred) |
| Run a shell command | the `Bash` tool, its `timeout` the command's time limit | `exec_command` (measured: `codex debug prompt-input`) |
| Run, then stop, a background command or timer | Bash with `run_in_background`, then `TaskStop` | `exec_command`, which returns a `session_id` while the command runs, polled through `write_stdin` (measured: `codex debug prompt-input`); stopped by writing Ctrl-C through `write_stdin` (inferred) |
| Language server answers | `LSP`, rooted at the session's directory at the first `LSP` call or the first edit of a file it serves, and never moved | none (inferred) |
| Write a file a script reads | the `Write` tool | `apply_patch` (inferred) |
| A subagent's write to a file named `report*.md` | refused ("subagents should return findings as text"); a `<role>-` prefixed name is admitted | not measured |
| A PR the session counts as opened | only when the host's create command is the whole Bash call | not measured |
| The merge-form guard | a `PreToolUse` hook in `SKILL.md`'s frontmatter | a project hook in `.codex/hooks.json` running the same script; a frontmatter hook never fires (measured) |
| Automatic approvals | the auto-mode classifier, which refuses a merge call not in the bare form | auto-review (measured: without it, commit and `gh` fail) |
| A personal skill over the project's copy | the personal copy wins | neither wins: the skill list shows every copy, project and personal, each with its path (measured: `codex debug prompt-input`) |
| Personal instructions a run's standards bind over | `~/.claude/CLAUDE.md`, `~/.claude/rules/` | `~/.codex/AGENTS.md` (inferred) |
| A headless run for a live run | `claude -p` | `codex exec --json --approve-for-me --trust --dangerously-bypass-hook-trust </dev/null` (measured on 0.174.0: a fresh repo's `.codex/hooks.json` fires only with both trust flags, and `--trust` writes the folder into `config.toml`; exit 0 on a completed turn, 1 with `turn.failed`; token usage and no cost, and no budget flag; each auto-review verdict sits in a guardian rollout under `$CODEX_HOME/sessions`) |
