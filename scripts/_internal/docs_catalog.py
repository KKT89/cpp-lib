from __future__ import annotations

import posixpath
import re
from collections import defaultdict
from pathlib import PurePosixPath
from typing import NamedTuple

from .docs_common import GENERATED_COMMENT, read_meta, read_summary, read_title, write_if_changed
from .project_paths import DOCSRC, DOCSRC_LIBRARY, DOCSRC_NOTE, INCLUDE_ROOT, is_internal

type DocEntry = tuple[str, str]
type SubLibEntry = tuple[str, str, str]  # (title, doc_path, sub_hpp)


class LibraryGroup(NamedTuple):
    title: str
    overview: str | None
    entries: list[DocEntry]


SUB_LIBRARY_ICON = "lucide/corner-down-right"  # the sidebar shows it before the title of a sub-library

# A code span or a formula (kept as it is), or a link (replaced by its text).
_SUMMARY_INLINE_RE = re.compile(r"(`[^`]*`|\$[^$]*\$)|\[((?:`[^`]*`|[^\]])*)\]\([^)]*\)")


def _doc_path_from_header(lib_header: str) -> str:
    return f"library/{PurePosixPath(lib_header).with_suffix('.md').as_posix()}"


def _header_from_doc_path(doc_path: str) -> str:
    return PurePosixPath(doc_path.removeprefix("library/")).with_suffix(".hpp").as_posix()


def _relative_doc_link(from_doc_path: str, to_doc_path: str) -> str:
    return posixpath.relpath(to_doc_path, start=posixpath.dirname(from_doc_path))


def interface_owner(name: str, meta: dict[str, str]) -> str:
    """Validate the owner of a headerless interface page."""
    owner = meta["library"]
    path = PurePosixPath(owner)
    page = DOCSRC_LIBRARY / f"{name}.md"
    if "parent" in meta or (INCLUDE_ROOT / f"{name}.hpp").exists():
        raise ValueError(f"{page}: an interface page cannot have a header or parent:")
    if (len(path.parts) != 2 or path.parts[0] != name.split("/")[0]
            or path.as_posix() != owner or path.suffix != ".hpp" or is_internal(owner)
            or path.parts[0] == ".." or path.stem == "index"):
        raise ValueError(f"{page}: expected a public library in the same category")
    doc = DOCSRC / _doc_path_from_header(owner)
    if not (INCLUDE_ROOT / owner).is_file() or not doc.is_file() or {"parent", "library"} & read_meta(doc).keys():
        raise ValueError(f"{page}: library '{owner}' must be a top-level library")
    return owner


def insert_parent_library(markdown: str, owner: str, title: str, doc_path: str) -> str:
    """Place the parent link directly after the opening summary paragraph."""
    link = _relative_doc_link(doc_path, _doc_path_from_header(owner))
    lines = markdown.splitlines()
    start = next(i for i, line in enumerate(lines) if line.startswith("# ")) + 2
    end = start
    while end < len(lines) and lines[end].strip() and not lines[end].startswith(("## ", "```")):
        end += 1
    lines[end:end] = ["", "## Parent Library", "", f"- [{title}]({link})"]
    return "\n".join(lines)


def build_interface_sections(owner: str, doc_path: str, verifies: list[DocEntry], selected: str) -> str:
    lines: list[str] = []
    targets = set(selected.split())
    if targets:
        lines.extend(["## Verify", ""])
        for label, path in verifies:
            key = "verify/" + path.removesuffix(".md") + ".cpp"
            if key in targets:
                targets.remove(key)
                lines.append(f"- [{label}](../../verify/{path})")
        if targets:
            raise ValueError(f"{doc_path}: not registered for {owner}: {sorted(targets)}")
        lines.append("")
    lines.extend(_bundled_section(owner))
    return "\n".join(lines)


def _code_sections(lib_header: str) -> list[str]:
    return [
        "## Code",
        "",
        f"Source: `{lib_header}`",
        "",
        "```cpp",
        f'--8<-- "include/{lib_header}"',
        "```",
        "",
        *_bundled_section(lib_header),
    ]


def _bundled_section(lib_header: str) -> list[str]:
    return [
        "## Bundled",
        "",
        "```cpp",
        f'--8<-- "bundled/{lib_header}"',
        "```",
    ]


def build_library_sections(
    lib_header: str,
    current_doc_path: str,
    verifies: list[tuple[str, str]],
    sub_libraries: list[SubLibEntry],
    interface_pages: list[DocEntry],
) -> str:
    """Build managed sections for a top-level library page."""
    lines: list[str] = []

    if sub_libraries:
        lines.extend(["## Sub Libraries", ""])
        for title, doc_path, _ in sub_libraries:
            lines.append(f"- [{title}]({_relative_doc_link(current_doc_path, doc_path)})")
        lines.append("")

    if interface_pages:
        lines.extend(["## Interface Pages", ""])
        for title, doc_path in interface_pages:
            lines.append(f"- [{title}]({_relative_doc_link(current_doc_path, doc_path)})")
        lines.append("")

    if verifies:
        lines.extend(["## Verify", ""])
        for title, doc_path in verifies:
            lines.append(f"- [{title}](../../verify/{doc_path})")
        lines.append("")

    lines.extend(_code_sections(lib_header))
    return "\n".join(lines)


def build_sub_library_sections(lib_header: str) -> str:
    return "\n".join(_code_sections(lib_header))


def scan_library_docs() -> tuple[
    list[LibraryGroup],
    dict[str, str],
    dict[str, list[SubLibEntry]],
    dict[str, str],
    dict[str, tuple[str, str]],
]:
    """Scan docsrc/library/ for .md files.

    Returns:
        groups: top-level library entries grouped by category (sub-libraries excluded)
        titles: hpp path -> title (all libraries including sub-libraries)
        sub_map: parent_hpp -> list of sub-library entries
        parent_of: sub_hpp -> parent_hpp
        interface_pages: doc path -> (owner header, selected verifies)
    """
    groups: dict[str, list[DocEntry]] = defaultdict(list)
    titles: dict[str, str] = {}
    sub_map: dict[str, list[SubLibEntry]] = defaultdict(list)
    parent_of: dict[str, str] = {}
    interface_pages: dict[str, tuple[str, str]] = {}

    for md_path in sorted(DOCSRC_LIBRARY.rglob("*.md")):
        rel = md_path.relative_to(DOCSRC_LIBRARY)
        if is_internal(rel.as_posix()):
            raise ValueError(f"{md_path}: internal headers must not have library pages")
        if md_path.name == "index.md":
            continue
        if len(rel.parts) != 2:
            continue

        category_name = rel.parts[0].replace("_", " ").title()
        title = read_title(md_path)
        doc_path = f"library/{rel.as_posix()}"
        hpp_key = rel.with_suffix(".hpp").as_posix()
        meta = read_meta(md_path)
        if "library" in meta:
            owner = interface_owner(rel.with_suffix("").as_posix(), meta)
            interface_pages[doc_path] = (owner, meta.get("verify", ""))
            groups[category_name].append((title, doc_path))
            continue
        titles[hpp_key] = title
        parent_hpp = meta.get("parent")
        if parent_hpp and is_internal(parent_hpp):
            raise ValueError(f"{md_path}: an internal header cannot be a parent library")
        if parent_hpp and (INCLUDE_ROOT / parent_hpp).exists():
            parent_of[hpp_key] = parent_hpp
            sub_map[parent_hpp].append((title, doc_path, hpp_key))
        else:
            groups[category_name].append((title, doc_path))

    overviews = {
        _doc_path_from_header(owner)
        for owner, _ in interface_pages.values()
        if PurePosixPath(owner).parent.name == PurePosixPath(owner).stem
    }
    catalog = []
    for category, entries in sorted(groups.items()):
        # Only promote the category's namesake when it actually owns interface pages.
        overview = None
        for title, path in entries:
            if path in overviews:
                category, overview = title, path
                break
        entries = [(title, path) for title, path in entries if path != overview]
        entries.sort(key=lambda entry: entry[0].casefold())
        catalog.append(LibraryGroup(category, overview, entries))
    for entries in sub_map.values():
        entries.sort(key=lambda entry: entry[0].casefold())

    return catalog, titles, dict(sub_map), parent_of, interface_pages


def mark_sub_library(markdown: str) -> str:
    """Add the sidebar icon to the frontmatter of a sub-library page (it starts with the frontmatter that holds `parent:`)."""
    opening, rest = markdown.split("\n", 1)
    return f"{opening}\nicon: {SUB_LIBRARY_ICON}\n{rest}"


def build_library_nav(groups: list[LibraryGroup], sub_map: dict[str, list[SubLibEntry]]) -> list:
    """Build the nav of the Library tab: one flat section per category, each sub-library right after its parent."""
    nav: list = [{"Library Top": "library/index.md"}]
    for category_name, overview, entries in groups:
        items: list = []
        if overview:
            items.append({"概要": overview})
            for sub_title, sub_path, _ in sub_map.get(_header_from_doc_path(overview), []):
                items.append({sub_title: sub_path})
        for title, doc_path in entries:
            items.append({title: doc_path})
            for sub_title, sub_doc_path, _ in sub_map.get(_header_from_doc_path(doc_path), []):
                items.append({sub_title: sub_doc_path})
        nav.append({category_name: items})
    return nav


def _index_link(title: str, doc_path: str) -> str:
    return f"[{title}]({doc_path.removeprefix('library/')})"


def _index_item(title: str, doc_path: str, subs: list[SubLibEntry]) -> list[str]:
    """Build one entry of the library index: the link, the summary of the page without its links,
    and the links to its sub-libraries."""
    summary = _SUMMARY_INLINE_RE.sub(lambda m: m.group(1) or m.group(2), read_summary(DOCSRC / doc_path))
    lines = [f"- {_index_link(title, doc_path)}", "", f"    {summary}", ""]
    if subs:
        lines.extend(f"    - {_index_link(sub_title, sub_doc_path)}" for sub_title, sub_doc_path, _ in subs)
        lines.append("")
    return lines


def generate_library_index(groups: list[LibraryGroup], sub_map: dict[str, list[SubLibEntry]]) -> None:
    lines = [
        "# Library Top",
        "",
        GENERATED_COMMENT,
        "",
    ]
    for category_name, overview, entries in groups:
        # css/index.css lays out the lists in .library-index; a sub-library is a link nested in its parent.
        heading = _index_link(category_name, overview) if overview else category_name
        lines.extend([f"## {heading}", ""])
        if overview:
            subs = sub_map.get(_header_from_doc_path(overview), [])
            if subs:
                lines.extend(f"- {_index_link(title, path)}" for title, path, _ in subs)
                lines.append("")
        lines.extend(['<div class="library-index" markdown>', ""])
        for title, doc_path in entries:
            lines.extend(_index_item(title, doc_path, sub_map.get(_header_from_doc_path(doc_path), [])))
        lines.extend(["</div>", ""])

    write_if_changed(DOCSRC_LIBRARY / "index.md", "\n".join(lines).rstrip() + "\n")


def scan_note_docs() -> list[DocEntry]:
    entries: list[DocEntry] = []
    for md_path in sorted(DOCSRC_NOTE.glob("*.md")):
        if md_path.name == "index.md":
            continue
        entries.append((read_title(md_path), f"note/{md_path.name}"))
    return entries


def build_note_nav(entries: list[DocEntry]) -> list:
    nav: list = [{"Note Top": "note/index.md"}]
    for title, doc_path in entries:
        nav.append({title: doc_path})
    return nav


def generate_note_index(entries: list[DocEntry]) -> None:
    lines = [
        "# Note",
        "",
        "いろいろメモ　旧scrapboxに書いてた内容を引っ越し予定",
        "",
        GENERATED_COMMENT,
        "",
    ]
    for title, doc_path in entries:
        lines.append(f"- [{title}]({doc_path.removeprefix('note/')})")
    lines.append("")

    write_if_changed(DOCSRC_NOTE / "index.md", "\n".join(lines).rstrip() + "\n")
