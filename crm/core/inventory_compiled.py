"""Tell whether the files a C# project compiles name a namespace, read only (ADR 0034).

The project's own ``Compile`` items decide, not its folder: a file on disk the project does not
list is no use, and a linked or generated file it does list is one. Paths are matched without
regard to letter case, as MSBuild does on Windows. Whatever cannot be settled (an unresolved
MSBuild property, a listed file that is absent, a task that adds files, a wildcard that leaves the
repository or meets a link or a folder that cannot be listed, an import that may add files, a file
that does not parse) is reported as a use: a reference is dropped on proof only.
"""

from __future__ import annotations

import glob
import os
import posixpath
import re
from collections.abc import Iterable, Mapping
from dataclasses import dataclass
from pathlib import Path

from crm.core.inventory_csproj import blank_comments, compile_inputs, item_path
from crm.core.inventory_plugin_source import names_namespace
from crm.core.inventory_source_map import ProjectReferences, reached_projects

_TOOLSET = re.compile(
    r"\$\((?:MSBuildExtensionsPath(?:32|64)?|MSBuildToolsPath|MSBuildBinPath|VSToolsPath)\)"
    r"|(?:.*[\\/])?\.nuget[\\/]nuget\.targets$",
    re.IGNORECASE,
)
"""Imports MSBuild, Visual Studio or NuGet's restore supply: none compiles repository code."""
_IMPLIED = ("directory.build.props", "directory.build.targets")
"""What MSBuild 15 and later imports by itself, the nearest at or above the project's folder. One
above ``--repo`` is not looked for."""
_ADDS_FILES = re.compile(
    r"<(?:\w+:)?(?:Compile|Import)\b|\bItemName\s*=\s*[\"']\s*Compile\s*[\"']", re.IGNORECASE
)


@dataclass(frozen=True)
class RepositoryFiles:
    """The files of a checkout. *paths* is each lower-cased path to its spellings, and *unread* the
    lower-cased paths no walk goes into: symbolic links and folders that cannot be listed.
    """

    paths: Mapping[str, list[str]]
    unread: tuple[str, ...]


def repository_files(repo: Path) -> RepositoryFiles:
    """Every file under *repo*.

    A project can compile a file from any folder, so build output and package folders are here
    too, unlike in the walk that finds the projects.
    """
    paths: dict[str, list[str]] = {}
    unread: list[str] = []

    def skip(path: str) -> None:
        unread.append(Path(path).relative_to(repo).as_posix().lower())

    for current, dirs, names in os.walk(repo, onerror=lambda exc: skip(exc.filename)):
        dirs[:] = sorted(d for d in dirs if d != ".git")
        for folder in (os.path.join(current, d) for d in dirs):
            if os.path.islink(folder):
                skip(folder)
        for name in sorted(names):
            path = Path(current) / name
            if path.is_symlink():
                skip(str(path))
            else:
                rel = path.relative_to(repo).as_posix()
                paths.setdefault(rel.lower(), []).append(rel)
    return RepositoryFiles(paths, tuple(unread))


def _wildcard(path: str) -> re.Pattern[str]:
    return re.compile(
        glob.translate(path.replace("[", "[[]"), recursive=True, include_hidden=True, seps="/")
    )


def _reaches(path: str, unread: str) -> bool:
    """Whether the wildcard *path* can match *unread* or something below it."""
    above = path.split("/")[: unread.count("/") + 1]
    if "**" in above:
        above = above[: above.index("**") + 1]
    return _wildcard("/".join(above)).match(unread) is not None


def _resolve(spec: str, folder: str, files: RepositoryFiles) -> list[str] | None:
    """The repository files an MSBuild path names from *folder*; None when that is not known.

    A wildcard is not known when it starts outside the repository or reaches what no walk reads.
    """
    path = item_path(spec, folder)
    if path is None or path.lower() in files.unread:
        return None
    path = path.lower()
    if not re.search(r"[*?]", path):
        return files.paths.get(path)
    if re.match(r"\.\./|/|[a-z]:", path) or any(_reaches(path, u) for u in files.unread):
        return None
    pattern = _wildcard(path)
    return [p for lower, spelled in files.paths.items() if pattern.match(lower) for p in spelled]


def _implied(folder: str, files: RepositoryFiles) -> Iterable[str]:
    """The path of each `_IMPLIED` file a project in *folder* gets."""
    above = [folder.lower()]
    while above[-1]:
        above.append(posixpath.dirname(above[-1]))
    for name in _IMPLIED:
        for path in (posixpath.join(at, name) for at in above):
            if path in files.paths or path in files.unread:
                yield next(iter(files.paths.get(path, ())), path)
                break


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


def assembly_use(
    repo: Path,
    files: RepositoryFiles,
    references: Mapping[str, ProjectReferences],
    project: str,
    assembly: str,
) -> str | None:
    """Why *project* may need its reference to *assembly*, whose namespaces start with its name;
    None when it does not. *references* is `repository_references` of *repo*.

    A library it reaches that uses the assembly counts: the compiler asks for the assembly of a
    base type wherever a member inherited from it is used (CS0012), and the library's own reference
    does not reach the project. A library that does not name the assembly cannot use it.
    """
    reached = (project, *reached_projects(references, project))
    for at in reached:
        text = _text(repo / at)
        if text is None:
            return f"{at} cannot be read"
        if assembly.lower() in text.lower():
            use = namespace_use(repo, files, at, text, assembly)
            if use is not None:
                return use if at == project else f"it references {at}: {use}"
    for at in reached:
        for ref, why in references[at].outside if at in references else ():
            return f"it references {ref}, which {why}"
    return None


def namespace_use(
    repo: Path, files: RepositoryFiles, project: str, text: str, namespace: str
) -> str | None:
    """Why the project at *project* (its *text* given) may need *namespace*, or None when no file
    it compiles names it. *files* is `repository_files` of *repo*.
    """
    folder = posixpath.dirname(project)
    inputs = compile_inputs(text)
    if isinstance(inputs, str):
        return inputs
    items, imports = inputs
    unsettled: list[str] = []
    for spec in items:
        paths = _resolve(spec, folder, files)
        if paths is None:
            unsettled.append(f"the compiled item {spec} cannot be resolved under --repo")
            continue
        for path in paths:
            source = _text(repo / path)
            named = None if source is None else names_namespace(source.encode("utf-8"), namespace)
            if named:
                return f"{path} names {namespace}"
            if named is None:
                unsettled.append(f"the compiled file {path} cannot be read as C#")
    imported = [(s, _resolve(s, folder, files)) for s in imports if not _TOOLSET.match(s)]
    imported += [(path, files.paths.get(path.lower())) for path in _implied(folder, files)]
    for spec, paths in imported:
        texts = [_text(repo / path) for path in paths or ()]
        if not texts or any(t is None or _ADDS_FILES.search(blank_comments(t)) for t in texts):
            unsettled.append(f"the import {spec} may add compiled files")
    return unsettled[0] if unsettled else None
