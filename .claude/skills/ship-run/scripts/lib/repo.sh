#!/usr/bin/env bash
# Ship library: the branch convention and the checkout, worktree and base-ref
# reads. Sourced by ../_lib.sh, never run.

# preflight greps for on the remote and open-pr checks the branch ends in.
ship_branch() { printf '%s/%s-%s' "$1" "$2" "$3"; }
# ERE for any branch of that shape for issue $1: the one shape isolate adopts a
# host's worktree on and cleanup removes, so a run never adopts what it leaves.
# `<type>` is one of ship_branch_types, which isolate also holds a new branch
# to: another skill's thread for the same issue (super-agent's
# `triage/<slug>-<n>`) is never a run's.
ship_branch_types='feat|fix|docs|refactor|chore|perf|test|build|ci|style|revert'
ship_branch_shape() { printf '^(%s)/.+-%s$' "$ship_branch_types" "$1"; }
# ship_worktree_branches <main checkout>: `<path>\t<branch>` for each worktree
# on a branch in the `git worktree list --porcelain` text on stdin, the main
# checkout left out: it is never a run's worktree. Cleanup and preflight's
# resume admission read worktrees through this one parse.
ship_worktree_branches() {
  awk -v r="$1" '
    /^worktree / { p = substr($0, 10) }
    /^branch refs\/heads\// { if (p != r) print p "\t" substr($0, 19) }'
}

# ship_claim_nonce_file <issue> [<dir>]: where the checkout at <dir> (default .)
# keeps the claim's nonce (manage-issue), its own git dir, so every worktree and
# clone has its own. Fails outside a git checkout.
ship_claim_nonce_file() {
  local g; g=$(git -C "${2:-.}" rev-parse --absolute-git-dir 2>/dev/null) || return 1
  printf '%s/ship-claim-%s' "$g" "$1"
}

# The main checkout, even when run from inside a worktree: --git-common-dir
# points at the primary .git, so a run started in a worktree lands the new one
# in the main checkout's container, not its own.
ship_main_checkout() {
  local common
  common=$(git rev-parse --path-format=absolute --git-common-dir 2>/dev/null) || return 1
  dirname "$common"
}

# ship_record_root: where a run keeps its record,
# ${XDG_STATE_HOME:-$HOME/.local/state}/ship/<repo key>, <repo key> the POSIX
# `cksum` of the physical git common dir path. Keyed on the common dir, the main
# checkout and every worktree of it resolve the same directory and two clones
# get different ones, short of a CRC collision among one user's clones. It sits
# outside every checkout because a session under the runtime's edit guard
# refuses a file edit, or a shell command, that names a `.git` path (measured,
# Claude Code 2.1.296), so the run could not write its own record there; the key is digits
# for the same reason, since digits never spell `git`. A relative
# XDG_STATE_HOME is ignored, as the XDG spec requires, since it would resolve
# under each worktree's own cwd. `cksum` because POSIX requires it, so no
# consumer needs a new tool. A state directory, not a temp one, because a wiped
# temp directory took the record with it in three runs. `run-file`, `cleanup`
# and the grade check in `open-pr` and `update-pr-title` read it. Returns 1
# outside a git checkout and 2 when cksum fails, whose empty key would put every
# repo's records under one root.
ship_record_root() {
  local common key
  common=$(git rev-parse --path-format=absolute --git-common-dir 2>/dev/null) || return 1
  common=$(cd "$common" && pwd -P) || return 1
  key=$(printf '%s' "$common" | cksum 2>/dev/null) || return 2
  key=${key%% *}
  [[ $key =~ ^[0-9]+$ ]] || return 2
  printf '%s/%s' "$(ship_state_dir)" "$key"
}

# ship_state_dir: ${XDG_STATE_HOME:-$HOME/.local/state}/ship, ship's state on
# this machine across every repo: the record roots and audit-ledger's locks.
ship_state_dir() {
  local state=${XDG_STATE_HOME:-}
  [[ $state == /* ]] || state=$HOME/.local/state
  printf '%s/ship' "$state"
}

# ship_run_root [<dir>]: sets `root`, the record root a run's `--scratchpad`
# names, else `ship_record_root`, refusing through ship_tooling when neither
# resolves. It sets the variable in this shell, because a refusal inside a `$( )`
# would exit only the substitution. `run-file` and `ci-wait --save` share it, so
# both find one run's record under the same root.
ship_run_root() {
  if [ -n "${1:-}" ]; then root=${1%/}; return; fi
  root=$(ship_record_root)
  case $? in
    0) ;;
    2) ship_tooling "cksum failed: pass --scratchpad <dir>" ;;
    *) ship_tooling "not inside a git checkout: pass --scratchpad <dir>" ;;
  esac
}

# ship_run_record <flag> <id> [<dir>]: a mechanic's `<flag> <id>` naming a run's
# record: refuses an <id> that is not an issue number or slug, sets `root` as
# ship_run_root does, and refuses when `<root>/ship-<id>/run.md` is missing.
ship_run_record() {
  case $2 in .*|*[!A-Za-z0-9._-]*) ship_tooling "$1 takes the run's issue number or slug, not $2" ;; esac
  ship_run_root "${3:-}"
  [ -f "$root/ship-$2/run.md" ] || ship_tooling "$1: no Run file at $root/ship-$2/run.md: run \`run-file init $2\` first"
}

# Container inside the main checkout: <main>/<ship_worktree_dir>, where the
# runtime's worktree tool enters with no permission prompt; it prompts everywhere
# else, whatever the allow rules say (lib/runtime.sh).
ship_worktree_container() {
  local root; root=$(ship_main_checkout) || return 1
  printf '%s/%s' "$root" "$(ship_worktree_dir)"
}

# ship_worktree_at <worktree> <branch> <sha>: whether the worktree is on the
# branch, at the sha, with nothing uncommitted: the one a Rework run reuses, so
# it never builds on work it cannot see on the PR. A read that fails is a no.
ship_worktree_at() {
  local s
  [ "$(git -C "$1" rev-parse --abbrev-ref HEAD 2>/dev/null)" = "$2" ] \
    && [ "$(git -C "$1" rev-parse HEAD 2>/dev/null)" = "$3" ] \
    && s=$(git -C "$1" status --porcelain 2>/dev/null) && [ -z "$s" ]
}

# The base ref, resolved from origin/HEAD rather than a hardcoded branch (ADO
# defaults vary). Refreshes the symbolic ref where the clone lacks one, which
# asks the origin; `--local` reads the ref as it is, for a check that skips when
# the base is unknown rather than reach a host.
ship_base_ref() {
  local ref
  ref=$(git symbolic-ref -q refs/remotes/origin/HEAD 2>/dev/null) \
    || { [ "${1:-}" != --local ] && git remote set-head origin -a >/dev/null 2>&1 \
         && ref=$(git symbolic-ref -q refs/remotes/origin/HEAD 2>/dev/null); } \
    || return 1
  printf '%s' "${ref#refs/remotes/}"
}

# ship_same_head <a> <b>: whether two shas name one commit, either being a
# prefix of the other: a run records the full sha, and a caller may hold the
# abbreviated one. An empty sha names nothing.
ship_same_head() { # <a> <b>
  [ -n "$1" ] && [ -n "$2" ] || return 1
  case $1 in "$2"*) return 0 ;; esac
  case $2 in "$1"*) return 0 ;; esac
  return 1
}

# The `## Merge admission` record of a Run file (#1204): `run-file gate admit`
# writes one line per admission, `- HH:MM <sha> <clean|human|waiver[ <ruling>]>`,
# and `merge` reads it back for the head it lands.
ship_admission_line() { # <head> <clean|human|waiver> [<ruling>]
  printf -- '- %s %s %s%s\n' "$(date -u +%H:%M)" "$1" "$2" "${3:+ $3}"
}
# ship_admission_kind <run file> <head>: the kind of the last admission recorded
# for <head>, nothing where none is (a fenced example is no record, and a
# waiver with no ruling is none).
ship_admission_kind() { # <run file> <head>
  local line s kind=""
  while IFS= read -r line; do
    [[ $line =~ ^-\ [0-9]{2}:[0-9]{2}\ ([0-9a-f]+)\ ((clean|human)[[:space:]]*|waiver\ [^[:space:]].*)$ ]] || continue
    s=${BASH_REMATCH[1]}
    ship_same_head "$s" "$2" && kind=${BASH_REMATCH[2]%% *} && kind=${kind%%[[:space:]]*}
  done < <(ship_section "Merge admission" "$1" 2>/dev/null)
  printf '%s\n' "$kind"
}
