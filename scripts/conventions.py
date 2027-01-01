#!/usr/bin/env python3
"""Check the conventions in AGENTS.md that no standard tool checks.

  layout   each public library is include/<category>/<name>.hpp + docsrc/library/<category>/<name>.md (snake_case)
  hpp      '#pragma once' first, local includes relative to include/
  md       title and summary first, no hand-written generated sections, 'parent:' points to a header
           that the sub-library includes, Interface comments aligned at (longest code + 3 spaces)

The Makefile runs this next to clang-format, the compiler, clang-tidy and the docs build, which check the rest.
"""
from __future__ import annotations

import argparse
import re
from pathlib import Path

from _internal.docs_catalog import interface_owner
from _internal.docs_common import read_meta
from _internal.project_paths import DOCSRC_LIBRARY, INCLUDE_ROOT, ROOT, is_internal

NAME_RE = re.compile(r"[a-z0-9_]+/[a-z0-9_]+")
LOCAL_INCLUDE_RE = re.compile(r'^\s*#\s*include\s*"([^"]+)"')
MANUAL_HEADINGS = ("Interface", "Template", "Example", "Notes")
GENERATED_HEADINGS = ("Parent Library", "Sub Libraries", "Interface Pages", "Verify", "Code", "Bundled")



def _library_names(root: Path, suffix: str) -> set[str]:
    return {path.relative_to(root).with_suffix("").as_posix() for path in root.rglob(f"*{suffix}")}


def check_layout(hpps: set[str], mds: set[str]) -> list[str]:
    errors: list[str] = []
    for name in sorted(hpps | mds):
        if not NAME_RE.fullmatch(name):
            errors.append(f"{name}: the path must be <category>/<name> in snake_case")
        if is_internal(name):
            if name in mds:
                errors.append(f"docsrc/library/{name}.md: internal headers must not have library pages")
            continue
        if name not in mds:
            errors.append(f"include/{name}.hpp: docsrc/library/{name}.md is missing")
        if name not in hpps and "library" not in read_meta(DOCSRC_LIBRARY / f"{name}.md"):
            errors.append(f"docsrc/library/{name}.md: include/{name}.hpp is missing")
    return errors


def check_header(name: str) -> list[str]:
    rel = f"include/{name}.hpp"
    lines = (ROOT / rel).read_text(encoding="utf-8").splitlines()
    errors: list[str] = []
    if not lines or lines[0] != "#pragma once":
        errors.append(f"{rel}:1: the first line must be '#pragma once'")
    for lineno, line in enumerate(lines, 1):
        if match := LOCAL_INCLUDE_RE.match(line.split("//", 1)[0]):
            if not (INCLUDE_ROOT / match.group(1)).is_file():
                errors.append(f'{rel}:{lineno}: "{match.group(1)}" must be a path relative to include/')
    return errors


def _check_interface_block(rel: str, block: list[tuple[int, str]]) -> list[str]:
    rows = [(lineno, line, line.split("//", 1)[0].rstrip()) for lineno, line in block]
    column = max((len(code) for _, _, code in rows), default=0) + 3
    return [
        f"{rel}:{lineno}: the comment must start at column {column + 1} (longest code + 3 spaces)"
        for lineno, line, code in rows
        if code and "//" in line and line.index("//") != column
    ]


def check_doc(name: str) -> list[str]:
    rel = f"docsrc/library/{name}.md"
    lines = (ROOT / rel).read_text(encoding="utf-8").splitlines()
    errors: list[str] = []

    meta = read_meta(ROOT / rel)
    if "library" in meta:
        try:
            interface_owner(name, meta)
        except ValueError as error:
            errors.append(str(error))
        if "parent" in meta:
            return errors
    parent = meta.get("parent")
    if parent is not None:
        if is_internal(parent):
            errors.append(f"{rel}: an internal header cannot be a parent library")
        elif not (INCLUDE_ROOT / parent).is_file():
            errors.append(f"{rel}: parent '{parent}' must be a header path relative to include/")
        elif f'#include "{parent}"' not in (INCLUDE_ROOT / f"{name}.hpp").read_text(encoding="utf-8"):
            errors.append(f'include/{name}.hpp: a sub-library must include its parent "{parent}"')

    start = lines.index("---", 1) + 1 if lines and lines[0] == "---" and "---" in lines[1:] else 0
    while start < len(lines) and not lines[start]:
        start += 1
    head = lines[start : start + 3]
    if len(head) < 3 or not head[0].startswith("# ") or head[1] or not head[2] or head[2].startswith("#"):
        errors.append(f"{rel}:{start + 1}: start with '# Title', an empty line, then the summary")

    section = ""
    seen: set[str] = set()
    block: list[tuple[int, str]] | None = None
    for lineno, line in enumerate(lines, 1):
        if "\t" in line:
            errors.append(f"{rel}:{lineno}: do not use tab characters")
        if line.startswith("```"):
            if block is not None and section == "Interface":
                errors.extend(_check_interface_block(rel, block))
            block = [] if block is None else None
        elif block is not None:
            block.append((lineno, line))
        elif line.startswith("# ") and lineno != start + 1:
            errors.append(f"{rel}:{lineno}: use a single page title")
        elif line.startswith("## "):
            section = line[3:].strip()
            if section in GENERATED_HEADINGS:
                errors.append(f"{rel}:{lineno}: '## {section}' is generated by scripts/docs.py; remove it")
            elif section not in MANUAL_HEADINGS:
                errors.append(f"{rel}:{lineno}: unknown section '{section}'; use {', '.join(MANUAL_HEADINGS)}")
            elif section in seen:
                errors.append(f"{rel}:{lineno}: duplicate section '{section}'")
            else:
                if seen.intersection(MANUAL_HEADINGS[MANUAL_HEADINGS.index(section) + 1:]):
                    errors.append(f"{rel}:{lineno}: expected section order: {' -> '.join(MANUAL_HEADINGS)}")
                seen.add(section)
    return errors


def main() -> int:
    argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter).parse_args()
    hpps = _library_names(INCLUDE_ROOT, ".hpp")
    mds = _library_names(DOCSRC_LIBRARY, ".md") - {"index"}

    errors = check_layout(hpps, mds)
    for name in sorted(hpps & mds):
        errors += check_header(name)
    for name in sorted(mds):
        errors += check_doc(name)
    for error in errors:
        print(error)
    return 1 if errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
