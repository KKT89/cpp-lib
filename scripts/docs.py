#!/usr/bin/env python3
"""Build the documentation site with Zensical.

  build   generate the sources, then write the site to site/ (a broken link or anchor fails the build)
  serve   generate the sources, start the preview server, and generate again when a source file changes

Zensical runs no hooks, so this script prepares everything first: the index and Verify pages in docsrc/,
the bundled code in bundled/, and .docs/. Zensical reads .docs/: a copy of docsrc/ with the nav, with
the managed sections at the end of each library page, and with the sidebar icon of each sub-library page.

Arguments after the command go to Zensical (for example: serve --open).
"""
from __future__ import annotations

import argparse
import json
import signal
import subprocess
import sys
import time
from pathlib import Path

from bundle_header import bundle
from _internal.docs_catalog import (
    build_library_nav,
    build_library_sections,
    build_note_nav,
    build_interface_sections,
    build_sub_library_sections,
    check_sections,
    generate_library_index,
    generate_note_index,
    insert_parent_library,
    mark_sub_library,
    scan_library_docs,
    scan_note_docs,
)
from _internal.docs_common import write_if_changed
from _internal.project_paths import BUNDLE_ROOT, DOCSRC, INCLUDE_ROOT, ROOT, VERIFY_ROOT
from _internal.verify_data import load_status, report_verify_status
from _internal.verify_docs import (
    build_verify_map,
    build_verify_nav,
    generate_verify_index,
    generate_verify_pages,
)

STAGE = ROOT / ".docs"  # docs_dir in mkdocs.yml
WATCHED = (DOCSRC, INCLUDE_ROOT, VERIFY_ROOT)


def _bundle_generated_sources() -> None:
    for path in INCLUDE_ROOT.rglob("*.hpp"):
        write_if_changed(BUNDLE_ROOT / path.relative_to(INCLUDE_ROOT), bundle(path))
    for path in VERIFY_ROOT.rglob("*.cpp"):
        write_if_changed(BUNDLE_ROOT / path.relative_to(ROOT), bundle(path, [INCLUDE_ROOT, VERIFY_ROOT, ROOT]))


def _sync_stage(files: dict[str, bytes]) -> None:
    """Make .docs/ hold exactly the given files. Unchanged files keep their timestamps."""
    for path in sorted(STAGE.rglob("*"), reverse=True):  # children first, so that emptied directories go too
        if path.is_dir():
            if not any(path.iterdir()):
                path.rmdir()
        elif path.relative_to(STAGE).as_posix() not in files:
            path.unlink()

    for rel, data in files.items():
        path = STAGE / rel
        if path.is_file() and path.read_bytes() == data:
            continue
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)


def generate() -> None:
    """Write everything that Zensical reads."""
    library_groups, library_titles, sub_library_map, parent_of, interface_pages = scan_library_docs()
    interfaces_by_header = {}
    interfaces_by_target = {}
    for group in library_groups:
        for title, path in group.entries:
            if path in interface_pages:
                owner, selected = interface_pages[path]
                interfaces_by_header.setdefault(owner, []).append((title, path))
                for key in set(selected.split()):
                    interfaces_by_target.setdefault((key, owner), []).append((title, path))
    note_entries = scan_note_docs()
    status = load_status()
    stale = report_verify_status(status, sys.stderr)

    generate_library_index(library_groups, sub_library_map)
    generate_note_index(note_entries)
    _bundle_generated_sources()
    generate_verify_pages(status, library_titles, interfaces_by_target, parent_of)
    generate_verify_index(status, {key for key, _ in stale})
    verify_map = build_verify_map(status, parent_of)

    nav = [
        {"Library": build_library_nav(library_groups, sub_library_map)},
        {"Verify": build_verify_nav(status)},
        {"Note": build_note_nav(note_entries)},
    ]
    # The awesome-nav plugin reads the nav from this file. JSON is valid YAML.
    files = {".nav.yml": (json.dumps({"nav": nav}, ensure_ascii=False, indent=2) + "\n").encode("utf-8")}

    for path in DOCSRC.rglob("*"):
        if not path.is_file():
            continue
        src_path = path.relative_to(DOCSRC).as_posix()
        files[src_path] = path.read_bytes()

        # A library page gets its managed sections.
        lib_header = src_path.removeprefix("library/").removesuffix(".md") + ".hpp"
        if src_path in interface_pages:
            parent_hpp, selected = interface_pages[src_path]
            sections = build_interface_sections(parent_hpp, src_path, verify_map.get(parent_hpp, []), selected)
        elif not (src_path.startswith("library/") and src_path.endswith(".md") and (INCLUDE_ROOT / lib_header).exists()):
            continue
        elif lib_header in parent_of:
            parent_hpp = parent_of[lib_header]
            sections = build_sub_library_sections(lib_header)
        else:
            parent_hpp = None
            sections = build_library_sections(
                lib_header,
                src_path,
                verify_map.get(lib_header, []),
                sub_library_map.get(lib_header, []),
                interfaces_by_header.get(lib_header, []),
            )
        markdown = files[src_path].decode("utf-8")
        if parent_hpp:
            parent_title = library_titles.get(parent_hpp, parent_hpp)
            markdown = insert_parent_library(markdown, parent_hpp, parent_title, src_path)
            if lib_header in parent_of:
                markdown = mark_sub_library(markdown)
        page = (markdown.rstrip() + "\n\n" + sections).rstrip() + "\n"
        errors = check_sections(src_path, page.splitlines(), source=False)
        if errors:
            raise ValueError("\n".join(errors))
        files[src_path] = page.encode("utf-8")

    _sync_stage(files)


def _zensical(command: str, args: list[str]) -> list[str]:
    return [sys.executable, "-m", "zensical", command, *args]


def cmd_build(args: list[str]) -> int:
    generate()
    return subprocess.run(_zensical("build", args), cwd=ROOT).returncode


def _source_state() -> dict[Path, int]:
    return {path: path.stat().st_mtime_ns for root in WATCHED for path in root.rglob("*") if path.is_file()}


def cmd_serve(args: list[str]) -> int:
    generate()
    state = _source_state()
    server = subprocess.Popen(_zensical("serve", args), cwd=ROOT)
    signal.signal(signal.SIGTERM, lambda *_: sys.exit(1))  # so that `kill` stops the server as well
    try:
        while server.poll() is None:
            time.sleep(0.5)
            try:
                current = _source_state()
                if current == state:
                    continue
                state = current  # a failure is not retried until the sources change again
                generate()
                state = _source_state()  # generate() writes into docsrc/, so read the state again
            except Exception as exc:  # a half-saved file must not stop the preview
                print(f"[docs] {type(exc).__name__}: {exc}", file=sys.stderr)
    except KeyboardInterrupt:
        pass
    finally:
        server.terminate()
    return server.wait()


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("command", choices=["build", "serve"])
    args, zensical_args = parser.parse_known_args()

    if args.command == "build":
        return cmd_build(zensical_args)
    return cmd_serve(zensical_args)


if __name__ == "__main__":
    raise SystemExit(main())
