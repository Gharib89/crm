"""Convert the code of a migration inventory with registered transforms (ADR 0034).

`convert` reads a migration inventory, the findings file `assess` wrote and the
packages folder `packages` wrote, and optionally a source map. For each component
that carries a finding whose rule names a registered transform
(`inventory_transforms`), it plans the rewrite, passes it through the **emit gate**
and writes, under *out* only, per work package:

- ``<name>.diff``: a unified diff against the extracted text (normalized: no BOM, LF),
- ``<name>.patched<ext>``: the full patched file, its SHA-256 in the ledger,
- ``<name>.repo.diff``: the same patch against the repository path, only when the
  source map links the component to a file by hash (status ``matched``),
- ``ledger.json``: one entry per work package, component key and rule, with a
  **manual-review entry** (file, line, rule, reason) for each site a rule matches but
  the transform cannot prove.
- in the same ``ledger.json``, the **residual sites**: what each rule still finds in each file
  after the emit gate, whether or not a transform wrote an entry,
- with a target inventory, also in ``ledger.json``, the **target warnings**: why that inventory
  cannot support the OData v2 rewrite (`check_target`),
- with a source map and the repository, ``<project>.diff`` and ``<project>.patched.csproj``
  for each plug-in assembly the map matches to one project: the SDK-style retarget
  (`inventory_csproj`), its ledger entry keyed by the assembly and held in its work packages;
  and the same once for each library project those projects reference, keyed by its path.

The emit gate writes a patch only if the patched code parses with no more error
nodes than the original and re-running the rule's detection finds exactly the
rewritten sites fewer, and the rewrite keeps the line count. A rejected plan changes
nothing and becomes a manual-review entry. No file is written into the inventory or a
repository. This module touches no org.
"""

from __future__ import annotations

import difflib
import html
import json
import re
import unicodedata
from collections import Counter
from collections.abc import Callable, Iterable, Mapping
from dataclasses import asdict, dataclass, field, replace
from functools import cache, partial
from pathlib import Path
from typing import TYPE_CHECKING, Any, Literal, cast
from urllib.parse import unquote
from xml.etree.ElementTree import ParseError

from crm.core.code_parse import error_count, parse
from crm.core.inventory import (
    MANIFEST_NAME,
    Inventory,
    InventoryError,
    Record,
    normalize_text,
    read_inventory,
    require_made_from,
    require_new_folder,
    require_outside,
    sha256_hex,
    text_form,
)
from crm.core.inventory_assess import (
    ContentEvidence,
    ContentPattern,
    Finding,
    FindingsFile,
    FormHandlerContext,
    RegistrationEvidence,
    RibbonActionParameter,
    Rule,
    count_sites,
    load_rules,
    read_findings,
    read_verified,
    ribbon_actions,
)
from crm.core.inventory_compiled import RepositoryFiles, assembly_use, repository_files
from crm.core.inventory_csproj import XRM_CLIENT, line_of, plan_csproj
from crm.core.inventory_form_handlers import (
    HandlerTag,
    form_handler_names,
    form_handler_tags,
    map_form_handlers,
    plan_form_handlers,
)
from crm.core.inventory_form_libraries import (
    adapter_gate,
    form_library_tags,
    library_id,
    plan_adapter_library,
)
from crm.core.inventory_html import (
    HTML_PAGE,
    account_page,
    inline_code,
    inline_errors,
    loaded_names,
    loads_client_context,
    may_load,
    page_names,
    plan_inline,
    plan_page_adapter,
)
from crm.core.inventory_html import adapter_gate as page_adapter_gate
from crm.core.inventory_odata import (
    ADAPTER_NAME,
    Target,
    check_target,
    read_target,
    render_adapter,
)
from crm.core.inventory_packages import PACKAGE_ID, Edge, reference_edges
from crm.core.inventory_packages import SCHEMA_VERSION as PACKAGES_VERSION
from crm.core.inventory_review import (
    Links,
    ManualReview,
    Tag,
    link_causes,
    shape,
    snippet,
    statement_at,
)
from crm.core.inventory_ribbon import (
    PARAMETER,
    RibbonAction,
    RibbonDiff,
    action_key,
    plan_ribbon_actions,
    plan_ribbon_adapter,
    read_ribbon_diff,
    ribbon_adapter_gate,
    ribbon_calls,
    ribbon_function_names,
    unproven_rules,
)
from crm.core.inventory_source_map import (
    ProjectReferences,
    mapped_projects,
    reached_projects,
    read_source_map,
    repository_references,
    require_inventory,
)
from crm.core.inventory_transforms import (
    ADAPTER_TRANSFORM,
    HANDLER_TRANSFORM,
    ODATA_TRANSFORM,
    PAGE_ADAPTER_TRANSFORM,
    RIBBON_ADAPTER_TRANSFORM,
    SCOPE_NAMES,
    TRANSFORMS,
    Edit,
    Page,
    Plan,
    Transform,
    Unproven,
    Used,
    definitions,
    function_tag,
    library_names,
    named_owner,
    outside_tag,
    walk,
)
from crm.utils.safe_xml import fromstring

if TYPE_CHECKING:
    from tree_sitter import Node

SCHEMA_VERSION = 1
LEDGER_NAME = "ledger.json"
UNPACKAGED = "unpackaged"
"""The package id of a component no work package holds."""
CSPROJ_TRANSFORM = "csproj-sdk-net462"
"""The transform id of the plug-in project retarget.

Its ledger entries carry it as their ``rule`` too, the id of the rules-file rule
`assess --source-map --repo` flags the same project with: the repository, not the inventory,
is what both detect on.
"""
_CALLER_KINDS = frozenset(("web_resource", "ribbon", "ribbon_diff", "sitemap"))
"""The kinds whose artifacts may call a script's functions by name."""
_DASHBOARDS = frozenset((0, 10, 13, 103))
"""The ``form_type`` values of a dashboard: classic, interactive, contextual and Power BI."""
GRAPH_COUNTS = ("threaded", "unreachable", "boundary")
"""The per-package call-graph counts of the ledger's ``call_graph``.

In order: helpers given a ``formContext``, functions no handler reaches, and helpers a caller
outside the file holds back.
"""


@dataclass
class Entry:
    """One ledger row: a component in a work package, patched or left for review."""

    package: str
    kind: str
    key: str
    rule: str
    transform: str
    status: Literal["patched", "manual-review"]
    edits: int = 0
    original_sha256: str | None = None
    patched_sha256: str | None = None
    repo_path: str | None = None
    files: dict[str, str] = field(default_factory=lambda: {})
    manual_review: list[ManualReview] = field(default_factory=lambda: [])
    web_resource: Mapping[str, Any] | None = None
    """A web resource's exact ``name`` and ``web_resource_type``, written on its entries so
    `crm webresource push --ledger` needs no file extension to tell them.
    """
    graph: Counter[str] | None = None
    """The call-graph counts of a handler transform's JS entry, aggregated per package in the
    ledger, not written on the entry itself.
    """
    notes: tuple[str, ...] = ()
    """What to know of the calls read, such as a replacement that is itself deprecated, or of a
    project's retarget, such as a reference removed; written only when there is one.
    """
    used_by: tuple[str, ...] = ()
    """The C# projects of the repository that reference this one, written only when one does."""

    def to_dict(self) -> dict[str, Any]:
        return {
            "package": self.package,
            "kind": self.kind,
            "key": self.key,
            "rule": self.rule,
            "transform": self.transform,
            "status": self.status,
            "edits": self.edits,
            "original_sha256": self.original_sha256,
            "patched_sha256": self.patched_sha256,
            "repo_path": self.repo_path,
            "files": self.files,
            "manual_review": [m.to_dict() for m in self.manual_review],
            **(self.web_resource or {}),
            **({"notes": list(self.notes)} if self.notes else {}),
            **({"used_by": list(self.used_by)} if self.used_by else {}),
        }


@dataclass(frozen=True)
class Residual:
    """The sites *rule* still finds in one *file* once the run's patches are in its text."""

    kind: str
    key: str
    file: str
    rule: str
    packages: tuple[str, ...]
    sites: int | None
    """None when they could not be counted, for *reason*: never a zero nobody counted."""
    reason: str | None = None

    def to_dict(self) -> dict[str, Any]:
        out = asdict(self) | {"packages": list(self.packages)}
        return {k: v for k, v in out.items() if k != "reason" or v is not None}


@dataclass(frozen=True)
class ConvertResult:
    manifest_sha256: str
    entries: tuple[Entry, ...]
    adapters: Mapping[str, dict[str, Any]] = field(default_factory=lambda: {})
    """The generated OData v2 adapter module of each work package that has one."""
    residual: tuple[Residual, ...] = ()
    target_warnings: tuple[str, ...] | None = None
    """Why the target inventory cannot support the OData v2 rewrite; None when the run has none."""

    def ledger(self) -> dict[str, Any]:
        call_graph: dict[str, dict[str, int]] = {}
        for e in self.entries:
            if e.graph is not None:
                total = call_graph.setdefault(e.package, {k: 0 for k in GRAPH_COUNTS})
                for k in GRAPH_COUNTS:
                    total[k] += e.graph[k]
        out: dict[str, Any] = {
            "schema_version": SCHEMA_VERSION,
            "inventory": {"manifest_sha256": self.manifest_sha256},
            "call_graph": call_graph,
            "adapters": self.adapters,
            "entries": [e.to_dict() for e in self.entries],
            "residual_sites": [r.to_dict() for r in self.residual],
        }
        if self.target_warnings is not None:
            out["target_warnings"] = list(self.target_warnings)
        return out

    def residual_by_rule(self) -> dict[str, dict[str, int]]:
        """Per rule: the residual sites, the files that hold them and the files not counted."""
        out: dict[str, dict[str, int]] = {}
        for r in sorted(self.residual, key=lambda r: r.rule):
            row = out.setdefault(r.rule, {"sites": 0, "files": 0, "uncounted": 0})
            row["sites"] += r.sites or 0
            row["files"] += bool(r.sites)
            row["uncounted"] += r.sites is None
        return out

    def review_counts(self) -> dict[str, int]:
        """The manual-review entries, a site in several work packages counted once; the *causes*,
        those that repeat no other in at least one of them; and the *shapes* the causes have.
        """
        found = [m for e in self.entries for m in e.manual_review]
        causes = {m.id: m for m in found if m.caused_by is None}
        shapes = {m.shape for m in causes.values() if m.shape is not None}
        return {"entries": len({m.id for m in found}), "causes": len(causes), "shapes": len(shapes)}

    def summary(self) -> dict[str, Any]:
        return {
            "patched": sum(e.status == "patched" for e in self.entries),
            "manual_review": sum(len(e.manual_review) for e in self.entries),
            "review": self.review_counts(),
            "entries": len(self.entries),
            "residual_sites": self.residual_by_rule(),
        }


def _members(packages_dir: Path, manifest_sha: str) -> dict[str, list[str]]:
    """Map each ``<kind>:<key>`` member to the ids of the work packages that hold it.

    The folder must be a packages output of this inventory, and every package id must
    be a real one, since the id names a folder under ``--out``.
    """

    def load(path: Path) -> dict[str, Any]:
        try:
            data: Any = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, ValueError) as exc:
            raise InventoryError(f"cannot read {path}: {exc}") from exc
        if type(data) is not dict:
            raise InventoryError(f"{path}: not a JSON object")
        return cast(dict[str, Any], data)

    held: dict[str, list[str]] = {}
    index = load(packages_dir / "index.json")
    if index.get("schema_version") != PACKAGES_VERSION:
        raise InventoryError(
            f"{packages_dir / 'index.json'}: schema_version {index.get('schema_version')!r} is not"
            f" supported; this crm reads packages schema_version {PACKAGES_VERSION}"
        )
    require_made_from("packages folder", index.get("inventory"), manifest_sha, "packages")
    packages = index.get("packages")
    if type(packages) is not list:
        raise InventoryError(f"{packages_dir / 'index.json'}: packages is not a list")
    for item in cast(list[Any], packages):
        pid = cast(dict[str, Any], item).get("id") if type(item) is dict else None
        if type(pid) is not str or not PACKAGE_ID.fullmatch(pid):
            raise InventoryError(f"{packages_dir / 'index.json'}: malformed package {item!r}")
        package = load(packages_dir / f"{pid}.json")
        if package.get("schema_version") != PACKAGES_VERSION or package.get("id") != pid:
            raise InventoryError(
                f"{packages_dir / pid}.json: id or schema_version is not this crm's"
                f" (packages schema_version {PACKAGES_VERSION})"
            )
        members = package.get("members")
        if type(members) is not list:
            raise InventoryError(f"{packages_dir / pid}.json: members is not a list")
        for member in cast(list[Any], members):
            held.setdefault(str(member), []).append(pid)
    return held


def _apply(source: bytes, edits: tuple[Edit, ...]) -> bytes | None:
    """Apply non-overlapping *edits*, or None when two overlap or one is out of range."""
    out, at = bytearray(), 0
    for e in edits:
        if e.start < at or e.end < e.start or e.end > len(source):
            return None
        out += source[at : e.start] + e.text
        at = e.end
    return bytes(out + source[at:])


def _gate(
    pattern: Any,
    transform: Transform,
    original: bytes,
    patched: bytes,
    n: int,
    page: bool = False,
) -> str | None:
    """The emit gate: None when the patch may be written, else why it may not. On a *page* the
    syntax errors are counted in its inline scripts, the markup around them not being code.
    """
    try:
        before_text, after_text = original.decode("utf-8"), patched.decode("utf-8")
    except UnicodeDecodeError:
        return "the text is not UTF-8"
    if page:
        before, after = (
            inline_errors(original, transform.language),
            inline_errors(patched, transform.language),
        )
        if before is None or after is None:
            return "the patched page's <script> tags can no longer be placed in its text"
    else:
        before = error_count(parse(transform.language, original))
        after = error_count(parse(transform.language, patched))
    if after > before:
        return f"the patched code has {after - before} new syntax error node(s)"
    left = len(pattern.findall(before_text)) - len(pattern.findall(after_text))
    if left != n:
        return f"re-running the rule clears {left} of the {n} rewritten sites"
    return None


def _form_gate(original: bytes, patched: bytes, n: int) -> str | None:
    """The emit gate for a form patch: the XML still maps, and exactly *n* handlers now pass."""
    before, after = form_handler_tags(original), form_handler_tags(patched)
    if before is None or after is None:
        return "the patched form no longer parses"

    def waiting(tags: list[HandlerTag]) -> int:
        return sum(t.enabled and not t.passes for t in tags)

    if waiting(before) - waiting(after) != n:
        return f"the patch sets the flag on {waiting(before) - waiting(after)} of {n} handlers"
    return None


def _ribbon_gate(original: bytes, patched: bytes, n: int) -> str | None:
    """The emit gate for a ribbon patch: the XML still maps, and exactly *n* actions now pass."""
    try:
        before = ribbon_actions(fromstring(original.decode("utf-8")), PARAMETER)
        after = ribbon_actions(fromstring(patched.decode("utf-8")), PARAMETER)
    except (ParseError, ValueError):
        return "the patched ribbon no longer parses"
    if read_ribbon_diff(patched) is None:
        return "the patched ribbon's actions can no longer be mapped to its text"
    if len(before) - len(after) != n:
        return f"the patch adds {PARAMETER} to {len(before) - len(after)} of {n} actions"
    return None


def _pattern(rule: Rule, rules: dict[str, Rule]) -> re.Pattern[str] | None:
    """The content pattern a rule's rewrite is gated on: its own, or its library rule's."""
    d = rule.detection
    if isinstance(d, FormHandlerContext | RibbonActionParameter):
        d = rules[d.library_rule].detection
    return d.pattern if isinstance(d, ContentPattern) else None


def _diff(old: str, new: str, path: str) -> str:
    def lines(text: str) -> list[str]:
        out = re.findall(r"[^\n]*\n|[^\n]+", text)
        if out and not out[-1].endswith("\n"):
            out[-1] += "\n\\ No newline at end of file\n"
        return out

    return "".join(difflib.unified_diff(lines(old), lines(new), f"a/{path}", f"b/{path}"))


def _repo_diff(old: str, new: str, path: str, form: str | None) -> str:
    """The diff of *old* to *new* as it must read to apply to a repository file of *form*.

    *old* and *new* are normalized text (no BOM, LF); *form* is `text_form`'s reading of the
    file. A file with CRLF endings, or a leading BOM, fails `git apply` against an LF diff, so
    each line takes the file's form back. An unknown form, or mixed endings, keeps the LF diff.
    """
    if form is not None:
        bom = "\ufeff" if form.endswith("+bom") else ""
        crlf = form.startswith("crlf")

        def restore(text: str) -> str:
            return bom + (text.replace("\n", "\r\n") if crlf else text)

        old, new = restore(old), restore(new)
    return _diff(old, new, path)


@dataclass
class _Form:
    """A form read and mapped, or the reason it cannot be. A *target* carries the handler
    finding, so this run patches it; any other form is only read for what it registers.
    """

    key: str
    path: str
    source: bytes
    tags: list[HandlerTag]
    problem: str
    target: bool
    named: list[tuple[str, str]]
    """The ``(library, function)`` registrations the finding's evidence names."""
    adapter: bool = False
    """The form carries the adapter rule's finding, so this run lists the adapter in it."""


def _hits(findings: Iterable[Finding], rule: Rule | None) -> dict[str, RegistrationEvidence]:
    """The registration evidence of each component carrying one of *rule*'s findings."""
    return {
        f.key: f.evidence
        for f in findings
        if rule is not None
        and f.rule == rule.id
        and f.cls != "clear"
        and isinstance(f.evidence, RegistrationEvidence)
    }


def _read_forms(
    inventory_dir: Path,
    records: list[Record],
    findings: Iterable[Finding],
    rule: Rule | None,
    adapter_rule: Rule | None,
) -> list[_Form]:
    """Read every form of the inventory against its hash, noting which carry *rule*'s finding
    and which carry *adapter_rule*'s.
    """
    findings = list(findings)
    hits, listed = _hits(findings, rule), _hits(findings, adapter_rule)
    out: list[_Form] = []
    for rec in records:
        ev = hits.get(rec.key) if rec.kind == "form" else None
        seen = ev or listed.get(rec.key)
        if rec.kind != "form" or not (seen or rec.artifacts):
            continue
        path, sha = (
            (seen.path, seen.sha256) if seen else (rec.artifacts[0].path, rec.artifacts[0].sha256)
        )
        named = [
            (str(r.get("library", "")).lower(), str(r.get("function", "")))
            for r in (ev.registrations if ev else ())
        ]
        form = _Form(rec.key, path, b"", [], "", ev is not None, named, rec.key in listed)
        try:
            raw = (inventory_dir / path).read_bytes()
            if sha256_hex(raw) != sha:
                form.problem = "artifact changed since extraction"
                form.named += form_handler_names(normalize_text(raw))
            else:
                form.source = normalize_text(raw)
                tags = map_form_handlers(form.source)
                if isinstance(tags, str):
                    form.problem = f"the form's handlers cannot be mapped to its text: {tags}"
                    form.named += form_handler_names(form.source)
                else:
                    form.tags = tags
        except OSError as exc:
            form.problem = f"artifact unreadable: {exc.strerror or exc}"
        out.append(form)
    return out


@dataclass
class _Ribbon:
    """A ribbon diff read and mapped, or the reason it cannot be. A *target* carries the ribbon
    finding, so this run patches it; any other diff is only read for what it calls.
    """

    key: str
    path: str
    source: bytes
    diff: RibbonDiff | None
    problem: str
    target: bool
    named: list[tuple[str, str]]
    """The ``(library, function)`` calls the diff makes, for one that cannot be mapped."""
    adapter: bool = False
    """The diff carries the adapter rule's finding, so this run loads the adapter in its commands.
    """


def _read_ribbons(
    inventory_dir: Path,
    records: list[Record],
    findings: Iterable[Finding],
    rule: Rule | None,
    adapter_rule: Rule | None,
) -> list[_Ribbon]:
    """Read every ribbon diff against its hash, noting which carry *rule*'s finding and which
    carry *adapter_rule*'s.

    What the assessment saw stays a caller when the artifact is stale or gone now.
    """
    findings = list(findings)
    hits, listed = _hits(findings, rule), _hits(findings, adapter_rule)
    out: list[_Ribbon] = []
    for rec in records:
        ev = hits.get(rec.key) if rec.kind == "ribbon_diff" else None
        seen = ev or listed.get(rec.key)
        if rec.kind != "ribbon_diff" or not (seen or rec.artifacts):
            continue
        path, sha = (
            (seen.path, seen.sha256) if seen else (rec.artifacts[0].path, rec.artifacts[0].sha256)
        )
        ribbon = _Ribbon(rec.key, path, b"", None, "", ev is not None, [], rec.key in listed)
        try:
            raw = (inventory_dir / path).read_bytes()
            ribbon.source = normalize_text(raw)
            if sha256_hex(raw) != sha:
                ribbon.problem = "artifact changed since extraction"
            else:
                ribbon.diff = read_ribbon_diff(ribbon.source)
                if ribbon.diff is None:
                    ribbon.problem = "the ribbon's actions cannot be mapped to its text"
            if ribbon.problem:
                ribbon.named = ribbon_function_names(ribbon.source)
        except OSError as exc:
            ribbon.problem = f"artifact unreadable: {exc.strerror or exc}"
        if ribbon.problem and seen is not None:
            ribbon.named += [
                action_key(r.get("library") or "", r.get("function") or "")
                for r in seen.registrations
            ]
        out.append(ribbon)
    return out


def _effective_callers(
    inventory_dir: Path, records: list[Record], ribbons: list[_Ribbon]
) -> dict[tuple[str, str], str]:
    """The functions an effective ribbon calls from actions no readable ribbon diff carries.

    A diff holds the actions an org added to an entity's ribbon, and the effective ribbon holds
    those and every other action, so it can call a function the diffs do not (another solution's
    diff, an action the extraction missed). Per entity, a function the effective ribbon calls more
    often without ``PrimaryControl`` than the entity's diff and the application's diff together
    (an entity's ribbon shows the application's commands) has such a caller, as does a function
    its ``CustomRule`` calls. A ribbon that cannot be read names every function it shows: either
    way the function's signature stays.
    """
    mapped: dict[str, Counter[tuple[str, str]]] = {}
    for r in ribbons:
        counts = mapped.setdefault(r.key, Counter())
        if r.diff:
            counts.update(a.key for a in r.diff.actions if not a.passes)
    reasons: dict[tuple[str, str], str] = {}
    for rec in records:
        if rec.kind != "ribbon" or not rec.artifacts:
            continue
        where = f"entity {rec.key}" if rec.key else "the application"
        try:
            raw = (inventory_dir / rec.artifacts[0].path).read_bytes()
        except OSError:
            continue
        text = normalize_text(raw)
        read = ribbon_calls(text) if sha256_hex(raw) == rec.artifacts[0].sha256 else None
        if read is None:
            for key in ribbon_function_names(text):
                reasons[key] = (
                    f"{key[1]} is called from the effective ribbon of {where}, which cannot be read"
                )
            continue
        calls, rules = read
        for key in rules:
            reasons.setdefault(key, f"{key[1]} is called by a CustomRule of the effective ribbon")
        have = mapped.get(rec.key, Counter()) + mapped.get("", Counter())
        for key, n in calls.items():
            if n > have[key]:
                reasons.setdefault(
                    key,
                    f"{key[1]} is called by the effective ribbon of {where} from a command"
                    " no readable ribbon diff carries",
                )
    return reasons


_ESCAPE = re.compile(r"\\u\{([0-9a-fA-F]{1,6})\}|\\u([0-9a-fA-F]{4})")
_ASCII_BREAK = re.compile(r"[^\x00-\x2f\x3a-\x40\x5b-\x5e\x60\x7b-\x7f]+")


def _unescape(match: re.Match[str]) -> str:
    code = int(match.group(1) or match.group(2), 16)
    return chr(code) if code <= 0x10FFFF else match.group(0)


def _identifiers(text: str) -> frozenset[str]:
    """Every word of *text* a JavaScript identifier could be, over-reporting by design.

    The text is read both as written and with ``\\uXXXX`` escapes decoded. A word holding a
    non-ASCII character is kept whole (combining marks and joiners belong to it) and also split
    at the characters an identifier cannot hold.
    """
    found: set[str] = set()
    for each in (text, _ESCAPE.sub(_unescape, text)):
        for word in _ASCII_BREAK.findall(each) + re.findall(r"[\w$]+", each):
            found.add(word)
            if not word.isascii():
                piece = ""
                for ch in word + " ":
                    if ch.isalnum() or ch in "_$\u200c\u200d" or unicodedata.category(ch)[0] == "M":
                        piece += ch
                    else:
                        found.add(piece)
                        piece = ""
    found.discard("")
    return frozenset(found)


def _other_scripts(
    inventory_dir: Path,
    records: Iterable[Record],
    registered: frozenset[str],
    kinds: frozenset[str] = _CALLER_KINDS,
) -> Callable[[str], frozenset[str] | None]:
    """Map a script's path to the names the inventory's other scripts mention.

    None means one of those scripts is unreadable.

    A function another web resource (of any type), a ribbon or a form registration names may be
    called from there, a caller the rewrite of one file cannot update, so the transform leaves
    its signature alone. *registered* is every function name a form registers. The scan is of
    the raw text, strings and comments included: it can only over-report.
    """
    paths = [r.artifacts[0].path for r in records if r.kind in kinds and r.artifacts]
    names: dict[str, frozenset[str] | None] = {}

    def others(path: str) -> frozenset[str] | None:
        if not names:
            for each in paths:
                try:
                    text = (inventory_dir / each).read_text(encoding="utf-8", errors="replace")
                except OSError:
                    names[each] = None
                else:
                    names[each] = _identifiers(text)
        seen: set[str] = set()
        for other, found in names.items():
            if other == path:
                continue
            if found is None:
                return None
            seen |= found
        return frozenset(seen) | registered

    return others


def _unread_openers(inv: Inventory, edges: Iterable[Edge]) -> str:
    """Why *edges* may miss an opener of a page, or "" when every kind that opens one was read.

    In a whole-org read the merged ``ribbon`` holds what a ``ribbon_diff`` adds. A read of named
    solutions leaves the application ribbon out, so there every ``ribbon_diff`` counts too, and a
    managed solution's, which only a gap names, is not read.
    """
    kinds = ("form", "ribbon", "sitemap", "web_resource")
    if inv.scope.mode == "solutions":
        kinds += ("ribbon_diff",)
        for gap in inv.gaps:
            if gap.kind == "ribbon_diff":
                return f"{gap.description or 'a ribbon diff'} was not read: {gap.reason}"
    for kind in kinds:
        coverage = inv.coverage.get(kind)
        status = coverage.status if coverage is not None else "missing"
        if status != "complete":
            return f"the {kind} coverage is {status}, so another opener may exist"
    broken = {
        e.source
        for e in edges
        if e.reason == "unreadable" and not e.source.startswith("web_resource:")
    }
    broken |= {
        f"{r.kind}:{r.key}"
        for r in inv.records
        if r.kind in ("form", "ribbon", "sitemap") and not r.artifacts
    }
    return f"{min(broken)} cannot be read in full, so another opener may exist" if broken else ""


def _not_on_a_form(
    key: str, edges: Iterable[Edge], records: Mapping[tuple[str, str], Record]
) -> str:
    """Why ``parent.Xrm`` is not proven in the page *key*, or "" when only forms open it.

    A form's library or handler edge does not place the page. A dashboard is stored as a form
    but is no form container.
    """
    on_form, others = False, set[str]()
    for e in edges:
        if e.target != f"web_resource:{key}" or e.type in ("form_library", "event_handler"):
            continue
        kind, _, source = e.source.partition(":")
        record = records.get((kind, source))
        if kind != "form":
            others.add(f"{kind} {source}".strip())
        elif record is not None and record.fields.get("form_type") in _DASHBOARDS:
            others.add(f"dashboard {source}")
        else:
            on_form = True
    if on_form and not others:
        return ""
    where = f"it is opened from {', '.join(sorted(others))}" if others else "no form holds it"
    return f"parent.Xrm works only in a page on a form, and in the dependency graph {where}"


def _library_sets(record: Record, folder: Path) -> frozenset[bytes] | str:
    """The names the script *record* sets for a page that loads it, or why it was not read."""
    if not record.artifacts:
        return "the inventory holds no content for it"
    data = read_verified(record.artifacts[0], folder)
    return data if isinstance(data, str) else library_names(parse("javascript", data))


def _eligible(
    forms: list[_Form],
    libraries: dict[str, tuple[str, str, str]],
    packages: Callable[[str, str], set[str]],
    commands: frozenset[tuple[str, str]] = frozenset(),
) -> tuple[dict[tuple[str, str, str], dict[str, bool]], dict[tuple[str, str], str]]:
    """Which registered functions of each library may be rewritten, and why the others may not.

    A function is rewritten only when every enabled registration of it, on any form of the
    inventory, is one this run patches in exactly the work packages that ship the library, and
    none already passes the context or is the platform's own: a function whose registrations are
    not all set together would be called with the wrong arguments. Returns the functions per
    library group (mapped to whether any registration has ``parameters``) and a reason per
    ``(lowercase library, function)`` left out.
    """
    regs: dict[tuple[str, str], list[tuple[_Form, HandlerTag]]] = {}
    reasons: dict[tuple[str, str], str] = {}
    for form in forms:
        for tag in form.tags:
            if tag.enabled:
                regs.setdefault((tag.library.lower(), tag.function), []).append((form, tag))
        for key in form.named if form.problem else []:
            reasons[key] = (
                f"{key[1]} is registered on a form that cannot be patched: {form.problem}"
            )
    functions: dict[tuple[str, str, str], dict[str, bool]] = {}
    for key, found in regs.items():
        group = libraries.get(key[0])
        if group is None or key in reasons or all(t.passes and f.target for f, t in found):
            continue
        mine = packages(group[0], group[1])
        if key in commands:
            reasons[key] = f"{key[1]} is also called by a ribbon command"
        elif any(t.internal for _, t in found):
            reasons[key] = f"{key[1]} is also registered in a form's InternalHandlers"
        elif any(t.passes for _, t in found):
            reasons[key] = f"{key[1]} is already registered with passExecutionContext on a form"
        elif any(not f.target for f, _ in found):
            reasons[key] = f"{key[1]} is also registered on a form this run does not patch"
        elif any(packages("form", f.key) != mine for f, _ in found):
            reasons[key] = (
                f"{key[1]} is not registered on forms in exactly the work packages"
                " that ship its library"
            )
        else:
            functions.setdefault(group, {})[key[1]] = any(t.parameters.strip() for _, t in found)
    return functions, reasons


def _eligible_commands(
    ribbons: list[_Ribbon],
    libraries: dict[str, tuple[str, str, str]],
    packages: Callable[[str, str], set[str]],
    handlers: frozenset[tuple[str, str]],
    scripts: Callable[[str], frozenset[str] | None],
    effective: Mapping[tuple[str, str], str],
) -> tuple[dict[tuple[str, str, str], frozenset[str]], dict[tuple[str, str], str]]:
    """Which ribbon command functions of each library may be rewritten, and why the others may not.

    A function is rewritten only when every action calling it, on any ribbon diff of the
    inventory, is a command action this run patches in exactly the work packages that ship the
    library, on a command shown on a form, with the same ``CrmParameter`` list, and none passes
    ``PrimaryControl`` already. A function a form handler, a ribbon ``CustomRule`` or an element
    outside a command also calls would be called with the wrong arguments, so it stays, as does
    one another web resource names (*scripts* maps a library's path to those names), and so does
    one an effective ribbon calls from a command no diff carries (*effective*, with the reasons).
    """
    regs: dict[tuple[str, str], list[tuple[_Ribbon, RibbonAction]]] = {}
    reasons: dict[tuple[str, str], str] = {}
    called: set[tuple[str, str]] = set()
    for ribbon in ribbons:
        for action in ribbon.diff.actions if ribbon.diff else ():
            regs.setdefault(action.key, []).append((ribbon, action))
        called |= ribbon.diff.rule_calls if ribbon.diff else frozenset()
        for key in ribbon.named:
            reasons[key] = (
                f"{key[1]} is called from a ribbon diff that cannot be patched: {ribbon.problem}"
            )
    found_commands: dict[tuple[str, str, str], set[str]] = {}
    for key, found in regs.items():
        group = libraries.get(key[0])
        if group is None or key in reasons or all(a.passes for _, a in found):
            continue
        mine = packages(group[0], group[1])
        away = next((a.not_form for _, a in found if a.not_form), None)
        if any(a.passes for _, a in found):
            reasons[key] = f"{key[1]} is already called with {PARAMETER} by a ribbon action"
        elif not all(a.in_command for _, a in found):
            reasons[key] = f"{key[1]} is also called by a ribbon element outside a command"
        elif key in called:
            reasons[key] = f"{key[1]} is also called by a ribbon CustomRule"
        elif key in handlers:
            reasons[key] = f"{key[1]} is also registered on a form handler"
        elif (names := scripts(group[2])) is None or key[1].rsplit(".", 1)[-1] in names:
            reasons[key] = f"{key[1]} is also named in another web resource: its callers stay"
        elif any(not r.target for r, _ in found):
            reasons[key] = f"{key[1]} is also called from a ribbon diff this run does not patch"
        elif key in effective:
            reasons[key] = effective[key]
        elif away:
            reasons[key] = f"{key[1]}: {away}"
        elif len({a.parameters for _, a in found}) > 1:
            reasons[key] = f"{key[1]} is called with different CrmParameters by different commands"
        elif any(packages("ribbon_diff", r.key) != mine for r, _ in found):
            reasons[key] = (
                f"{key[1]} is not called from ribbon diffs in exactly the work packages"
                " that ship its library"
            )
        else:
            found_commands.setdefault(group, set()).add(key[1])
    return {g: frozenset(v) for g, v in found_commands.items()}, reasons


def convert(
    inventory_dir: Path,
    findings_path: Path,
    packages_dir: Path,
    out: Path,
    *,
    source_map_path: Path | None = None,
    target_inventory: Path | None = None,
    repo: Path | None = None,
    adapter_resource: str | None = None,
) -> ConvertResult:
    """Plan, gate and write the conversion of every component carrying a transformable finding.

    With *repo*, the application repository the source map was made from, each plug-in
    assembly the map matches to one project also gets the SDK-style retarget of that project,
    and so does, once, each library project it references, directly or through another.
    *adapter_resource* is the web resource name the OData v2 adapter will have in the target org
    (``{package}`` expands to the work package id): a form listing a rewritten library gets the
    adapter listed ahead of it, and without the name it is a manual-review entry.

    Packages do not group a ribbon diff, but the entity's effective ribbon holds every action
    the diff adds, so the diff takes the ribbon's packages and travels with it; the
    application's diff (key "") pairs with the ribbon keyed "application". One component can
    carry findings of several rules that name a transform: their transforms run in findings
    order (a page's OData v2 rule last), each on the text the one before left, so every rule's
    edits land in one patch and none is dropped. The ``global-context`` transform skips the methods
    ``context-settings`` and ``server-url`` own, and a findings file made before one of those
    rules existed, or a site its detection cannot see, holds no finding for them, so their
    rules join every ``global-context`` group. A library with registered form handlers that
    can be converted joins its group with the form rule, which runs last; one rule owns a
    library's context rewrite, the form rule when handlers are rewritten, else the ribbon rule.

    Pages go last, since a page's registration needs every library's rewrite settled first. A
    page with a rewritten inline script gets its registration even where the findings file
    holds no page-rule hit (made before the rule, or filtered by hand). Without that
    registration the page's rewritten OData calls would have no adapter, so they stay as they
    were and the entry says why; the page's context rewrites stay. When a rule matched but the
    transform can place no site in the code (a match in a comment, say), the whole file goes to
    manual review: a finding is never silent. The adapter's web resource name per work package
    is settled before any file is written, so a name that cannot serve every package refuses
    the run.

    Raises:
        InventoryError: an input cannot be read or belongs to another inventory, *out* is inside
            the inventory or not empty, or *adapter_resource* is blank or names one web resource
            for the adapters of several work packages.
    """
    if adapter_resource is not None and not adapter_resource.strip():
        raise InventoryError("--adapter-resource must name the adapter's web resource")
    if repo is not None and source_map_path is None:
        raise InventoryError("--repo needs --source-map: the map names each assembly's project")
    require_outside(out, inventory_dir)
    require_new_folder(out)
    inv = read_inventory(inventory_dir)
    target: Target | None = read_target(target_inventory) if target_inventory is not None else None
    manifest_sha = sha256_hex((inventory_dir / MANIFEST_NAME).read_bytes())
    findings = read_findings(findings_path)
    if findings.manifest_sha256 != manifest_sha:
        raise InventoryError(
            "the findings file was made from another inventory (its manifest_sha256 differs);"
            " re-run `crm inventory assess` on this one"
        )
    matched: dict[tuple[str, str], str] = {}
    repo_forms: dict[tuple[str, str], str | None] = {}
    projects: dict[str, str] = {}
    if source_map_path is not None:
        source_map = read_source_map(source_map_path)
        require_inventory(source_map, manifest_sha)
        matched = {
            (c.kind, c.key): c.files[0]
            for c in source_map.components
            if c.status == "matched" and c.files
        }
        repo_forms = {(c.kind, c.key): c.text_form for c in source_map.components}
        projects = mapped_projects(source_map)
    held = _members(packages_dir, manifest_sha)
    for member, pids in list(held.items()):
        if member.startswith("ribbon:"):
            entity = member.split(":", 1)[1]
            held.setdefault(f"ribbon_diff:{'' if entity == 'application' else entity}", pids)
    records = {(r.kind, r.key): r for r in inv.records}
    rules = {r.id: r for r in load_rules().rules}

    groups: dict[tuple[str, str, str], dict[str, Rule]] = {}
    page_targets: dict[tuple[str, str, str], str] = {}
    page_rule = next((r for r in rules.values() if r.transform == PAGE_ADAPTER_TRANSFORM), None)
    for f in findings.findings:
        rule = rules.get(f.rule or "")
        if (
            page_rule is not None
            and rule is page_rule
            and f.cls != "clear"
            and isinstance(f.evidence, RegistrationEvidence)
        ):
            page_targets[(f.kind, f.key, f.evidence.path)] = f.evidence.sha256
            groups.setdefault((f.kind, f.key, f.evidence.path), {})
            continue
        if (
            rule is None
            or rule.transform is None
            or f.cls == "clear"
            or not isinstance(f.evidence, ContentEvidence)
        ):
            continue
        if rule.transform not in TRANSFORMS:
            raise InventoryError(
                f"rule {rule.id} names transform {rule.transform!r}, not registered"
            )
        groups.setdefault((f.kind, f.key, f.evidence.path), {}).setdefault(rule.id, rule)
    owners = [
        rules[i]
        for i in ("web-resource-context-settings", "web-resource-get-server-url")
        if i in rules
    ]
    for group in groups.values():
        if any(r.transform == "global-context" for r in group.values()):
            for owner in owners:
                group.setdefault(owner.id, owner)
    sha_of = {
        (f.kind, f.key, f.evidence.path): f.evidence.sha256
        for f in findings.findings
        if isinstance(f.evidence, ContentEvidence)
    } | page_targets

    def owner_of(kind: str) -> Rule | None:
        return next(
            (r for r in rules.values() if r.transform == HANDLER_TRANSFORM and r.kind == kind),
            None,
        )

    form_rule, ribbon_rule = owner_of("form"), owner_of("ribbon_diff")
    adapter_rule = next((r for r in rules.values() if r.transform == ADAPTER_TRANSFORM), None)
    ribbon_adapter_rule = next(
        (r for r in rules.values() if r.transform == RIBBON_ADAPTER_TRANSFORM), None
    )
    forms: list[_Form] = []
    ribbons: list[_Ribbon] = []
    reasons: dict[tuple[str, str], str] = {}
    command_reasons: dict[tuple[str, str], str] = {}
    handlers: dict[tuple[str, str, str], dict[str, bool]] = {}
    commands: dict[tuple[str, str, str], frozenset[str]] = {}
    web_callers = _other_scripts(
        inventory_dir, inv.records, frozenset(), frozenset(("web_resource",))
    )
    libraries: dict[str, tuple[str, str, str]] = {}
    if (
        form_rule is not None
        or ribbon_rule is not None
        or adapter_rule is not None
        or ribbon_adapter_rule is not None
    ):
        script_types = TRANSFORMS[HANDLER_TRANSFORM].web_resource_types
        for gkey in groups:
            rec = records.get((gkey[0], gkey[1]))
            if rec is not None and rec.fields.get("web_resource_type") in script_types:
                libraries[str(rec.fields.get("name", "")).lower()] = gkey

        def packages_of(kind: str, key: str) -> set[str]:
            return set(held.get(f"{kind}:{key}", [UNPACKAGED]))

        if form_rule is not None or adapter_rule is not None:
            forms = _read_forms(
                inventory_dir, list(inv.records), findings.findings, form_rule, adapter_rule
            )
        if ribbon_rule is not None or ribbon_adapter_rule is not None:
            ribbons = _read_ribbons(
                inventory_dir,
                list(inv.records),
                findings.findings,
                ribbon_rule,
                ribbon_adapter_rule,
            )
        form_calls = frozenset(
            [(t.library.lower(), t.function) for f in forms for t in f.tags if t.enabled]
            + [k for f in forms if f.problem for k in f.named]
        )
        ribbon_calls = frozenset(
            [a.key for r in ribbons if r.diff for a in r.diff.actions if a.in_command]
            + [k for r in ribbons if r.diff for k in r.diff.rule_calls]
            + [k for r in ribbons for k in r.named]
        )
        handlers, reasons = _eligible(forms, libraries, packages_of, ribbon_calls)
        commands, command_reasons = _eligible_commands(
            ribbons,
            libraries,
            packages_of,
            form_calls,
            web_callers,
            _effective_callers(inventory_dir, list(inv.records), ribbons),
        )
        for gkey in handlers.keys() | commands.keys():
            owner = form_rule if handlers.get(gkey) and form_rule is not None else ribbon_rule
            if owner is not None:
                groups[gkey].setdefault(owner.id, owner)
    refused: dict[tuple[str, str], Tag] = {}
    for each in (*forms, *ribbons):
        if each.problem:
            for registered in each.named:
                refused.setdefault(registered, ("refused", each.path))
    lib_of = {g: n for n, g in libraries.items()}
    named = {t.function for f in forms for t in f.tags} | {k[1] for f in forms for k in f.named}
    others = _other_scripts(
        inventory_dir,
        inv.records,
        frozenset(named | {n.rsplit(".", 1)[-1] for n in named}),
    )
    rewritten: set[tuple[str, str]] = set()

    pending: list[tuple[str, str]] = []
    converted: dict[tuple[str, str, str], bytes] = {}

    def review(
        path: str,
        name: str,
        rule: Rule,
        text: bytes,
        code: Node | None,
        named: Mapping[int, bytes],
        u: Unproven,
    ) -> ManualReview:
        """The entry of the site *u* in the component *name*, whose *text* parses as *code*. *named*
        holds the name of each function of *code* that has one, by node id.
        """
        statement = statement_at(code, u.line, u.column) if code is not None else None
        function = u.function
        if statement is not None and function is None:
            at = statement
            if u.column is not None and code is not None:
                point = (u.line - 1, u.column)
                at = code.descendant_for_point_range(point, point) or statement
            owner, _ = named_owner(at, named)
            function = owner.decode("utf-8", "replace") if owner is not None else None
        gives: list[Tag] = [(name, t) for t in u.gives]
        waits: list[Tag] = [(name, t) for t in u.waits]
        if rule.transform == ODATA_TRANSFORM:
            gives.append(("odata", name))
        if function is not None and (u.library is not None or outside_tag(function) in u.waits):
            holder = u.library or name
            if (form := refused.get((holder, function))) is not None:
                waits.insert(0, form)
        if u.library is not None and function is not None:
            same: Tag = ("registration", u.library, function, u.reason)
            gives.append(same)
            waits += [(u.library, function_tag(function)), same]
        return ManualReview(
            path,
            u.line,
            rule.id,
            u.reason,
            snippet(text, u.line, statement),
            rule.fix,
            u.return_use,
            shape(statement) if statement is not None else None,
            function,
            u.library,
            u.column,
            gives=tuple(gives),
            waits=tuple(waits),
        )

    def odata_calls(names: Iterable[str]) -> tuple[Tag, ...]:
        """What an adapter entry waits on when none of the web resources *names* was rewritten."""
        found = list(names)
        return () if rewrote.keys() & set(found) else tuple(("odata", n) for n in found)

    def emit(
        kind: str,
        key: str,
        path: str,
        steps: list[tuple[Rule, Plan, str, bool]],
        source: bytes,
        current: bytes,
        links: Mapping[str, Links] | None = None,
    ) -> None:
        """Record the ledger entries of one component's *steps*.

        Only code has statements: an XML artifact's site is its line, and so is one in a page's
        markup. Each step was planned on the text the steps before it left, which is what its
        columns index, so a snippet reads that text and not the original. *links* maps a rule to
        the tags its whole-file entry gives and those it waits on.
        """
        if any(applied for *_, applied in steps):
            converted[(kind, key, path)] = current
        record = records.get((kind, key))
        name = str(record.fields.get("name", "")).lower() if record is not None else ""
        reviews: list[list[ManualReview]] = []
        text = source
        for rule, plan, reason, applied in steps:
            found: list[ManualReview] = []
            if reason:
                same: Tag = ("whole file", path, reason)
                gives, waits = (links or {}).get(rule.id, Links())
                if rule.transform == ODATA_TRANSFORM:
                    gives += (("odata", name),)
                found.append(
                    ManualReview(
                        path,
                        None,
                        rule.id,
                        reason,
                        replacement=rule.fix,
                        gives=(*gives, same),
                        waits=(*waits, same),
                    )
                )
            if plan.unproven:
                code = None
                if kind == "web_resource":
                    code = parse("javascript", inline_code(text) if is_page(record) else text)
                nodes = walk(code) if code is not None else []
                named = {fn.id: n for n, defs in definitions(nodes).items() for fn, _ in defs}
                for u in plan.unproven:
                    found.append(review(path, name, rule, text, code, named, u))
            reviews.append(found)
            if applied:
                text = _apply(text, plan.edits) or text
        for pkg in held.get(f"{kind}:{key}", [UNPACKAGED]):
            files: dict[str, str] = {}
            for (rule, plan, reason, applied), found in zip(steps, reviews, strict=True):
                entry = Entry(pkg, kind, key, rule.id, cast(str, rule.transform), "manual-review")
                if kind == "web_resource" and record is not None:
                    entry.web_resource = {
                        k: record.fields.get(k) for k in ("name", "web_resource_type")
                    }
                entry.manual_review = list(found)
                entry.notes = plan.notes
                if rule.transform == HANDLER_TRANSFORM and kind == "web_resource":
                    entry.graph = Counter(
                        threaded=plan.threaded if applied else 0,
                        unreachable=plan.unreachable,
                        boundary=plan.boundary,
                    )
                if applied and not reason:
                    entry.status, entry.edits = "patched", len(plan.edits)
                    entry.original_sha256, entry.patched_sha256 = (
                        sha256_hex(source),
                        sha256_hex(current),
                    )
                    entry.repo_path = matched.get((kind, key))
                    if not files:
                        written = _outputs(
                            entry, path, source, current, repo_forms.get((kind, key))
                        )
                        pending.extend(written.values())
                        files = {label: rel for label, (rel, _) in written.items()}
                    entry.files = dict(files)
                entries.append(entry)

    def adapter_name(package: str) -> str:
        return (adapter_resource or "").replace("{package}", package)

    entries: list[Entry] = []
    adapter_uses: dict[str, set[Used]] = {}
    tables: set[str] = set()
    rewrote: dict[str, set[str]] = {}

    def is_page(record: Record | None) -> bool:
        return record is not None and record.fields.get("web_resource_type") == HTML_PAGE

    def page_step(
        key: str, name: str, source: bytes, current: bytes
    ) -> tuple[Plan, str, bool, bytes] | None:
        """The adapter rule's step on a page as ``(plan, reason, applied, patched)``, or None when
        the page already loads the adapter ahead of every script this run rewrote.
        """
        where = set(held.get(f"web_resource:{key}", [UNPACKAGED]))
        resource = adapter_name(min(where)) if adapter_resource is not None else ""
        found = plan_page_adapter(current, source, name, resource, rewrote.keys())
        loaded = loaded_names(current, name) & rewrote.keys()
        if isinstance(found, str):
            reason = found
        elif adapter_resource is None:
            reason = "the adapter's web resource name is not known: pass --adapter-resource"
        elif any(rewrote[n] != where for n in loaded):
            reason = (
                "the page is not in exactly the work packages that ship the scripts it loads"
                " that were rewritten"
            )
        elif "{package}" in adapter_resource and len(where) != 1:
            reason = "the page sits in several work packages, whose adapters have different names"
        else:
            reason = ""
        if reason:
            return Plan((), ()), reason, False, current
        if found is None or isinstance(found, str):
            return None
        plan = Plan((found,), ())
        patched = _apply(current, plan.edits) or b""
        if patched.count(b"\n") != current.count(b"\n"):
            reason = "the rewrite changes the line count"
        else:
            reason = page_adapter_gate(current, patched, source, name, resource, rewrote.keys())
        if reason:
            return plan, f"emit gate rejected the rewrite: {reason}", False, current
        return plan, "", True, patched

    @cache
    def graph() -> set[Edge] | str:
        """The dependency graph, or why it proves no page's openers."""
        try:
            edges = reference_edges(inv, inventory_dir, verified=True)
        except InventoryError as exc:
            return f"the dependency graph cannot be read: {exc}"
        return _unread_openers(inv, edges) or edges

    @cache
    def scripts() -> dict[str, Record]:
        return {
            str(r.fields.get("name", "")).lower(): r
            for r in inv.records
            if r.kind == "web_resource" and r.fields.get("web_resource_type") == 3
        }

    @cache
    def library_sets(name: str) -> frozenset[bytes] | str:
        return _library_sets(scripts()[name], inventory_dir)

    def page_facts(key: str, name: str, text: bytes) -> Page:
        """What the page *key*, web resource *name*, tells the context transforms. The dependency
        graph is read only when a page mentions the parent frame.
        """
        no_xrm, no_parent = "", ""
        if not loads_client_context(text):
            no_xrm = "the page does not load ClientGlobalContext.js.aspx, so nothing proves its Xrm"
        if b"parent" in text:
            edges = graph()
            no_parent = edges if isinstance(edges, str) else _not_on_a_form(key, edges, records)
        lost: dict[bytes, str] = {}
        for library in sorted(may_load(text, name, scripts().keys())):
            names = library_sets(library)
            if isinstance(names, str):
                problem = f"the page may load {library}, which is not proven: {names}"
                lost = dict.fromkeys(SCOPE_NAMES, problem) | lost
            else:
                why = "which the page may load, so it may not be the platform's"
                lost = {n: f"{n.decode()} may be set by {library}, {why}" for n in names} | lost
        return Page(
            page_names(text, "javascript"),
            no_xrm or lost.get(b"Xrm", ""),
            no_parent or lost.get(b"parent", ""),
            lost.get(b"GetGlobalContext", ""),
        )

    for (kind, key, path), group in sorted(
        groups.items(), key=lambda g: is_page(records.get((g[0][0], g[0][1])))
    ):
        record = records.get((kind, key))
        page = is_page(record)
        staged: list[Plan] = []
        source, problem = b"", ""
        try:
            raw = (inventory_dir / path).read_bytes()
            if sha256_hex(raw) != sha_of[(kind, key, path)]:
                problem = "artifact changed since extraction"
            else:
                source = normalize_text(raw)
        except OSError as exc:
            problem = f"artifact unreadable: {exc.strerror or exc}"
        current: bytes = source
        before_odata: bytes | None = None
        facts: Page | None = None
        steps: list[tuple[Rule, Plan, str, bool]] = []
        for rule in sorted(group.values(), key=lambda r: page and r.transform == ODATA_TRANSFORM):
            transform = TRANSFORMS[cast(str, rule.transform)]
            plan, reason = Plan((), ()), problem
            if (
                not reason
                and record is not None
                and record.fields.get("web_resource_type") in transform.web_resource_types
            ):
                if page:
                    call = transform.plan
                    if transform.needs_target:
                        call = partial(transform.plan, target=target)
                    elif transform.needs_page:
                        facts = facts or page_facts(key, str(record.fields.get("name", "")), source)
                        call = partial(transform.plan, page=facts)
                    got = plan_inline(current, transform.language, call)
                    own = _pattern(rule, rules) if transform.needs_page else None
                    if own is not None and not isinstance(got, str):
                        got = account_page(current, got, own)
                    plan, reason = (Plan((), ()), got) if isinstance(got, str) else (got, "")
                else:
                    tree = parse(transform.language, current)
                    if transform.needs_handlers:
                        plan = transform.plan(
                            tree,
                            handlers.get((kind, key, path), {}),
                            others(path),
                            commands.get((kind, key, path), frozenset()),
                        )
                    elif transform.needs_target:
                        plan = transform.plan(tree, target)
                    else:
                        plan = transform.plan(tree)
                tables |= plan.tables
            elif not reason:
                reason = f"transform {rule.transform} does not read this web resource type"
            if transform.accounts_all and not (reason or plan.edits or plan.unproven):
                reason = f"transform {rule.transform} found no site it can place in the code"
            applied = False
            if plan.edits:
                patched = _apply(current, plan.edits)
                if patched is None:
                    reason = "the planned edits overlap"
                elif patched.count(b"\n") != current.count(b"\n"):
                    reason = "the rewrite changes the line count"
                elif (pattern := _pattern(rule, rules)) is not None:
                    n = len(plan.edits) if plan.cleared is None else plan.cleared
                    reason = _gate(pattern, transform, current, patched, n, page) or ""
                if reason:
                    reason = f"emit gate rejected the rewrite: {reason}"
                elif patched is not None:
                    if page and rule.transform == ODATA_TRANSFORM:
                        staged.append(plan)
                        before_odata = current
                    current, applied = patched, True
                    if not page:
                        for pkg in held.get(f"{kind}:{key}", [UNPACKAGED]):
                            adapter_uses.setdefault(pkg, set()).update(plan.adapter)
                        rewritten.update((lib_of.get((kind, key, path), ""), f) for f in plan.done)
                        if rule.transform == ODATA_TRANSFORM and record is not None:
                            rewrote[str(record.fields.get("name", "")).lower()] = set(
                                held.get(f"{kind}:{key}", [UNPACKAGED])
                            )
            if plan.edits or plan.unproven or reason:
                steps.append((rule, plan, reason, applied))
        links: dict[str, Links] = {}
        if page and page_rule is not None and ((kind, key, path) in page_targets or staged):
            base = current if before_odata is None else before_odata
            step = (
                (Plan((), ()), problem, False, source)
                if problem
                else page_step(
                    key, str(record.fields.get("name", "")) if record else "", base, current
                )
            )
            if step is not None:
                step_plan, step_reason, step_applied, current = step
                steps.append((page_rule, step_plan, step_reason, step_applied))
                if not step_applied:
                    unregistered: Tag = ("page adapter", path)
                    own = str(record.fields.get("name", "")).lower() if record else ""
                    loads = () if staged else odata_calls((own, *sorted(loaded_names(base, own))))
                    links[page_rule.id] = Links((unregistered,), loads)
                    links |= {
                        r.id: Links(waits=(unregistered,))
                        for r, _, _, ap in steps
                        if ap and r.transform == ODATA_TRANSFORM
                    }
                    steps = [
                        (
                            r,
                            p,
                            f"the adapter cannot be registered on this page: {step_reason}",
                            False,
                        )
                        if ap and r.transform == ODATA_TRANSFORM
                        else (r, p, rs, ap)
                        for r, p, rs, ap in steps
                    ]
                    staged, current = [], base
        for plan in staged:
            for pkg in held.get(f"{kind}:{key}", [UNPACKAGED]):
                adapter_uses.setdefault(pkg, set()).update(plan.adapter)
        emit(kind, key, path, steps, source, current, links)
    adapter_pkgs = sorted(pkg for pkg, used in adapter_uses.items() if used)
    if (
        adapter_resource is not None
        and "{package}" not in adapter_resource
        and len(adapter_pkgs) > 1
    ):
        raise InventoryError(
            f"--adapter-resource {adapter_resource!r} names one web resource, but the adapters of"
            f" the work packages {', '.join(adapter_pkgs)} differ: put {{package}} in the name"
            " to give each package its own"
        )

    def adapter_step(form: _Form, current: bytes) -> tuple[Plan, str, bool, bytes] | None:
        """The adapter rule's step on *form* as ``(plan, reason, applied, patched)``, or None when
        the form already lists the adapter ahead of the libraries it serves.
        """
        reason = form.problem if not form.source else ""
        tags = None if reason else form_library_tags(current)
        if not reason and tags is None:
            reason = "the form's library list cannot be mapped to its text"
        if tags is None:
            return Plan((), ()), reason, False, current
        listed = {t.name.lower() for t in tags}
        mine = {n for n in rewrote if n in listed}
        where = set(held.get(f"form:{form.key}", [UNPACKAGED]))
        if not mine:
            reason = (
                "no library the form lists had its OData v2 calls rewritten in this run:"
                " see the libraries' entries"
            )
        elif adapter_resource is None:
            reason = "the adapter's web resource name is not known: pass --adapter-resource"
        elif any(rewrote[n] != where for n in mine):
            reason = (
                "the form is not in exactly the work packages that ship the libraries"
                " it lists that were rewritten"
            )
        elif "{package}" in adapter_resource and len(where) != 1:
            reason = "the form sits in several work packages, whose adapters have different names"
        if reason:
            return Plan((), ()), reason, False, current
        name = adapter_name(next(iter(where)))
        found = plan_adapter_library(tags, name, mine, library_id(form.key, name))
        if found is None:
            return None
        if isinstance(found, str):
            return Plan((), ()), found, False, current
        plan = Plan((found,), ())
        patched = _apply(current, plan.edits) or b""
        if patched.count(b"\n") != current.count(b"\n"):
            reason = "the rewrite changes the line count"
        else:
            reason = adapter_gate(current, patched, name, mine) or ""
        if reason:
            return plan, f"emit gate rejected the rewrite: {reason}", False, current
        return plan, "", True, patched

    for form in forms:
        steps: list[tuple[Rule, Plan, str, bool]] = []
        current = form.source
        if form.target and form_rule is not None:
            plan, reason, applied, patched = Plan((), ()), form.problem, False, form.source
            if not reason:
                gone = {
                    k: reasons.get(k)
                    or f"{k[1]} was not rewritten in {k[0]}: see the library's entries"
                    for k in ((t.library.lower(), t.function) for t in form.tags)
                    if k[0] in libraries and k not in rewritten
                }
                plan = plan_form_handlers(form.tags, rewritten, gone)
                if plan.edits:
                    patched = _apply(form.source, plan.edits) or b""
                    if not patched:
                        reason = "the planned edits overlap"
                    elif patched.count(b"\n") != form.source.count(b"\n"):
                        reason = "the rewrite changes the line count"
                    else:
                        reason = _form_gate(form.source, patched, len(plan.edits)) or ""
                    if reason:
                        reason = f"emit gate rejected the rewrite: {reason}"
                    else:
                        applied = True
            if plan.edits or plan.unproven or reason:
                steps.append((form_rule, plan, reason, applied))
            if applied:
                current = patched
        if form.adapter and adapter_rule is not None and (step := adapter_step(form, current)):
            steps.append((adapter_rule, *step[:3]))
            current = step[3]
        if steps:
            listed = [t.name.lower() for t in form_library_tags(current) or ()]
            broken: tuple[Tag, ...] = (("refused", form.path),) if form.problem else ()
            links = {r.id: Links(broken) for r, *_ in steps}
            if adapter_rule is not None:
                links[adapter_rule.id] = Links(broken, odata_calls(listed))
            emit("form", form.key, form.path, steps, form.source, current, links)

    def ribbon_adapter_step(
        ribbon: _Ribbon, current: bytes
    ) -> tuple[Plan, str, bool, bytes] | None:
        """The adapter rule's step on *ribbon* as ``(plan, reason, applied, patched)``, or None
        when every command already loads the adapter ahead of the libraries it serves.

        Rule callers are reported whatever else keeps the commands from being patched.
        """
        diff = None if ribbon.problem else read_ribbon_diff(current)
        if diff is None:
            reason = ribbon.problem or "the ribbon's actions cannot be mapped to its text"
            return Plan((), ()), reason, False, current
        where = set(held.get(f"ribbon_diff:{ribbon.key}", [UNPACKAGED]))
        called = {a.key[0] for a in diff.actions if a.in_command} & rewrote.keys()
        rules_only = Plan((), tuple(unproven_rules(diff, rewrote.keys())))
        if not called:
            if rules_only.unproven:
                return rules_only, "", False, current
            reason = (
                "no library the ribbon's commands call had its OData v2 calls rewritten in this"
                " run: see the libraries' entries"
            )
        elif adapter_resource is None:
            reason = "the adapter's web resource name is not known: pass --adapter-resource"
        elif any(rewrote[n] != where for n in called):
            reason = (
                "the ribbon is not in exactly the work packages that ship the libraries"
                " its commands call that were rewritten"
            )
        elif "{package}" in adapter_resource and len(where) != 1:
            reason = "the ribbon sits in several work packages, whose adapters have different names"
        else:
            reason = ""
        if reason:
            return rules_only, reason, False, current
        name = adapter_name(next(iter(where)))
        plan = plan_ribbon_adapter(diff, name, rewrote.keys())
        if not plan.edits and not plan.unproven:
            return None
        if not plan.edits:
            return plan, "", False, current
        patched = _apply(current, plan.edits) or b""
        if not patched:
            reason = "the planned edits overlap"
        elif patched.count(b"\n") != current.count(b"\n"):
            reason = "the rewrite changes the line count"
        else:
            reason = ribbon_adapter_gate(current, patched, name, rewrote.keys()) or ""
        if reason:
            return plan, f"emit gate rejected the rewrite: {reason}", False, current
        return plan, "", True, patched

    for ribbon in ribbons:
        steps = []
        current = ribbon.source
        if ribbon.target and ribbon_rule is not None:
            plan, reason, applied, patched = Plan((), ()), ribbon.problem, False, ribbon.source
            if not reason and ribbon.diff is not None:
                gone = {
                    a.key: command_reasons.get(a.key)
                    or f"{a.key[1]} was not rewritten in {a.key[0]}: see the library's entries"
                    for a in ribbon.diff.actions
                    if a.in_command
                    and not a.passes
                    and a.key[0] in libraries
                    and a.key not in rewritten
                }
                plan = plan_ribbon_actions(ribbon.diff.actions, rewritten, gone)
                if plan.edits:
                    patched = _apply(ribbon.source, plan.edits) or b""
                    if not patched:
                        reason = "the planned edits overlap"
                    elif patched.count(b"\n") != ribbon.source.count(b"\n"):
                        reason = "the rewrite changes the line count"
                    else:
                        reason = _ribbon_gate(ribbon.source, patched, len(plan.edits)) or ""
                    if reason:
                        reason = f"emit gate rejected the rewrite: {reason}"
                    else:
                        applied = True
            if plan.edits or plan.unproven or reason:
                steps.append((ribbon_rule, plan, reason, applied))
            if applied:
                current = patched
        if (
            ribbon.adapter
            and ribbon_adapter_rule is not None
            and (step := ribbon_adapter_step(ribbon, current))
        ):
            steps.append((ribbon_adapter_rule, *step[:3]))
            current = step[3]
        if steps:
            called = [a.key[0] for a in ribbon.diff.actions if a.in_command] if ribbon.diff else []
            broken = (("refused", ribbon.path),) if ribbon.problem else ()
            links = {r.id: Links(broken) for r, *_ in steps}
            if ribbon_adapter_rule is not None:
                links[ribbon_adapter_rule.id] = Links(broken, odata_calls(called))
            emit("ribbon_diff", ribbon.key, ribbon.path, steps, ribbon.source, current, links)
    for rel, text in pending:
        (out / rel).parent.mkdir(parents=True, exist_ok=True)
        (out / rel).write_text(text, encoding="utf-8", newline="")
    adapters: dict[str, dict[str, Any]] = {}
    for pkg, used in sorted(adapter_uses.items()):
        if not used:
            continue
        text = render_adapter(used, clears_lookups=target is not None and target.clears_lookups)
        (out / pkg).mkdir(parents=True, exist_ok=True)
        (out / pkg / ADAPTER_NAME).write_text(text, encoding="utf-8", newline="")
        adapters[pkg] = {
            "file": f"{pkg}/{ADAPTER_NAME}",
            "sha256": sha256_hex(text.encode("utf-8")),
            "entity_sets": sorted({u.set_name for u in used}),
        }
        if adapter_resource is not None:
            adapters[pkg]["web_resource"] = adapter_name(pkg)
        for e in entries:
            if e.package == pkg and e.transform == ODATA_TRANSFORM and e.status == "patched":
                e.files["adapter"] = f"{pkg}/{ADAPTER_NAME}"
    if repo is not None:
        entries.extend(_retargets(out, repo, projects, held))
    entries.sort(key=lambda e: (e.package, e.kind, e.key))
    _name_causes(entries)
    residual = _residual_sites(inventory_dir, findings, rules, records, held, converted)
    warnings = check_target(target, tables) if target is not None else None
    result = ConvertResult(manifest_sha, tuple(entries), adapters, residual, warnings)
    out.mkdir(parents=True, exist_ok=True)
    (out / LEDGER_NAME).write_text(
        json.dumps(result.ledger(), sort_keys=True, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    return result


def _name_causes(entries: list[Entry]) -> None:
    """Give each manual-review entry an id of its own, and ``caused_by`` where it only repeats
    another of its work package. A component's entries come in one order in every package, so its
    ids agree between them.
    """
    packages: dict[str, list[tuple[Entry, int]]] = {}
    for entry in entries:
        packages.setdefault(entry.package, []).extend(
            (entry, i) for i in range(len(entry.manual_review))
        )
    for places in packages.values():
        seen: Counter[str] = Counter()
        for entry, i in places:
            found = entry.manual_review[i]
            entry.manual_review[i] = replace(found, repeat=seen[found.id])
            seen[found.id] += 1
        causes = link_causes([entry.manual_review[i] for entry, i in places])
        for (entry, i), cause in zip(places, causes, strict=True):
            entry.manual_review[i] = replace(entry.manual_review[i], caused_by=cause)


def _residual_sites(
    inventory_dir: Path,
    findings: FindingsFile,
    rules: Mapping[str, Rule],
    records: Mapping[tuple[str, str], Record],
    held: Mapping[str, list[str]],
    converted: Mapping[tuple[str, str, str], bytes],
) -> tuple[Residual, ...]:
    """Count what each content finding's rule still finds in its file, one row per file and rule.

    A content rule that `assess` could not decide has no location, so it takes every text file of
    the component.
    A file in *converted* is counted on its patched text, any other on its extracted text.
    """

    def count(kind: str, key: str, path: str, rule_id: str) -> int | str:
        rule, record = rules.get(rule_id), records.get((kind, key))
        artifact = next((a for a in record.artifacts if a.path == path), None) if record else None
        if record is None or artifact is None:
            return "the file is not in the inventory"
        data = converted.get((kind, key, path))
        if data is None:
            data = read_verified(artifact, inventory_dir)
        if isinstance(data, str):
            return data
        text = normalize_text(data).decode("utf-8", errors="replace")
        return count_sites(rule, record, text, findings.source_hosts)

    sites = {
        (f.kind, f.key, f.evidence.path, f.rule)
        for f in findings.findings
        if f.rule is not None and f.cls != "clear" and isinstance(f.evidence, ContentEvidence)
    } | {
        (f.kind, f.key, a.path, f.rule)
        for f in findings.findings
        if f.rule is not None
        and f.rule in rules
        and f.cls == "unknown"
        and (f.kind, f.key) in records
        if isinstance(rules[f.rule].detection, ContentPattern)
        for a in records[(f.kind, f.key)].artifacts
        if a.content == "text"
    }
    rows: list[Residual] = []
    for kind, key, path, rule in sorted(sites):
        found = count(kind, key, path, rule)
        packages = tuple(held.get(f"{kind}:{key}", [UNPACKAGED]))
        n, reason = (None, found) if isinstance(found, str) else (found, None)
        rows.append(Residual(kind, key, path, rule, packages, n, reason))
    return tuple(rows)


def _retargets(
    out: Path, repo: Path, projects: Mapping[str, str], held: Mapping[str, list[str]]
) -> list[Entry]:
    """The entries of each assembly's project in *projects*, and one entry per library project they
    reference, directly or through another library.

    `packages` groups the assemblies that share a library, so a library has one work package; with
    a packages folder made otherwise it can have several, and is then `UNPACKAGED`.
    """
    references = repository_references(repo)
    files = repository_files(repo)
    libraries: dict[str, set[str]] = {}
    planned: list[tuple[str, str, str, list[str]]] = []
    for key, rel in sorted(projects.items()):
        packages = held.get(f"plugin_assembly:{key}", [UNPACKAGED])
        planned.append(("plugin_assembly", key, rel, packages))
        for ref in reached_projects(references, rel):
            libraries.setdefault(ref, set()).update(packages)
    for rel in sorted(libraries.keys() - set(projects.values())):
        found = sorted(libraries[rel])
        planned.append(("project", rel, rel, found if len(found) == 1 else [UNPACKAGED]))
    entries: list[Entry] = []
    for kind, key, rel, packages in planned:
        rows = [
            Entry(pkg, kind, key, CSPROJ_TRANSFORM, CSPROJ_TRANSFORM, "manual-review")
            for pkg in packages
        ]
        for row in rows:
            row.used_by = tuple(sorted(p for p, refs in references.items() if rel in refs.projects))
        _plan_project(rows, out, repo, rel, files, references)
        entries.extend(rows)
    return entries


def _plan_project(
    entries: list[Entry],
    out: Path,
    repo: Path,
    rel: str,
    files: RepositoryFiles,
    references: Mapping[str, ProjectReferences],
) -> None:
    """Fill *entries*, one per work package, from the plan of the project *rel*. *files* and
    *references* are the repository's `repository_files` and `repository_references`.
    """
    try:
        raw = (repo / rel).read_bytes()
        source = normalize_text(raw)
        text = source.decode("utf-8")
    except (OSError, UnicodeDecodeError) as exc:
        reason = f"project unreadable: {getattr(exc, 'strerror', None) or exc}"
        for entry in entries:
            entry.manual_review = [ManualReview(rel, None, CSPROJ_TRANSFORM, reason)]
        return
    use = (
        assembly_use(repo, files, references, rel, XRM_CLIENT)
        if XRM_CLIENT.lower() in text.lower()
        else None
    )
    plan = plan_csproj(text, use)
    decoded = "\n".join(
        " ".join(unquote(html.unescape(line)).splitlines()) for line in text.splitlines()
    )
    outside = references[rel].outside if rel in references else ()
    review = [ManualReview(rel, r.line, CSPROJ_TRANSFORM, r.reason) for r in plan.review] + [
        ManualReview(
            rel,
            line_of(decoded, re.split(r"[\\/]", unquote(ref))[-1]),
            CSPROJ_TRANSFORM,
            f"references the project {ref}, which {why}: it is not retargeted",
        )
        for ref, why in outside
    ]
    if plan.patched is None:
        for entry in entries:
            entry.manual_review = list(review)
        return
    patched = plan.patched.encode("utf-8")
    for entry in entries:
        entry.manual_review = list(review)
        entry.notes = plan.notes
        entry.status, entry.edits = "patched", 1
        entry.original_sha256, entry.patched_sha256 = sha256_hex(source), sha256_hex(patched)
        entry.repo_path = rel
        entry.files = _write_project(out, entry.package, rel, source, patched, text_form(raw))


def _write_project(
    out: Path, package: str, rel: str, source: bytes, patched: bytes, form: str | None = None
) -> dict[str, str]:
    """Write a project's diff against its repository path and the full patched project.

    The folder path is folded into the file name, "_" escaped as "_u" and "/" as "__", so the
    fold is injective: no two project paths share a file.
    """
    folder = out / package
    folder.mkdir(parents=True, exist_ok=True)
    stem = rel.removesuffix(".csproj").replace("_", "_u").replace("/", "__")
    new = patched.decode("utf-8")
    files = {
        "diff": (f"{stem}.diff", _repo_diff(source.decode("utf-8"), new, rel, form)),
        "patched": (f"{stem}.patched.csproj", new),
    }
    for fname, text in files.values():
        (folder / fname).write_text(text, encoding="utf-8", newline="")
    return {label: f"{package}/{fname}" for label, (fname, _) in files.items()}


def _outputs(
    entry: Entry, path: str, source: bytes, patched: bytes, form: str | None = None
) -> dict[str, tuple[str, str]]:
    """The diff, the patched file and, for a matched source, the repo-path diff, each as its
    label and ``(path under out, text)``. *form* is the repository file's `text_form`, which the
    repo-path diff follows. Nothing is written: convert writes them all once
    every check that could still refuse the run has passed.
    """
    name = Path(path).name
    stem, sep, ext = name.rpartition(".content")
    if not sep:
        stem, ext = name, ""
    old, new = source.decode("utf-8"), patched.decode("utf-8")
    files = {
        "diff": (f"{stem}.diff", _diff(old, new, path)),
        "patched": (f"{stem}.patched{ext}", new),
    }
    if entry.repo_path is not None:
        files["repo_diff"] = (f"{stem}.repo.diff", _repo_diff(old, new, entry.repo_path, form))
    return {label: (f"{entry.package}/{fname}", text) for label, (fname, text) in files.items()}
