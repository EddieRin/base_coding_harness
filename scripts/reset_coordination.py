#!/usr/bin/env python3
"""Update a run state file while enforcing docs-first phase gates."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from harness_run_validation import (
    CURRENT_ROLES,
    DOCS_REVIEW_STATES,
    EXECUTION_READY_STATES,
    PHASE_STATES,
    PROJECT_PHASES,
    PROJECT_PHASE_GATE_MAP,
    READY_GATES,
    REVIEWABLE_PLAN_STATUSES,
    normalize_plan_status,
    validate_run_directory,
)


def load_state(state_path: Path, profile: str) -> dict[str, object]:
    if state_path.is_file():
        try:
            payload = json.loads(state_path.read_text(encoding="utf-8"))
        except json.JSONDecodeError as exc:
            raise ValueError(f"Invalid JSON in {state_path}: {exc}") from exc
        if not isinstance(payload, dict):
            raise ValueError(f"state.json must contain a JSON object: {state_path}")
        return payload

    return {
        "project_phase": "REQUIREMENTS",
        "phase_state": "INTAKE",
        "current_role": "planner",
        "current_task_id": None,
        "active_phase_profile": profile,
        "last_gate": None,
        "last_verdict": None,
        "retry_count": 0,
        "blocked": False,
        "block_reason": None,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--name", required=True, help="Run directory name")
    parser.add_argument("--project-phase", help="project_phase value to set")
    parser.add_argument("--phase-state", help="phase_state value to set")
    parser.add_argument("--phase", help="Legacy alias for --phase-state")
    parser.add_argument("--role", help="current_role value to set")
    parser.add_argument("--profile", help="active_phase_profile value to set")
    parser.add_argument("--task-id", help="current_task_id value to set")
    parser.add_argument("--gate", help="last_gate value to set")
    parser.add_argument("--verdict", help="last_verdict value to set")
    parser.add_argument("--blocked", action="store_true", help="Mark the run blocked")
    parser.add_argument("--unblock", action="store_true", help="Clear blocked status")
    parser.add_argument("--block-reason", help="block_reason value to set")
    parser.add_argument(
        "--increment-retry",
        action="store_true",
        help="Increment retry_count by one after the update",
    )
    args = parser.parse_args()

    if args.blocked and args.unblock:
        print("Use either --blocked or --unblock, not both.", file=sys.stderr)
        return 1

    phase_state = args.phase_state or args.phase
    if phase_state and phase_state not in PHASE_STATES:
        known = ", ".join(sorted(PHASE_STATES))
        print(f"Invalid phase_state `{phase_state}`. Expected one of: {known}", file=sys.stderr)
        return 1
    if args.project_phase and args.project_phase not in PROJECT_PHASES:
        known = ", ".join(sorted(PROJECT_PHASES))
        print(f"Invalid project_phase `{args.project_phase}`. Expected one of: {known}", file=sys.stderr)
        return 1
    if args.role and args.role not in CURRENT_ROLES:
        known = ", ".join(sorted(CURRENT_ROLES))
        print(f"Invalid current_role `{args.role}`. Expected one of: {known}", file=sys.stderr)
        return 1
    if args.gate and args.gate not in READY_GATES:
        known = ", ".join(sorted(READY_GATES))
        print(f"Invalid gate `{args.gate}`. Expected one of: {known}", file=sys.stderr)
        return 1
    if args.verdict and args.verdict not in {"passed", "failed", "skipped", "blocked"}:
        print("Invalid verdict. Expected one of: passed, failed, skipped, blocked", file=sys.stderr)
        return 1

    repo_root = Path(__file__).resolve().parent.parent
    run_dir = repo_root / ".harness/runs" / args.name
    state_path = run_dir / "state.json"
    run_dir.mkdir(parents=True, exist_ok=True)

    try:
        state = load_state(state_path, args.profile or "default")
    except ValueError as exc:
        print(str(exc), file=sys.stderr)
        return 1

    result = validate_run_directory(run_dir, strict_gate=True)
    target_phase_state = phase_state or str(state.get("phase_state", "INTAKE"))
    if target_phase_state in DOCS_REVIEW_STATES and not result.docs_ready:
        print(
            f"Cannot move `{args.name}` to phase_state `{target_phase_state}`. Docs-first review gate is not ready.",
            file=sys.stderr,
        )
        for item in result.gate_errors or result.errors:
            print(f"- {item}", file=sys.stderr)
        return 1
    if target_phase_state in DOCS_REVIEW_STATES and normalize_plan_status(result.plan.get("status")) not in REVIEWABLE_PLAN_STATUSES:
        print(
            f"Cannot move `{args.name}` to phase_state `{target_phase_state}`. plan.json status must be in_review or later.",
            file=sys.stderr,
        )
        return 1
    if target_phase_state in EXECUTION_READY_STATES and not result.execution_ready:
        print(
            f"Cannot move `{args.name}` to phase_state `{target_phase_state}`. Docs-first execution gate has not passed.",
            file=sys.stderr,
        )
        for item in result.gate_errors or result.errors:
            print(f"- {item}", file=sys.stderr)
        return 1

    if args.project_phase:
        state["project_phase"] = args.project_phase
    if phase_state:
        state["phase_state"] = phase_state
    if args.role:
        state["current_role"] = args.role
    if args.profile:
        state["active_phase_profile"] = args.profile
    if args.task_id is not None:
        state["current_task_id"] = args.task_id
    if args.gate:
        state["last_gate"] = args.gate
    if args.verdict:
        state["last_verdict"] = args.verdict
    if args.increment_retry:
        state["retry_count"] = int(state.get("retry_count", 0)) + 1

    if args.blocked:
        state["blocked"] = True
        state["phase_state"] = "BLOCKED"
        state["last_verdict"] = "blocked"
        state["block_reason"] = args.block_reason or state.get("block_reason")
    elif args.unblock:
        state["blocked"] = False
        state["block_reason"] = None
        if state.get("phase_state") == "BLOCKED":
            state["phase_state"] = phase_state or "INTAKE"
    elif args.block_reason is not None:
        state["block_reason"] = args.block_reason

    current_project_phase = str(state.get("project_phase", "REQUIREMENTS"))
    current_phase_state = str(state.get("phase_state", "INTAKE"))
    if current_phase_state == "READY_GATE" and state.get("last_gate") is None:
        expected_gate = PROJECT_PHASE_GATE_MAP.get(current_project_phase)
        if expected_gate:
            state["last_gate"] = expected_gate

    state_path.write_text(json.dumps(state, indent=2) + "\n", encoding="utf-8")
    print(f"Reset coordination state: {state_path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
