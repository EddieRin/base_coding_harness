#!/usr/bin/env python3
"""Reset a run state file without deleting user-authored content."""

from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime, timezone
from pathlib import Path


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--name", required=True, help="Run directory name")
    parser.add_argument("--phase", required=True, help="Phase to set in state.json")
    args = parser.parse_args()

    repo_root = Path(__file__).resolve().parent.parent
    state_path = repo_root / ".harness/runs" / args.name / "state.json"
    state_path.parent.mkdir(parents=True, exist_ok=True)

    state: dict[str, object]
    if state_path.is_file():
        try:
            state = json.loads(state_path.read_text(encoding="utf-8"))
        except json.JSONDecodeError as exc:
            print(f"Invalid JSON in {state_path}: {exc}", file=sys.stderr)
            return 1
    else:
        state = {"run_id": args.name, "notes": []}

    state["run_id"] = args.name
    state["phase"] = args.phase
    state["status"] = "open"
    state["active_task"] = None
    state["updated_at"] = datetime.now(timezone.utc).isoformat()
    state.setdefault("notes", [])

    state_path.write_text(json.dumps(state, indent=2) + "\n", encoding="utf-8")
    print(f"Reset coordination state: {state_path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

