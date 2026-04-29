#!/usr/bin/env python3
"""Create a new run directory from templates/run."""

from __future__ import annotations

import argparse
import shutil
import sys
from datetime import datetime, timezone
from pathlib import Path


def copy_run_template(template_dir: Path, target_dir: Path, run_name: str) -> None:
    timestamp = datetime.now(timezone.utc).isoformat()
    for source in sorted(template_dir.iterdir()):
        destination = target_dir / source.name
        shutil.copy2(source, destination)
        if destination.suffix in {".md", ".json"}:
            text = destination.read_text(encoding="utf-8")
            text = text.replace("<run-id>", run_name).replace("<timestamp>", timestamp)
            destination.write_text(text, encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--name", required=True, help="Run directory name")
    args = parser.parse_args()

    repo_root = Path(__file__).resolve().parent.parent
    template_dir = repo_root / "templates/run"
    runs_root = repo_root / ".harness/runs"
    target_dir = runs_root / args.name

    if not template_dir.is_dir():
        print("Missing templates/run directory.", file=sys.stderr)
        return 1
    if target_dir.exists():
        print(f"Run already exists: {target_dir}", file=sys.stderr)
        return 1

    target_dir.mkdir(parents=True, exist_ok=False)
    copy_run_template(template_dir, target_dir, args.name)

    print(f"Created run: {target_dir}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

