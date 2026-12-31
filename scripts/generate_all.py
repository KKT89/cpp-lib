"""Generate extensionless umbrella headers for public libraries."""
import argparse
from pathlib import Path

from _internal.project_paths import INCLUDE_ROOT, is_internal


def render(paths: list[Path]) -> str:
    includes = [f'#include "{path.relative_to(INCLUDE_ROOT).as_posix()}"' for path in paths]
    return "\n".join(["#pragma once", "", *includes, ""])


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()

    expected = {}
    for directory in sorted(INCLUDE_ROOT.iterdir()):
        if not directory.is_dir() or is_internal(directory.name):
            continue
        headers = sorted(directory.glob("*.hpp"))
        if headers:
            expected[directory / "all"] = render(headers)
    expected[INCLUDE_ROOT / "all"] = render(list(expected))

    stale = set(INCLUDE_ROOT.glob("*/all")) - expected.keys()
    changed = {path for path, content in expected.items()
               if not path.exists() or path.read_text(encoding="utf-8") != content}
    if args.check:
        if changed or stale:
            raise SystemExit("Umbrella headers are out of date. Run make generate-all.")
        return
    for path in changed:
        path.write_text(expected[path], encoding="utf-8")
    for path in stale:
        path.unlink()


if __name__ == "__main__":
    main()
