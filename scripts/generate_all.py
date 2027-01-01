"""Generate extensionless umbrella headers for public libraries."""
import argparse
from pathlib import Path

from _internal.docs_common import read_meta
from _internal.project_paths import DOCSRC_LIBRARY, INCLUDE_ROOT, is_internal


def sub_libraries() -> set[Path]:
    return {
        INCLUDE_ROOT / page.relative_to(DOCSRC_LIBRARY).with_suffix(".hpp")
        for page in DOCSRC_LIBRARY.glob("*/*.md")
        if "parent" in read_meta(page)
    }


def render(paths: list[Path]) -> str:
    includes = [f'#include "{path.relative_to(INCLUDE_ROOT).as_posix()}"' for path in paths]
    return "\n".join(["#pragma once", "", *includes, ""])


def generate_all() -> None:
    subs = sub_libraries()
    expected = {}
    for directory in sorted(INCLUDE_ROOT.iterdir()):
        if not directory.is_dir() or is_internal(directory.name):
            continue
        headers = sorted(set(directory.glob("*.hpp")) - subs)
        if headers:
            expected[directory / "all"] = render(headers)
    expected[INCLUDE_ROOT / "all"] = render(list(expected))

    stale = set(INCLUDE_ROOT.glob("*/all")) - expected.keys()
    for path, content in expected.items():
        if not path.exists() or path.read_text(encoding="utf-8") != content:
            path.write_text(content, encoding="utf-8")
    for path in stale:
        path.unlink()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--list-subs", action="store_true")
    if parser.parse_args().list_subs:
        for header in sorted(sub_libraries()):
            print(header.relative_to(INCLUDE_ROOT).as_posix())
    else:
        generate_all()
