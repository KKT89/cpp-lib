from __future__ import annotations

import re
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
SCRIPTS_ROOT = ROOT / "scripts"
INCLUDE_ROOT = ROOT / "include"
BUNDLE_ROOT = ROOT / "bundled"
VERIFY_ROOT = ROOT / "verify"
DOCSRC = ROOT / "docsrc"
DOCSRC_LIBRARY = DOCSRC / "library"
DOCSRC_NOTE = DOCSRC / "note"
STATUS_PATH = VERIFY_ROOT / "status.json"
JUDGES_PATH = VERIFY_ROOT / "judges.json"


def is_internal(path: str) -> bool:
    """Paths relative to include/ or docsrc/library/ share the same reserved category."""
    return Path(path).parts[:1] == ("internal",)


def mkdocs_setting(key: str) -> str:
    """Return a top-level value of mkdocs.yml, such as site_url or repo_url."""
    config = (ROOT / "mkdocs.yml").read_text(encoding="utf-8")
    return re.search(rf"^{key}:\s*(\S+)", config, re.MULTILINE).group(1)
