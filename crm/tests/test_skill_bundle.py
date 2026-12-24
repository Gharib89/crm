# pyright: basic
"""Structural guards for the shipped agent-skill bundle (crm/skills/), its
plugin-manifest discoverability, and the internal-only marking of the repo's
dev skills (.claude/skills/).

The static-conformance rules (self-containment, internal link integrity, thinness
budgets, frontmatter contract) live in the dedicated skill-lint gate
(``skill_lint.py`` + ``test_skill_lint_gate.py``, #889 / ADR 0028); what remains
here are the guards that gate has no view of: the plugin manifest, the internal
marking of dev skills, the exact expected-reference set, #183 content routing, and
two cross-file consistency checks (#1009).
"""

from __future__ import annotations

import importlib.util
import json
import re
from pathlib import Path

SKILLS_DIR = Path(__file__).resolve().parent.parent / "skills"
SKILL_MD = SKILLS_DIR / "SKILL.md"
REFERENCE_DIR = SKILLS_DIR / "reference"

REPO_ROOT = Path(__file__).resolve().parent.parent.parent
PLUGIN_MANIFEST = REPO_ROOT / ".claude-plugin" / "plugin.json"
INTERNAL_SKILLS_DIR = REPO_ROOT / ".claude" / "skills"
SKILLS_LOCK = REPO_ROOT / "skills-lock.json"
SYNC_SKILLS = REPO_ROOT / "scripts" / "sync-skills.py"
PRE_COMMIT_CONFIG = REPO_ROOT / ".pre-commit-config.yaml"
ADR_DIR = REPO_ROOT / "docs" / "adr"

EXPECTED_REFERENCES = {
    "setup.md",
    "inventory.md",
    "inventory-assess.md",
    "inventory-packages.md",
    "inventory-convert.md",
    "inventory-briefs.md",
    "inventory-check-edit.md",
    "customization-lifecycle.md",
    "customizations-as-code.md",
    "dataverse-mcp.md",
    "records.md",
    "records-writes.md",
    "bulk.md",
    "metadata.md",
    "metadata-export.md",
    "metadata-writes.md",
    "authoring.md",
    "authoring-gated.md",
    "authoring-scaffold.md",
    "views.md",
    "solutions.md",
    "solutions-managed.md",
    "solutions-drift.md",
    "apps-sitemap.md",
    "forms.md",
    "webresource-ribbon.md",
    "charts-dashboards.md",
    "themes-reports.md",
    "automation.md",
    "automation-plugin-dev.md",
    "automation-workflows.md",
    "workflow-xaml.md",
    "security.md",
    "fieldsec.md",
    "dup.md",
    "connectionrole.md",
    "troubleshooting.md",
    "feedback.md",
    "usage.md",
}


def _frontmatter_name(skill_md: Path) -> str | None:
    """The `name:` value from a SKILL.md YAML frontmatter block, if present."""
    lines = skill_md.read_text(encoding="utf-8").splitlines()
    if not lines or lines[0].strip() != "---":
        return None
    for line in lines[1:]:
        if line.strip() == "---":
            break
        key, sep, value = line.partition(":")
        if sep and key.strip() == "name":
            return value.strip()
    return None


def _frontmatter_has_internal_flag(skill_md: Path) -> bool:
    """True if the SKILL.md frontmatter carries `metadata.internal: true`."""
    lines = skill_md.read_text(encoding="utf-8").splitlines()
    if not lines or lines[0].strip() != "---":
        return False
    in_metadata = False
    for line in lines[1:]:
        if line.strip() == "---":
            break
        if line.strip() and line[:1] not in (" ", "\t"):
            in_metadata = line.split(":", 1)[0].strip() == "metadata"
            continue
        if in_metadata and line.strip() == "internal: true":
            return True
    return False


def _skills_discoverable_via_manifest(manifest: dict) -> set[str]:
    """Skill names the `vercel-labs/skills` tool would discover from this
    manifest's `skills` array.

    The tool resolves each entry to ``dirname(entry)`` and scans that
    directory's *child* directories for a ``SKILL.md`` — a ``SKILL.md`` sitting
    directly in the resolved dir is NOT matched (verified against skills@1.5.17).
    Encoding the real rule here means the test fails if the manifest is
    "corrected" to point at the SKILL.md file instead of its container. See #868.
    """
    found: set[str] = set()
    for entry in manifest.get("skills", []):
        if not isinstance(entry, str) or not entry.startswith("./"):
            continue
        search_dir = (REPO_ROOT / entry).parent
        if not search_dir.is_dir():
            continue
        for child in sorted(search_dir.iterdir()):
            skill_md = child / "SKILL.md"
            if child.is_dir() and skill_md.is_file():
                name = _frontmatter_name(skill_md)
                if name:
                    found.add(name)
    return found


def test_plugin_manifest_valid():
    """The root plugin manifest exists and declares the crm skill by a
    tool-valid relative path (must start with './').

    #1062: the Claude Code plugin loader reads each listed path, so the second
    shipped skill needs its own entry (`npx skills` finds it either way).
    """
    assert PLUGIN_MANIFEST.is_file(), ".claude-plugin/plugin.json is missing"
    manifest = json.loads(PLUGIN_MANIFEST.read_text(encoding="utf-8"))
    assert manifest.get("name") == "crm", "plugin manifest name must be 'crm'"
    skills = manifest.get("skills")
    assert isinstance(skills, list) and skills, "manifest must declare a non-empty 'skills' array"
    assert "./crm/skills" in skills, (
        "manifest must point at the canonical ./crm/skills container (single source of truth)"
    )
    assert "./crm/migration-skill" in skills, "manifest must list ./crm/migration-skill"
    for entry in skills:
        assert isinstance(entry, str) and entry.startswith("./"), (
            f"skills entry {entry!r} must be a relative path starting with './'"
        )


def test_plugin_manifest_makes_crm_skill_discoverable():
    """#868: `npx skills add Gharib89/crm --skill crm` must resolve to the
    shipped crm skill. The manifest must point at the container dir
    (`./crm/skills`, whose child `crm/skills/` holds SKILL.md), NOT at the
    `SKILL.md` file itself (which discovers nothing under the tool's rule).
    """
    manifest = json.loads(PLUGIN_MANIFEST.read_text(encoding="utf-8"))
    discoverable = _skills_discoverable_via_manifest(manifest)
    assert {"crm", "crm-migration"} <= discoverable, (
        f"crm skill not discoverable via plugin.json skills={manifest.get('skills')!r}; "
        f"discoverable={sorted(discoverable)}"
    )


def test_internal_dev_skills_marked_internal():
    """#868: every dev skill under .claude/skills must carry
    metadata.internal: true so a bare `npx skills add Gharib89/crm` hides them
    from end users (revealed only with INSTALL_INTERNAL_SKILLS=1). Vendored
    copies have the flag re-stamped by scripts/sync-skills.py on each sync.
    Skills recorded in skills-lock.json are exempt: they are derived copies the
    skills CLI installs verbatim, and stamping them would diverge from source.
    """
    locked = set(json.loads(SKILLS_LOCK.read_text(encoding="utf-8"))["skills"])
    skills = sorted(INTERNAL_SKILLS_DIR.glob("*/SKILL.md"))
    assert skills, f"no skills found under {INTERNAL_SKILLS_DIR}"
    missing = [
        p.parent.name
        for p in skills
        if p.parent.name not in locked and not _frontmatter_has_internal_flag(p)
    ]
    assert not missing, f".claude/skills entries missing metadata.internal: true: {missing}"


def test_expected_reference_files_present():
    present = {p.name for p in REFERENCE_DIR.glob("*.md")}
    assert present == EXPECTED_REFERENCES, (
        f"reference file mismatch — missing: {sorted(EXPECTED_REFERENCES - present)}, "
        f"extra: {sorted(present - EXPECTED_REFERENCES)}"
    )


def test_solutions_reference_covers_import_investigation():
    """#183: an agent reading only the installed skill must discover the
    import-failure investigation verbs and the on-prem fallback path.

    The tokens cover a post-mortem re-fetch and parse of a prior ImportJob
    (`import-result`), in-progress monitoring (`job-status`, an alias for async
    get), finding the operation when the id was not captured (`async list`), the
    pre-import gate (`--against-org`), fallback verification (`components
    --diff`) and the on-prem sync-action caveat (`ImportSolution`).
    """
    text = (REFERENCE_DIR / "solutions.md").read_text(encoding="utf-8")
    for token in (
        "import-result",
        "job-status",
        "async list",
        "--against-org",
        "components",
        "ImportSolution",
    ):
        assert token in text, f"solutions.md missing '{token}'"


def test_router_routes_import_failures_to_solutions():
    """#183: SKILL.md's routing row for solutions.md must mention import-failure
    investigation, so agents route there from the router alone.
    """
    router = SKILL_MD.read_text(encoding="utf-8")
    row = next(line for line in router.splitlines() if "reference/solutions.md" in line)
    assert "failed import" in row, (
        f"solutions.md routing row lacks import-failure investigation: {row!r}"
    )


def test_project_native_matches_pre_commit_exclude():
    """#1009: the project-native skills are named twice, in sync-skills.py's
    PROJECT_NATIVE (never vendored over) and as the only skills the top-level
    pre-commit `exclude` leaves linted. A skill added to one and not the other is
    either overwritten by a sync or silently skips the hooks. The real pattern is
    compiled, so a later alternative re-excluding a skill is caught too.
    """
    spec = importlib.util.spec_from_file_location("sync_skills", SYNC_SKILLS)
    assert spec and spec.loader
    sync_skills = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(sync_skills)
    config = PRE_COMMIT_CONFIG.read_text(encoding="utf-8")
    match = re.search(r"^exclude: (.+)$", config, re.MULTILINE)
    assert match, "no top-level exclude in .pre-commit-config.yaml"
    exclude = re.compile(match.group(1))
    skills = sorted(p.parent.name for p in INTERNAL_SKILLS_DIR.glob("*/SKILL.md"))
    assert skills, f"no skills found under {INTERNAL_SKILLS_DIR}"
    linted = {n for n in skills if not exclude.search(f".claude/skills/{n}/SKILL.md")}
    assert linted == sync_skills.PROJECT_NATIVE


def test_adrs_do_not_link_context_md():
    """#1009: CONTEXT.md was renamed GLOSSARY.md; an ADR linking the old name is a
    dead link to the domain glossary.
    """
    stale = [
        p.name
        for p in sorted(ADR_DIR.glob("*.md"))
        if "CONTEXT.md" in p.read_text(encoding="utf-8")
    ]
    assert not stale, f"ADRs still mention CONTEXT.md: {stale}"
