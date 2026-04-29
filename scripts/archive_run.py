#!/usr/bin/env python3
"""Archive a run directory into .harness/archive."""

from __future__ import annotations

import argparse
import re
import shutil
import sys
from datetime import datetime, timezone
from pathlib import Path


def slugify(value: str) -> str:
    return re.sub(r"[^A-Za-z0-9._-]+", "-", value).strip("-") or "archive"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--name", required=True, help="Run directory name")
    parser.add_argument("--label", required=False, help="Archive label")
    parser.add_argument(
        "--delete-source",
        action="store_true",
        help="Delete the source run after archiving",
    )
    args = parser.parse_args()

    repo_root = Path(__file__).resolve().parent.parent
    run_dir = repo_root / ".harness/runs" / args.name
    archive_root = repo_root / ".harness/archive"

    if not run_dir.is_dir():
        print(f"Run does not exist: {run_dir}", file=sys.stderr)
        return 1

    archive_root.mkdir(parents=True, exist_ok=True)
    label = slugify(args.label or args.name)
    timestamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    archive_dir = archive_root / f"{timestamp}-{label}"

    shutil.copytree(run_dir, archive_dir)
    if args.delete_source:
        shutil.rmtree(run_dir)

    print(f"Archived run to: {archive_dir}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

