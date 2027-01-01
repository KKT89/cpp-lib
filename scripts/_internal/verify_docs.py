from __future__ import annotations

from collections import defaultdict
from pathlib import Path

from .docs_common import GENERATED_COMMENT, write_if_changed
from .project_paths import DOCSRC, ROOT
from .verify_data import detect_libraries, load_judge_display_names


def _entry_title(key: str, entry: dict) -> str:
    return entry.get("title", Path(key).stem.replace("_", " ").title())


def _verify_doc_path(key: str) -> str:
    return key.removeprefix("verify/").replace(".cpp", ".md")


def _judge_category(key: str) -> str:
    parts = key.removeprefix("verify/").split("/")
    if len(parts) >= 2:
        name = parts[0]
        return load_judge_display_names().get(name, name.replace("_", " ").title())
    return "Other"


def build_verify_nav(status: dict) -> list:
    groups: dict[str, list[tuple[str, str]]] = defaultdict(list)
    for key, entry in sorted(status.items()):
        groups[_judge_category(key)].append((_entry_title(key, entry), "verify/" + _verify_doc_path(key)))

    nav: list = [{"Verify Top": "verify/index.md"}]
    for group_name, entries in sorted(groups.items()):
        nav.append({group_name: [{title: doc_path} for title, doc_path in entries]})
    return nav


def _resolve_libraries(verify_path: Path, parent_of: dict[str, str] | None) -> list[str]:
    libraries = detect_libraries(verify_path) if verify_path.exists() else []
    if not parent_of:
        return libraries
    seen: set[str] = set()
    resolved: list[str] = []
    for lib in libraries:
        canonical = parent_of.get(lib, lib)
        if canonical in seen:
            continue
        seen.add(canonical)
        resolved.append(canonical)
    return resolved


def generate_verify_pages(
    status: dict,
    library_titles: dict[str, str],
    interfaces_by_target: dict[tuple[str, str], list[tuple[str, str]]],
    parent_of: dict[str, str] | None = None,
) -> None:
    for key, entry in status.items():
        out_path = DOCSRC / "verify" / _verify_doc_path(key)
        title = _entry_title(key, entry)
        judge_url = entry.get("judge_url", "")
        cpp_path = ROOT / key
        libraries = _resolve_libraries(cpp_path, parent_of)

        lines = [f"# {title}", "", GENERATED_COMMENT, ""]

        if libraries:
            lines.extend(["## Target Library", ""])
            for lib in libraries:
                lib_name = library_titles.get(lib, Path(lib).stem.replace("_", " ").title())
                target = f"- [{lib_name}](../../library/{lib.replace('.hpp', '.md')})"
                interfaces = interfaces_by_target.get((key, lib), [])
                if interfaces:
                    target += " › " + "・".join(f"[{name}](../../{path})" for name, path in interfaces)
                lines.append(target)
            lines.append("")

        if judge_url:
            lines.extend(["## Judge", "", f"- [{title}]({judge_url})", ""])

        lines.extend(
            [
                "## Verify Code",
                "",
                f"Source: `{key}`",
                "",
                "```cpp",
                f'--8<-- "bundled/{key}"',
                "```",
            ]
        )

        write_if_changed(out_path, "\n".join(lines).rstrip() + "\n")


def generate_verify_index(status: dict, stale_keys: set[str]) -> None:
    stale_lines: list[str] = []
    group_lines: dict[str, list[str]] = defaultdict(list)
    for category, key in sorted((_judge_category(key), key) for key in status):
        entry = status[key]
        link = f"[{_entry_title(key, entry)}]({_verify_doc_path(key)})"
        date = entry.get("verified_at", "")[:10]
        if not (ROOT / key).exists():
            group_lines[category].append(f"- ❓ {link}")
        elif key in stale_keys:
            stale_lines.append(f"- ⚠️ {link} — {date}")
        else:
            group_lines[category].append(f"- ✅ {link} — {date}")

    lines = ["# Verify Top", "", GENERATED_COMMENT, ""]
    if stale_lines:
        lines.extend(["## Stale", "", *stale_lines, ""])
    for category, entries in group_lines.items():
        lines.extend([f"## {category}", "", *entries, ""])

    write_if_changed(DOCSRC / "verify" / "index.md", "\n".join(lines).rstrip() + "\n")


def build_verify_map(
    status: dict,
    parent_of: dict[str, str] | None = None,
) -> dict[str, list[tuple[str, str]]]:
    lib_to_verifies: dict[str, list[tuple[str, str]]] = defaultdict(list)
    for key, entry in sorted(status.items()):
        cpp_path = ROOT / key
        libraries = _resolve_libraries(cpp_path, parent_of)
        for lib in libraries:
            lib_to_verifies[lib].append((_entry_title(key, entry), _verify_doc_path(key)))
    return lib_to_verifies
