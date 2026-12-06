# Codex files

The two files [setup-skills](../SKILL.md) step 5 writes so a ship run works on Codex. A setup section re-run naming `codex-hook` or `codex-config` runs the matching one. Codex reads both only in a project the owner has trusted, at Codex's trust prompt or with `codex exec --trust`.

## Codex hook

`.codex/hooks.json`, the file that runs ship-run's merge-form guard on Codex shell calls, from [codex-hooks.json](../codex-hooks.json). Show the template's entry in the draft, then write it with `.claude/skills/setup-skills/scripts/codex-hook.sh .`: it creates the file, or merges the guard entry into the repo's own and keeps every other hook, and a rerun leaves the file as it is. Without it a Codex ship run stops at preflight's canary with `guard not live`.

## Codex config

`.codex/config.toml`, from [codex-config.toml](../codex-config.toml): it adds `~/.local/state/ship` to Codex's `sandbox_workspace_write.writable_roots`. That folder holds every repo's record root, the per-repo folder where a run writes its Run file, and Codex's sandbox leaves it read-only otherwise. Show the template in the draft, then write it with `.claude/skills/setup-skills/scripts/codex-config.sh .`, which:

- creates `~/.local/state/ship` first, since Codex keeps a listed root read-only until it exists;
- creates the file, or merges the entry into the repo's own, keeping every other key;
- leaves the file as it is on a rerun;
- refuses a `writable_roots` it cannot edit as one line, naming the entry to add by hand.

Without it a Codex ship run stops at preflight with `record root not writable`.
