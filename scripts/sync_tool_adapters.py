#!/usr/bin/env python3
"""Check whether adapter entry points reference the shared harness tool contract."""

from __future__ import annotations

import sys
from pathlib import Path


REQUIRED_REFERENCES = {
    "CLAUDE.md": ["AGENTS.md", ".harness/tools/allowed_tools.md"],
    ".codex/README.md": [".harness/protocol.md", ".harness/tools/allowed_tools.md"],
    ".claude/README.md": [".harness/protocol.md", ".harness/tools/allowed_tools.md"],
    ".cursor/rules/harness.mdc": [".harness/protocol.md", ".harness/tools/allowed_tools.md"],
}


def main() -> int:
    repo_root = Path(__file__).resolve().parent.parent
    failures: list[str] = []

    for relative, refs in REQUIRED_REFERENCES.items():
        path = repo_root / relative
        if not path.is_file():
            failures.append(f"Missing file: {relative}")
            continue
        text = path.read_text(encoding="utf-8")
        for ref in refs:
            if ref not in text:
                failures.append(f"{relative} is missing reference: {ref}")

    if failures:
        print("Adapter sync check failed:")
        for failure in failures:
            print(f"- {failure}")
        return 1

    print("Adapter sync check passed.")
    return 0


if __name__ == "__main__":
    sys.exit(main())

