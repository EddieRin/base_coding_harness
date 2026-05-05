#!/usr/bin/env python3
"""Create a new run directory from templates/run."""

from __future__ import annotations

import argparse
import json
import shutil
import sys
from datetime import datetime, timezone
from pathlib import Path


PHASE_DIRECTORIES = [
    "requirements",
    "prototype",
    "tech_design",
    "development",
    "integration",
    "verification",
    "delivery",
]


def copy_run_template(template_dir: Path, target_dir: Path, run_name: str) -> None:
    timestamp = datetime.now(timezone.utc).isoformat()
    shutil.copytree(template_dir, target_dir)
    for destination in sorted(target_dir.rglob("*")):
        if destination.is_file() and destination.suffix in {".md", ".json"}:
            text = destination.read_text(encoding="utf-8")
            text = text.replace("<run-id>", run_name).replace("<timestamp>", timestamp)
            destination.write_text(text, encoding="utf-8")


def list_available_profiles(profiles_dir: Path) -> list[str]:
    if not profiles_dir.is_dir():
        return []
    return sorted(
        path.stem
        for path in profiles_dir.glob("*.yaml")
        if path.is_file() and path.stem.lower() != "readme"
    )


def update_state_profile(state_path: Path, profile: str) -> None:
    payload = json.loads(state_path.read_text(encoding="utf-8"))
    payload["active_phase_profile"] = profile
    state_path.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")


def ensure_phase_directories(target_dir: Path) -> None:
    for name in PHASE_DIRECTORIES:
        (target_dir / name).mkdir(parents=True, exist_ok=True)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--name", required=True, help="Run directory name")
    parser.add_argument("--profile", default="default", help="Phase profile name")
    args = parser.parse_args()

    repo_root = Path(__file__).resolve().parent.parent
    template_dir = repo_root / "templates/run"
    profiles_dir = repo_root / ".harness/phase_profiles"
    runs_root = repo_root / ".harness/runs"
    target_dir = runs_root / args.name
    available_profiles = list_available_profiles(profiles_dir)

    if not template_dir.is_dir():
        print("Missing templates/run directory.", file=sys.stderr)
        return 1
    if not profiles_dir.is_dir():
        print("Missing .harness/phase_profiles directory.", file=sys.stderr)
        return 1
    if args.profile not in available_profiles:
        available = ", ".join(available_profiles) if available_profiles else "<none>"
        print(
            f"Unknown profile `{args.profile}`. Available profiles: {available}",
            file=sys.stderr,
        )
        return 1
    if target_dir.exists():
        print(f"Run already exists: {target_dir}", file=sys.stderr)
        return 1

    copy_run_template(template_dir, target_dir, args.name)
    ensure_phase_directories(target_dir)
    update_state_profile(target_dir / "state.json", args.profile)

    print(f"Created run: {target_dir}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
