#!/usr/bin/env python3
"""Bundle main.cpp with cpp-lib headers into a single submission file."""
from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path

from bundle_header import bundle
from generate_all import generate_all
from prune import submission


def copy_to_clipboard(text: str) -> bool:
    """Try to copy text to clipboard. Returns True on success."""
    commands = [
        (["clip.exe"], "utf-16le"),                        # WSL2 / Windows
        (["xclip", "-selection", "clipboard"], "utf-8"),   # Linux X11
        (["xsel", "--clipboard", "--input"], "utf-8"),     # Linux X11
        (["wl-copy"], "utf-8"),                            # Wayland
        (["pbcopy"], "utf-8"),                             # macOS
    ]
    for cmd, encoding in commands:
        try:
            subprocess.run(
                cmd,
                input=text.encode(encoding),
                check=True,
                capture_output=True,
            )
            return True
        except (FileNotFoundError, subprocess.CalledProcessError):
            continue
    return False


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Write submit.cpp and copy it to the clipboard. Trim umbrella includes by default."
    )
    parser.add_argument(
        "input",
        nargs="?",
        type=Path,
        default=Path("main.cpp"),
        help="entry .cpp file (default: main.cpp)",
    )
    parser.add_argument("--full", action="store_true", help="expand all headers without a syntax check")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    output = Path("submit.cpp")

    try:
        if args.input.resolve() == output.resolve():
            raise ValueError("input and output must differ")
        generate_all()
        build = bundle if args.full else submission
        text = build(args.input)
        output.write_text(text, encoding="utf-8")
    except (OSError, ValueError) as e:
        print(e, file=sys.stderr)
        return 1

    print(f"Bundled: {args.input} -> {output}")

    if copy_to_clipboard(text):
        print("Copied to clipboard.")
    else:
        print("(clipboard unavailable)", file=sys.stderr)

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
