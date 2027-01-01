"""Select headers reached through cpp-lib umbrella includes."""
from __future__ import annotations

import os
from pathlib import Path
import re
import subprocess
import sys

from bundle_header import _expanded, bundle


def symbols(header: Path) -> set[str]:
    # Public declarations start at column zero. Ignore helpers in private namespaces.
    names = set()
    private = False
    for line in header.read_text(encoding="utf-8").splitlines():
        if private:
            private = not line.startswith("} // namespace ")
            continue
        if match := re.match(r"(?:namespace|class|struct|using) (\w+)", line):
            name = match[1]
            private = line.startswith("namespace ") and name.endswith("_internal")
            if not private:
                names.add(name)
        elif match := re.match(r"\w[^({;]*?\s(\w+)\(", line):
            names.add(match[1])
    return names


def check(source: str) -> subprocess.CompletedProcess:
    return subprocess.run(
        [os.environ.get("CXX", "g++"), "-std=c++20", "-fsyntax-only", "-x", "c++", "-"],
        input=source.encode(), stderr=subprocess.PIPE,
    )


def submission(path: Path, dirs: list[Path]) -> str:
    headers: set[Path] = set()

    def collect(header: Path) -> bool:
        headers.add(header)
        return True

    # Follow explicit includes first, including those in local helper files.
    lines = _expanded(path, dirs, collect)
    if not headers:
        return bundle(path, dirs)
    used = set(re.findall(r"\w+", "\n".join(line for kind, line in lines if kind == "code")))
    skip = frozenset(h for h in headers if (names := symbols(h)) and names.isdisjoint(used))
    source = bundle(path, dirs, skip=skip.__contains__)
    if check(source).returncode == 0:
        return source

    print("Pruned code failed syntax check. Trying full bundle.", file=sys.stderr)
    full = bundle(path, dirs)
    result = check(full)
    if result.returncode:
        raise ValueError(result.stderr.decode(errors="replace"))
    return full
