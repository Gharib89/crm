"""Tell whether the files a C# project compiles name a namespace, read only (ADR 0034).

The project's own ``Compile`` items decide, not its folder: a file on disk the project does not
list is no use, and a linked or generated file it does list is one. Paths are matched without
regard to letter case, as MSBuild does on Windows. Whatever cannot be settled (an unresolved
MSBuild property, a listed file that is absent, a wildcard that leaves the repository or meets a
link, an import that may add files, a file that does not parse) is reported as a use: a reference
is dropped on proof only.
"""

from __future__ import annotations

import glob
import os
import posixpath
import re
from collections.abc import Iterable, Mapping
from pathlib import Path

from crm.core.inventory_csproj import blank_comments, compile_inputs, item_path
from crm.core.inventory_plugin_source import names_namespace

_TOOLSET = re.compile(
    r"\$\((?:MSBuildExtensionsPath(?:32|64)?|MSBuildToolsPath|MSBuildBinPath|VSToolsPath)\)"
    r"|(?:.*[\\/])?\.nuget[\\/]nuget\.targets$",
    re.IGNORECASE,
)
"""Imports MSBuild, Visual Studio or NuGet's restore supply: none compiles repository code."""
_IMPLIED = ("directory.build.props", "directory.build.targets")
"""What an SDK-style project imports by itself, the nearest at or above its folder."""
_ADDS_FILES = re.compile(r"<(?:\w+:)?(?:Compile|Import)\b", re.IGNORECASE)


def repository_files(repo: Path) -> dict[str, list[str]]:
    """Every file under *repo*: lower-cased path to its spellings, none for a symbolic link.

    A project can compile a file from any folder, so build output and package folders are here
    too, unlike in the walk that finds the projects.
    """
    files: dict[str, list[str]] = {}
    for current, dirs, names in os.walk(repo):
        dirs[:] = sorted(d for d in dirs if d != ".git")
        for name in sorted([*dirs, *names]):
            path = Path(current) / name
            rel = path.relative_to(repo).as_posix()
            if path.is_symlink():
                files.setdefault(rel.lower(), [])
            elif name in names:
                files.setdefault(rel.lower(), []).append(rel)
    return files


def _resolve(spec: str, folder: str, files: Mapping[str, list[str]]) -> list[str] | None:
    """The repository files an MSBuild path names from *folder*; None when that is not known.

    A wildcard is not known when it starts outside the repository or a link lies on its way.
    """
    path = item_path(spec, folder)
    if path is None:
        return None
    path = path.lower()
    if not re.search(r"[*?]", path):
        return files.get(path) or None
    start = posixpath.dirname(re.split(r"[*?]", path)[0] + "x")
    if re.match(r"\.\./|/|[a-z]:", path) or any(
        not spelled and (_under(link, start) or _under(start, link))
        for link, spelled in files.items()
    ):
        return None
    pattern = re.compile(
        glob.translate(path.replace("[", "[[]"), recursive=True, include_hidden=True, seps="/")
    )
    return [p for lower, spelled in files.items() if pattern.match(lower) for p in spelled]


def _under(path: str, folder: str) -> bool:
    return not folder or f"{path}/".startswith(f"{folder}/")


def _implied(folder: str, files: Mapping[str, list[str]]) -> Iterable[str]:
    """The path of each `_IMPLIED` file a project in *folder* gets."""
    above = [folder.lower()]
    while above[-1]:
        above.append(posixpath.dirname(above[-1]))
    for name in _IMPLIED:
        paths = (posixpath.join(at, name) for at in above)
        nearest = next((p for p in paths if p in files), None)
        if nearest is not None:
            yield files[nearest][0] if files[nearest] else nearest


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
            unsettled.append(f"the compiled item {spec} does not resolve to files under --repo")
            continue
        for path in paths:
            source = _text(repo / path)
            named = None if source is None else names_namespace(source.encode("utf-8"), namespace)
            if named:
                return f"{path} names {namespace}"
            if named is None:
                unsettled.append(f"the compiled file {path} cannot be read as C#")
    imported = [(s, _resolve(s, folder, files)) for s in imports if not _TOOLSET.match(s)]
    imported += [(path, [path]) for path in _implied(folder, files)]
    for spec, paths in imported:
        texts = [_text(repo / path) for path in paths or ()]
        if not texts or any(t is None or _ADDS_FILES.search(blank_comments(t)) for t in texts):
            unsettled.append(f"the import {spec} may add compiled files")
    return unsettled[0] if unsettled else None
