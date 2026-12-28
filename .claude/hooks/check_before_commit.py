"""PreToolUse hook for Claude Code: run scripts/check.py before 'git commit' and block the commit when it fails."""
from __future__ import annotations

import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def is_git_commit(command: str) -> bool:
    for segment in re.split(r"&&|\|\||[;|\n]", command):
        words = segment.split()
        while words and re.fullmatch(r"\w+=\S*", words[0]):  # VAR=value prefixes
            words.pop(0)
        if words[:1] != ["git"]:
            continue
        args = iter(words[1:])
        for word in args:
            if word in ("-C", "-c"):  # options that take a value
                next(args, None)
            elif not word.startswith("-"):
                if word == "commit":
                    return True
                break
    return False


def main() -> int:
    command = json.load(sys.stdin).get("tool_input", {}).get("command", "")
    if not is_git_commit(command):
        return 0

    result = subprocess.run([sys.executable, "scripts/check.py"], cwd=ROOT, capture_output=True, text=True)
    if result.returncode == 0:
        return 0
    print("scripts/check.py failed, so the commit is blocked. Fix the errors below and commit again.", file=sys.stderr)
    print((result.stdout + result.stderr).rstrip(), file=sys.stderr)
    return 2  # exit code 2 blocks the tool call and passes stderr to Claude


if __name__ == "__main__":
    raise SystemExit(main())
