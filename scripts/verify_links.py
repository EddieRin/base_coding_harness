#!/usr/bin/env python3
"""Verify relative Markdown links inside the repository."""

from __future__ import annotations

import re
import sys
from pathlib import Path


LINK_RE = re.compile(r"\[[^\]]+\]\(([^)]+)\)")
IGNORED_PREFIXES = ("http://", "https://", "mailto:", "#")


def iter_links(text: str) -> list[str]:
    return [match.group(1).strip() for match in LINK_RE.finditer(text)]


def is_ignored(target: str) -> bool:
    return target.startswith(IGNORED_PREFIXES)


def main() -> int:
    repo_root = Path(__file__).resolve().parent.parent
    failures: list[str] = []

    for path in sorted(repo_root.rglob("*.md")):
        text = path.read_text(encoding="utf-8")
        for link in iter_links(text):
            if is_ignored(link):
                continue
            cleaned = link.strip("<>")
            relative = cleaned.split("#", 1)[0]
            if not relative:
                continue
            target = (path.parent / relative).resolve()
            if not target.exists():
                failures.append(
                    f"{path.relative_to(repo_root)} -> {link} (resolved to {target.relative_to(repo_root.parent)})"
                )

    if failures:
        print("Broken Markdown links found:")
        for failure in failures:
            print(f"- {failure}")
        return 1

    print("All Markdown links are valid.")
    return 0


if __name__ == "__main__":
    sys.exit(main())

