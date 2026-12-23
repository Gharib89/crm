"""Retarget an old-style plug-in project to SDK-style ``net462`` (ADR 0034).

`plan_csproj` is pure: project text in, with what the caller read in the project's compiled
files, the SDK-style text and the sites it cannot prove out. It keeps every explicit item
(``Compile``, ``None``, ``EmbeddedResource``, ``ProjectReference``, foreign ``Reference``), the
conditional property groups and the strong-name signing. It replaces the SDK 5.0
``Microsoft.Xrm.Sdk`` and ``Microsoft.Crm.Sdk.Proxy`` references with the
``Microsoft.CrmSdk.CoreAssemblies`` package and the ``Microsoft.Xrm.Sdk.Workflow`` one with
``Microsoft.CrmSdk.Workflow``, and removes a ``Microsoft.Xrm.Client`` reference nothing uses.
Default item globbing and generated assembly info are switched off, because the old project lists
its own files and holds its own ``AssemblyInfo.cs``: a glob would pull in files the project never
built, and a second assembly-info would not compile.
The build itself stays outside convert's gate.
"""

from __future__ import annotations

import posixpath
import re
from collections.abc import Collection
from dataclasses import dataclass
from urllib.parse import unquote
from xml.etree.ElementTree import Element, ParseError, indent, tostring

from crm.utils.safe_xml import fromstring

SDK_PACKAGE_VERSION = "9.0.2.60"
"""The pinned release of every ``Microsoft.CrmSdk`` package: they ship in step."""
FLOOR = (4, 6, 2)
_ADVISED = (4, 8)
SDK_ASSEMBLIES = frozenset(("microsoft.xrm.sdk", "microsoft.crm.sdk.proxy"))
_PACKAGES = (
    ("Microsoft.CrmSdk.CoreAssemblies", SDK_ASSEMBLIES),
    ("Microsoft.CrmSdk.Workflow", frozenset(("microsoft.xrm.sdk.workflow",))),
)
"""Each package and the assemblies its ``lib/net462`` holds, which are all it holds."""
XRM_CLIENT = "Microsoft.Xrm.Client"
"""The assembly no ``Microsoft.CrmSdk`` 9 package carries. Its namespaces start with its name."""
_DROPPED = frozenset(
    (
        "configuration",
        "platform",
        "projectguid",
        "productversion",
        "schemaversion",
        "appdesignerfolder",
        "targetframeworkversion",
        "targetframeworkprofile",
        "filealignment",
        "outputtype",
    )
)
"""Dropped because the SDK supplies them or the retarget replaces them."""
_SDK_IMPORT = re.compile(r"Microsoft\.(Common\.props|CSharp\.targets)", re.IGNORECASE)
"""Dropped because the SDK makes these imports itself."""
_VERSION = re.compile(r"v(\d+(?:\.\d+)*)", re.IGNORECASE)
_REFERENCE = re.compile(
    r"<(?:\w+:)?Reference\b[^>]*?\bInclude\s*=\s*([\"'])\s*([^,\"']*)", re.IGNORECASE
)
_PROJECT_FOLDER = re.compile(
    r"\$\((?:MSBuildProjectDirectory|MSBuildThisFileDirectory|ProjectDir)\)[\\/]*", re.IGNORECASE
)


@dataclass(frozen=True)
class Review:
    """A site the retarget does not prove. *line* is None for the whole file."""

    line: int | None
    reason: str


@dataclass(frozen=True)
class CsprojPlan:
    """The SDK-style text, or None when the project is left alone, and what needs a human."""

    patched: str | None
    review: tuple[Review, ...]
    notes: tuple[str, ...] = ()
    """What was decided without a human: a reference removed, the framework chosen."""


def _whole(reason: str) -> CsprojPlan:
    return CsprojPlan(None, (Review(None, reason),))


def line_of(text: str, needle: str) -> int | None:
    """The 1-based line of *text* that first holds *needle*, in any letter case."""
    needle = needle.lower()
    return next((i for i, line in enumerate(text.splitlines(), 1) if needle in line.lower()), None)


def _local(root: Element) -> None:
    """Strip the MSBuild namespace from every tag: an SDK-style project declares none."""
    for el in root.iter():
        el.tag = el.tag.rpartition("}")[2]


def _parse_version(version: str) -> tuple[int, ...] | None:
    match = _VERSION.fullmatch(version.strip())
    return None if match is None else tuple(int(p) for p in match.group(1).split("."))


def _below_floor(version: str | None) -> bool:
    """True when *version*, a ``TargetFrameworkVersion`` text, is under `FLOOR` (absent counts)."""
    parts = None if version is None else _parse_version(version)
    return parts is None or parts < FLOOR


def _target(version: str | None) -> tuple[int, ...]:
    """The framework version to build for, given a validated version text: the floor if below."""
    parts = None if _below_floor(version) else _parse_version(version or "")
    return parts or FLOOR


def _read(text: str) -> Element | str:
    """The project's root, namespace stripped, or why it is not an MSBuild project."""
    try:
        root = fromstring(text.lstrip("\ufeff").encode("utf-8"))
    except ParseError:
        return "the project is not well-formed XML"
    except (LookupError, ValueError):
        return "the project declares an encoding that is not supported"
    _local(root)
    if root.tag != "Project":
        return "not an MSBuild project: the root element is not Project"
    return root


def _names_sdk(root: Element) -> bool:
    """Whether the project names an SDK as an attribute, an element or on an import."""
    return (
        root.get("Sdk") is not None
        or root.find("Sdk") is not None
        or any(i.get("Sdk") is not None for i in root.iter("Import"))
    )


def _is_sdk_style(root: Element) -> bool:
    """Whether an SDK builds the project. An SDK named by an element or an import, beside an import
    of the old C# targets, only adds to an old-style project.
    """
    return root.get("Sdk") is not None or (
        _names_sdk(root)
        and not any(_SDK_IMPORT.search(i.get("Project", "")) for i in root.iter("Import"))
    )


def _declared_version(root: Element) -> tuple[str | None, str | None]:
    """The one unconditional ``TargetFrameworkVersion`` text (None: absent), or None and why not."""
    declared = [
        p
        for g in root.iter("PropertyGroup")
        for p in g
        if p.tag.lower() == "targetframeworkversion"
    ]
    plain = [
        p
        for g in root.findall("PropertyGroup")
        if "Condition" not in g.attrib
        for p in g
        if p.tag.lower() == "targetframeworkversion" and "Condition" not in p.attrib
    ]
    if len(declared) != len(plain) or len(plain) > 1:
        return None, (
            "TargetFrameworkVersion is declared under a condition or more than once: the"
            " retarget cannot pick one framework for every configuration"
        )
    version = plain[0].text if plain else None
    if version is not None and _parse_version(version) is None:
        return None, f"TargetFrameworkVersion {version!r} is not a version"
    return version, None


def _references(root: Element, names: Collection[str]) -> list[tuple[Element, Element]]:
    """Each ``Reference`` to one of the lower-cased assembly *names*, with its item group.

    Descendants too: a Choose/When block nests item groups an old project may use.
    """
    return [
        (group, ref)
        for group in root.iter("ItemGroup")
        for ref in group.findall("Reference")
        if _include(ref).lower() in names
    ]


def _include(ref: Element) -> str:
    """The assembly name a ``Reference`` includes, without its version and token."""
    return ref.get("Include", "").split(",")[0].strip()


@dataclass(frozen=True)
class Detection:
    """What a project holds that the retarget acts on: the one decision assess and convert share.

    *reason* is set when the project cannot be judged. *declared* is its
    ``TargetFrameworkVersion`` text (None when absent), *below_floor* whether that is under
    4.6.2 and *sdk_references* the ``Microsoft.Xrm.Sdk`` and ``Microsoft.Crm.Sdk.Proxy``
    references, in file order. *sites* are the 1-based (line, column) of the framework
    declaration, when it is below the floor, and of each SDK reference, found in the text as
    written, outside comments. An SDK-style project holds none of it.
    """

    reason: str | None = None
    declared: str | None = None
    below_floor: bool = False
    sdk_references: tuple[str, ...] = ()
    sites: tuple[tuple[int, int], ...] = ()


def _position(text: str, offset: int) -> tuple[int, int]:
    return text.count("\n", 0, offset) + 1, offset - (text.rfind("\n", 0, offset) + 1) + 1


def blank_comments(text: str) -> str:
    """*text* with each XML comment replaced by spaces, so offsets and lines stay put."""
    return re.sub(r"<!--.*?-->", lambda m: re.sub(r"[^\n]", " ", m[0]), text, flags=re.DOTALL)


def _sites(text: str, framework: bool) -> tuple[tuple[int, int], ...]:
    text = blank_comments(text)
    found: list[int] = []
    declaration = re.search(r"<(?:\w+:)?TargetFrameworkVersion\b", text, re.IGNORECASE)
    if framework and declaration:
        found.append(declaration.start())
    for m in _REFERENCE.finditer(text):
        if m.group(2).strip().lower() in SDK_ASSEMBLIES:
            found.append(m.start())
    return tuple(_position(text, i) for i in sorted(found))


def detect_csproj(text: str) -> Detection:
    """Judge one project's *text* the way `plan_csproj` does, without rewriting it."""
    root = _read(text)
    if isinstance(root, str):
        return Detection(reason=root)
    if _is_sdk_style(root):
        return Detection()
    declared, problem = _declared_version(root)
    if problem is not None:
        return Detection(reason=problem)
    names = tuple(_include(ref) for _, ref in _references(root, SDK_ASSEMBLIES))
    below = _below_floor(declared)
    return Detection(None, declared, below, names, _sites(text, below))


def item_path(spec: str, folder: str) -> str | None:
    """The path an MSBuild item *spec* names from the project folder *folder*, both relative to the
    repository: a leading ``../`` leaves it. None when a property or an item list is in the way.
    """
    spec = unquote(_PROJECT_FOLDER.sub("", spec.strip())).replace("\\", "/")
    if re.search(r"[$@%]\(", spec):
        return None
    rooted = re.match(r"/|[A-Za-z]:", spec)
    return posixpath.normpath(spec if rooted else f"{folder or '.'}/{spec}")


def compile_inputs(text: str) -> tuple[tuple[str, ...], tuple[str, ...]] | str:
    """The paths a project's ``Compile`` items include and those it imports, as written, or why the
    project cannot be read.

    Items under every condition count, and an ``Exclude`` is not applied. A task that outputs into
    ``Compile`` adds the item list ``@(Compile)``, whose files only a build knows. A project
    that names an SDK can compile every C# file below it.
    """
    root = _read(text)
    if isinstance(root, str):
        return root
    items = tuple(
        path.strip()
        for el in root.iter()
        if el.tag.lower() == "compile"
        for path in el.get("Include", "").split(";")
        if path.strip()
    )
    if any(el.get("ItemName", "").strip().lower() == "compile" for el in root.iter("Output")):
        items += ("@(Compile)",)
    if _names_sdk(root):
        items += ("**/*.cs",)
    return items, tuple(el.get("Project", "") for el in root.iter("Import"))


def _named_outside_references(root: Element) -> bool:
    """Whether the project uses `XRM_CLIENT` by name other than in a ``Reference``, as a build
    event that copies the assembly does.
    """
    inside = {id(el) for ref in root.iter("Reference") for el in ref.iter()}
    return any(
        XRM_CLIENT.lower() in value.lower()
        for el in root.iter()
        if id(el) not in inside
        for value in (el.text or "", *el.attrib.values())
    )


def plan_csproj(
    text: str, client_use: str | None = "its compiled files were not read"
) -> CsprojPlan:
    """Convert one old-style project's *text* (BOM and line endings are not significant).

    *client_use* says why the project needs its `XRM_CLIENT` reference, and None that no file it
    compiles names that namespace, which removes the reference.
    """
    root = _read(text)
    if isinstance(root, str):
        return _whole(root)
    if _is_sdk_style(root):
        return _whole("already SDK-style: the retarget reads old-style projects only")
    props = {p.tag.lower(): p for g in root.iter("PropertyGroup") for p in g}
    if "projecttypeguids" in props:
        return _whole("ProjectTypeGuids marks a project type other than a plain class library")
    output = (props["outputtype"].text or "").strip() if "outputtype" in props else "Library"
    if output.lower() != "library":
        return _whole(f"the project type is {output}, not a class library")
    version, problem = _declared_version(root)
    if problem is not None:
        return _whole(problem)
    target = _target(version)
    framework = "net" + "".join(map(str, target))

    review: list[Review] = []
    notes: list[str] = []
    if target < _ADVISED:
        notes.append(
            f"targets {framework}: net462 is the supported floor, and Microsoft advises .NET"
            " Framework 4.8 for plug-ins on both targets, Dataverse online and Dynamics 365"
            " on-premises"
        )
    if "ilmerge" in text.lower():
        review.append(
            Review(
                line_of(text, "ilmerge"),
                "uses ILMerge: the merge step is carried over unchanged and is not proven"
                " under the SDK-style build",
            )
        )
    packages = Element("ItemGroup")
    for package, assemblies in _PACKAGES:
        replaced = _references(root, assemblies)
        for group, ref in replaced:
            group.remove(ref)
        if replaced:
            packages.append(
                Element("PackageReference", {"Include": package, "Version": SDK_PACKAGE_VERSION})
            )
    if client_use is None and _named_outside_references(root):
        client_use = "it is named elsewhere in the project"
    client = _references(root, (XRM_CLIENT.lower(),))
    for group, ref in client:
        if client_use is None:
            group.remove(ref)
        else:
            review.append(
                Review(
                    line_of(text, _include(ref)),
                    f"references {XRM_CLIENT}, which no Microsoft.CrmSdk 9 package carries: the"
                    " reference is kept as written, and code that uses it needs a manual rewrite"
                    f" ({client_use})",
                )
            )
    if client and client_use is None:
        notes.append(
            f"removed the {XRM_CLIENT} reference: no file the project compiles names that"
            " namespace, and no project it references uses it. A use through reflection or through"
            " the types of a prebuilt library is not seen: restore the reference if the code has"
            " one"
        )

    out = Element("Project", {"Sdk": "Microsoft.NET.Sdk"})
    base = Element("PropertyGroup")
    out.append(base)
    base.append(_leaf("TargetFramework", framework))
    for group in root.findall("PropertyGroup"):
        if "Condition" not in group.attrib:
            base.extend(p for p in group if p.tag.lower() not in _DROPPED)
    base.append(_leaf("EnableDefaultItems", "false"))
    base.append(_leaf("GenerateAssemblyInfo", "false"))
    for group in root.findall("PropertyGroup"):
        if "Condition" in group.attrib:
            out.append(group)
    if len(packages):
        out.append(packages)
    for child in root:
        if child.tag == "ItemGroup" and len(child):
            out.append(child)
        elif child.tag not in ("PropertyGroup", "ItemGroup") and not (
            child.tag == "Import" and _SDK_IMPORT.search(child.get("Project", ""))
        ):
            out.append(child)
    indent(out, "  ")
    return CsprojPlan(tostring(out, encoding="unicode") + "\n", tuple(review), tuple(notes))


def _leaf(tag: str, text: str) -> Element:
    el = Element(tag)
    el.text = text
    return el
