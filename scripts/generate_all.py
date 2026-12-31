"""Generate extensionless umbrella headers for public libraries."""
from pathlib import Path

from _internal.project_paths import INCLUDE_ROOT, is_internal


def render(paths: list[Path]) -> str:
    includes = [f'#include "{path.relative_to(INCLUDE_ROOT).as_posix()}"' for path in paths]
    return "\n".join(["#pragma once", "", *includes, ""])


def generate_all() -> None:
    expected = {}
    for directory in sorted(INCLUDE_ROOT.iterdir()):
        if not directory.is_dir() or is_internal(directory.name):
            continue
        headers = sorted(directory.glob("*.hpp"))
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
    generate_all()
