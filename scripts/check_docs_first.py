#!/usr/bin/env python3
"""Validate docs-first execution readiness for harness runs."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from harness_run_validation import collect_run_dirs, validate_run_directory


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--name", help="Validate a single run by directory name")
    args = parser.parse_args()

    repo_root = Path(__file__).resolve().parent.parent
    runs_root = repo_root / ".harness/runs"

    if args.name:
        run_dirs = [runs_root / args.name]
    else:
        run_dirs = collect_run_dirs(runs_root)

    failures: list[str] = []
    checked = 0

    for run_dir in run_dirs:
        if not run_dir.is_dir():
            failures.append(f"Missing run directory: {run_dir.name}")
            continue
        checked += 1
        failures.extend(validate_run_directory(run_dir, strict_gate=True).errors)

    if failures:
        print("Docs-first check failed:")
        for failure in failures:
            print(f"- {failure}")
        return 1

    if args.name:
        print(f"Docs-first check passed for run: {args.name}")
    else:
        print(f"Docs-first check passed for {checked} run(s).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
