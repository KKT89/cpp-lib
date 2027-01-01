"""Expand local #include lines into a single file."""
from __future__ import annotations

from collections.abc import Callable
import hashlib
import re
from pathlib import Path

from _internal.project_paths import INCLUDE_ROOT, ROOT, mkdocs_setting

LOCAL_INCLUDE_RE = re.compile(r'^\s*#\s*include\s*"([^"]+)"\s*(//.*)?$')
SYSTEM_INCLUDE_RE = re.compile(r"^\s*#\s*include\s*<([^>]+)>\s*(//.*)?$")
BEGIN = "// ---- begin: "
END = "// ---- end: "


def _find(name: str, directories: list[Path]) -> Path | None:
    return next((path for d in directories if (path := (d / name).resolve()).is_file()), None)


HeaderFilter = Callable[[Path], bool]


def _expand(
    path: Path,
    include_dirs: list[Path],
    visited: set[Path],
    lines: list[tuple[str, str]],
    skip: HeaderFilter | None,
    included: bool = True,
) -> None:
    """Append (kind, text) for each line of path, with local includes expanded in place.

    kind is "code", "system" (a system include in an included file), "removed" (a line to leave out),
    "begin" or "end" (the edges of an included file; text is its path).
    """
    visited.add(path)
    name = path.relative_to(ROOT).as_posix() if path.is_relative_to(ROOT) else path.name
    if included:
        lines.append(("begin", name))
    for line in path.read_text(encoding="utf-8").splitlines():
        local = LOCAL_INCLUDE_RE.match(line)
        target = _find(local.group(1), [path.parent, *include_dirs]) if local else None
        if target or line.strip() == "#pragma once":
            lines.append(("removed", line))
            if (skip and target and target.suffix == ".hpp"
                    and path.name == "all" and path.is_relative_to(INCLUDE_ROOT) and skip(target)):
                continue
            if target and target not in visited:
                _expand(target, include_dirs, visited, lines, skip)
        elif included and SYSTEM_INCLUDE_RE.match(line):
            lines.append(("system", line))
        else:
            lines.append(("code", line))
    if included:
        lines.append(("end", name))


def _expanded(input_path: Path, include_dirs: list[Path] | None, skip: HeaderFilter | None = None) -> list[tuple[str, str]]:
    input_path = input_path.resolve()
    if not input_path.is_file():
        raise FileNotFoundError(input_path)
    lines: list[tuple[str, str]] = []
    _expand(input_path, [d.resolve() for d in include_dirs or [INCLUDE_ROOT]], set(), lines, skip, included=False)
    return lines


def bundle(input_path: Path, include_dirs: list[Path] | None = None, *, skip: HeaderFilter | None = None) -> str:
    """Return input_path with its local includes expanded, ready to submit.

    skip only applies to direct .hpp entries of cpp-lib umbrella headers.
    The first line is the repository URL: the reference that contest rules ask for in submitted code.
    The lines of input_path stay as they are. Only #pragma once, the expanded local includes and
    blank lines next to those or at either end of the file are left out.
    """
    out: list[str] = []
    seen: set[str] = set()  # system headers included so far
    gap = True  # every line since the last written one was left out
    for kind, text in _expanded(input_path, include_dirs, skip):
        if kind in ("code", "system") and (match := SYSTEM_INCLUDE_RE.match(text)):
            header = match.group(1)
            # In an included file, a repeated include is left out,
            # and so is a standard header (a plain name) after bits/stdc++.h.
            if kind == "system" and (header in seen or ("bits/stdc++.h" in seen and re.fullmatch(r"\w+", header))):
                kind = "removed"
            else:
                seen.add(header)
        elif kind == "begin":
            text = BEGIN + text
        elif kind == "end":
            text = END + text
            while out and not out[-1].strip():
                out.pop()

        if kind == "removed":
            gap = True
            continue
        # A blank line next to left-out lines is left out too, unless it separates two written lines.
        if gap and not text.strip() and (not out or not out[-1].strip() or out[-1].startswith(BEGIN)):
            continue
        out.append(text)
        gap = kind == "begin"
    while out and not out[-1].strip():
        out.pop()
    return f"// {mkdocs_setting('repo_url')}\n\n" + "\n".join(out) + "\n"


def code_hash(input_path: Path, include_dirs: list[Path] | None = None) -> str:
    """Hash the code of input_path and of the files it includes.

    System includes of included files do not count, and neither do blank lines next to them, next to
    #pragma once or an expanded include, or at either end of a file. So the hash stays the same when
    such an include comes or goes, and when the layout of the bundle changes.
    """
    code: list[str] = []
    blank: list[str] | None = None  # blank lines since the last line of code, or None if another line followed it
    for kind, text in _expanded(input_path, include_dirs):
        if kind != "code":
            blank = None
        elif text.strip():
            code += [*(blank or []), text]
            blank = []
        elif blank is not None:
            blank.append(text)
    return "sha256:" + hashlib.sha256("\n".join(code).encode("utf-8")).hexdigest()
