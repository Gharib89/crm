"""Tell whether the files a C# project compiles name a namespace, read only (ADR 0034).

The project's own ``Compile`` items decide, not its folder: a file on disk the project does not
list is no use, and a linked or generated file it does list is one. Paths are matched without
regard to letter case, as MSBuild does on Windows. Whatever cannot be settled (an unresolved
MSBuild property, a listed file that is absent, an import that may add files, a file that does
not parse) is reported as a use: a reference is dropped on proof only.
"""

from __future__ import annotations

import glob
import os
import posixpath
import re
from collections.abc import Mapping
from pathlib import Path
from urllib.parse import unquote

from crm.core.inventory_csproj import blank_comments, compile_inputs
from crm.core.inventory_plugin_source import names_namespace

_TOOLSET = re.compile(
    r"\$\((?:MSBuildExtensionsPath(?:32|64)?|MSBuildToolsPath|MSBuildBinPath|VSToolsPath)\)"
    r"|(?:.*[\\/])?\.nuget[\\/]nuget\.targets$",
    re.IGNORECASE,
)
"""Imports MSBuild, Visual Studio or NuGet's restore supply: none compiles repository code."""
_PROJECT_FOLDER = re.compile(
    r"\$\((?:MSBuildProjectDirectory|MSBuildThisFileDirectory|ProjectDir)\)[\\/]*", re.IGNORECASE
)
_ADDS_FILES = re.compile(r"<(?:\w+:)?(?:Compile|Import)\b", re.IGNORECASE)


def repository_files(repo: Path) -> dict[str, list[str]]:
    """Every regular file under *repo*, build output included: lower-cased path to its spellings."""
    files: dict[str, list[str]] = {}
    for current, dirs, names in os.walk(repo):
        dirs[:] = sorted(d for d in dirs if d != ".git")
        for name in sorted(names):
            path = Path(current) / name
            if not path.is_symlink():
                rel = path.relative_to(repo).as_posix()
                files.setdefault(rel.lower(), []).append(rel)
    return files


def _resolve(spec: str, folder: str, files: Mapping[str, list[str]]) -> list[str] | None:
    """The repository files an MSBuild path names from *folder*; None when that is not known."""
    spec = unquote(_PROJECT_FOLDER.sub("", spec)).replace("\\", "/")
    if re.search(r"[$@%]\(", spec):
        return None
    path = posixpath.normpath(posixpath.join(folder, spec)).lower()
    if not re.search(r"[*?]", path):
        return files.get(path)
    pattern = re.compile(
        glob.translate(path.replace("[", "[[]"), recursive=True, include_hidden=True, seps="/")
    )
    return [p for lower, spelled in files.items() if pattern.match(lower) for p in spelled]


def _text(path: Path) -> str | None:
    """The text of a source file in the encodings the C# compiler reads, or None."""
    try:
        data = path.read_bytes()
    except OSError:
        return None
    if data.startswith((b"\xff\xfe", b"\xfe\xff")):
        return data.decode("utf-16", errors="replace")
    if b"\0" in data:
        return None
    try:
        return data.decode("utf-8-sig")
    except UnicodeDecodeError:
        return data.decode("cp1252", errors="replace")


def namespace_use(
    repo: Path, files: Mapping[str, list[str]], project: str, text: str, namespace: str
) -> str | None:
    """Why the project at *project* (its *text* given) may need *namespace*, or None when no file
    it compiles names it. *files* is `repository_files` of *repo*.
    """
    folder = posixpath.dirname(project)
    items, imports = compile_inputs(text)
    unsettled: list[str] = []
    for spec in items:
        paths = _resolve(spec, folder, files)
        if paths is None:
            unsettled.append(f"the compiled file {spec} is not under --repo")
            continue
        for path in paths:
            source = _text(repo / path)
            named = None if source is None else names_namespace(source.encode("utf-8"), namespace)
            if named:
                return f"{path} names {namespace}"
            if named is None:
                unsettled.append(f"the compiled file {path} cannot be read as C#")
    for spec in imports:
        if _TOOLSET.match(spec):
            continue
        texts = [_text(repo / p) for p in _resolve(spec, folder, files) or ()]
        if not texts or any(t is None or _ADDS_FILES.search(blank_comments(t)) for t in texts):
            unsettled.append(f"the import {spec} may add compiled files")
    return unsettled[0] if unsettled else None
