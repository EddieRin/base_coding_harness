#!/usr/bin/env python3
"""Shared docs-first run validation helpers for the Coding Harness."""

from __future__ import annotations

import json
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Any


PROJECT_PHASES = {
    "REQUIREMENTS",
    "PROTOTYPE_DESIGN",
    "TECH_DESIGN",
    "DEVELOPMENT",
    "INTEGRATION",
    "VERIFICATION",
    "DELIVERY",
    "RETROSPECTIVE",
    "ARCHIVE",
}
PHASE_STATES = {
    "INTAKE",
    "CONTEXT_GATHERING",
    "PLANNING",
    "PLAN_REVIEW",
    "EXECUTION",
    "SELF_VERIFICATION",
    "REVIEW",
    "FIX_ITERATION",
    "READY_GATE",
    "DONE",
    "BLOCKED",
}
READY_GATES = {
    "REQUIREMENTS_READY_GATE",
    "PROTOTYPE_READY_GATE",
    "TECH_DESIGN_READY_GATE",
    "DEVELOPMENT_READY_GATE",
    "INTEGRATION_READY_GATE",
    "VERIFICATION_READY_GATE",
    "DELIVERY_READY_GATE",
}
PROJECT_PHASE_GATE_MAP = {
    "REQUIREMENTS": "REQUIREMENTS_READY_GATE",
    "PROTOTYPE_DESIGN": "PROTOTYPE_READY_GATE",
    "TECH_DESIGN": "TECH_DESIGN_READY_GATE",
    "DEVELOPMENT": "DEVELOPMENT_READY_GATE",
    "INTEGRATION": "INTEGRATION_READY_GATE",
    "VERIFICATION": "VERIFICATION_READY_GATE",
    "DELIVERY": "DELIVERY_READY_GATE",
}
CURRENT_ROLES = {
    "planner",
    "executor",
    "reviewer",
    "archivist",
    "bootstrapper",
    "tool-governor",
}
LAST_VERDICTS = {
    "passed",
    "failed",
    "skipped",
    "blocked",
}
DOCS_REVIEW_STATES = {
    "PLAN_REVIEW",
}
EXECUTION_READY_STATES = {
    "EXECUTION",
    "SELF_VERIFICATION",
    "REVIEW",
    "FIX_ITERATION",
    "READY_GATE",
    "DONE",
}
REQUIRED_RUN_FILES = [
    "objective.md",
    "requirement_brief.md",
    "acceptance_criteria.md",
    "plan.json",
    "state.json",
]
MARKDOWN_GATE_FILES = [
    "objective.md",
    "requirement_brief.md",
    "acceptance_criteria.md",
]
ALLOWED_PLAN_STATUSES = {
    "draft",
    "in_review",
    "approved",
    "in_progress",
    "blocked",
    "completed",
    "cancelled",
}
REVIEWABLE_PLAN_STATUSES = {
    "in_review",
    "approved",
    "in_progress",
    "completed",
}
APPROVED_PLAN_STATUSES = {
    "approved",
    "in_progress",
    "completed",
}


@dataclass
class RunValidationResult:
    run_name: str
    docs_ready: bool
    plan_reviewed: bool
    execution_ready: bool
    errors: list[str]
    gate_errors: list[str]
    state: dict[str, Any]
    plan: dict[str, Any]


def read_text(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def load_json_file(path: Path, label: str, errors: list[str]) -> dict[str, Any]:
    try:
        payload = json.loads(read_text(path))
    except json.JSONDecodeError as exc:
        errors.append(f"{label} has invalid JSON: {exc}")
        return {}
    if not isinstance(payload, dict):
        errors.append(f"{label} must contain a JSON object")
        return {}
    return payload


def normalize_plan_status(value: Any) -> str:
    return str(value).strip().lower()


def repo_root_for_run(run_dir: Path) -> Path:
    return run_dir.resolve().parents[2]


def list_available_profiles(repo_root: Path) -> list[str]:
    profiles_dir = repo_root / ".harness/phase_profiles"
    if not profiles_dir.is_dir():
        return []
    return sorted(
        path.stem
        for path in profiles_dir.glob("*.yaml")
        if path.is_file() and path.stem.lower() != "readme"
    )


def validate_gate_markdown(path: Path) -> list[str]:
    errors: list[str] = []
    text = read_text(path)

    if "<run-id>" in text or "<timestamp>" in text:
        errors.append(f"{path.name} still contains template placeholders")

    bullet_lines = [
        line.strip()
        for line in text.splitlines()
        if line.strip() and not line.lstrip().startswith("#")
    ]
    if not bullet_lines:
        errors.append(f"{path.name} must not be empty")
        return errors

    for line in bullet_lines:
        if not line.startswith("- "):
            continue
        content = line[2:].strip()
        if re.fullmatch(r".*:\s*", content):
            errors.append(f"{path.name} has an unfilled field: {line}")
            continue
        if re.search(r":\s*`?<[^>]+>`?\s*$", content):
            errors.append(f"{path.name} still contains a placeholder value: {line}")

    return errors


def validate_plan_structure(run_name: str, plan: dict[str, Any], available_profiles: list[str]) -> list[str]:
    errors: list[str] = []

    if plan.get("run_id") != run_name:
        errors.append(f"plan.json run_id must match directory name `{run_name}`")

    for field in ["title", "goal", "selected_phase_profile"]:
        value = plan.get(field)
        if not isinstance(value, str) or not value.strip():
            errors.append(f"plan.json field `{field}` must be a non-empty string")

    selected_profile = plan.get("selected_phase_profile")
    if isinstance(selected_profile, str) and selected_profile.strip():
        if available_profiles and selected_profile not in available_profiles:
            available = ", ".join(available_profiles)
            errors.append(
                f"plan.json selected_phase_profile must be one of the available profiles: {available}"
            )

    current_project_phase = plan.get("current_project_phase")
    if not isinstance(current_project_phase, str) or current_project_phase not in PROJECT_PHASES:
        known = ", ".join(sorted(PROJECT_PHASES))
        errors.append(f"plan.json current_project_phase must be one of: {known}")

    for field in [
        "constraints",
        "steps",
        "verification",
        "phase_outputs",
        "ready_gates",
        "verification_plan",
    ]:
        value = plan.get(field)
        if not isinstance(value, list) or not value:
            errors.append(f"plan.json field `{field}` must be a non-empty list")

    for field in ["assumptions", "risks", "approvals_required", "skipped_phases", "skip_reason"]:
        value = plan.get(field)
        if not isinstance(value, list):
            errors.append(f"plan.json field `{field}` must be a list")

    if isinstance(plan.get("skipped_phases"), list) and plan["skipped_phases"]:
        if not isinstance(plan.get("skip_reason"), list) or not plan["skip_reason"]:
            errors.append("plan.json skip_reason must explain every non-empty skipped_phases list")

    status = normalize_plan_status(plan.get("status"))
    if status not in ALLOWED_PLAN_STATUSES:
        allowed = ", ".join(sorted(ALLOWED_PLAN_STATUSES))
        errors.append(f"plan.json status must be one of: {allowed}")

    return errors


def compute_run_readiness(
    markdown_errors: list[str], plan_errors: list[str], plan: dict[str, Any]
) -> tuple[bool, bool, bool]:
    docs_ready = not markdown_errors and not plan_errors
    plan_reviewed = normalize_plan_status(plan.get("status")) in APPROVED_PLAN_STATUSES
    execution_ready = docs_ready and plan_reviewed
    return docs_ready, plan_reviewed, execution_ready


def collect_run_dirs(runs_root: Path) -> list[Path]:
    if not runs_root.is_dir():
        return []
    return sorted(path for path in runs_root.iterdir() if path.is_dir())


def validate_state_structure(
    run_name: str,
    state: dict[str, Any],
    plan: dict[str, Any],
    available_profiles: list[str],
    docs_ready: bool,
    execution_ready: bool,
    plan_errors: list[str],
    markdown_errors: list[str],
) -> tuple[list[str], list[str]]:
    errors: list[str] = []
    gate_errors: list[str] = []

    project_phase = state.get("project_phase")
    phase_state = state.get("phase_state")

    if not isinstance(project_phase, str) or project_phase not in PROJECT_PHASES:
        known = ", ".join(sorted(PROJECT_PHASES))
        errors.append(f"run `{run_name}`: state.json project_phase must be one of: {known}")

    if not isinstance(phase_state, str) or phase_state not in PHASE_STATES:
        known = ", ".join(sorted(PHASE_STATES))
        errors.append(f"run `{run_name}`: state.json phase_state must be one of: {known}")

    current_role = state.get("current_role")
    if not isinstance(current_role, str) or current_role not in CURRENT_ROLES:
        known = ", ".join(sorted(CURRENT_ROLES))
        errors.append(f"run `{run_name}`: state.json current_role must be one of: {known}")

    current_task_id = state.get("current_task_id")
    if current_task_id is not None and not isinstance(current_task_id, str):
        errors.append(f"run `{run_name}`: state.json current_task_id must be a string or null")

    active_phase_profile = state.get("active_phase_profile")
    if not isinstance(active_phase_profile, str) or not active_phase_profile.strip():
        errors.append(f"run `{run_name}`: state.json active_phase_profile must be a non-empty string")
    elif available_profiles and active_phase_profile not in available_profiles:
        available = ", ".join(available_profiles)
        errors.append(
            f"run `{run_name}`: state.json active_phase_profile must be one of the available profiles: {available}"
        )

    if plan and isinstance(plan.get("selected_phase_profile"), str):
        if active_phase_profile != plan.get("selected_phase_profile"):
            errors.append(
                f"run `{run_name}`: state.json active_phase_profile must match plan.json selected_phase_profile"
            )

    last_gate = state.get("last_gate")
    if last_gate is not None and last_gate not in READY_GATES:
        known = ", ".join(sorted(READY_GATES))
        errors.append(f"run `{run_name}`: state.json last_gate must be one of: {known}, or null")

    last_verdict = state.get("last_verdict")
    if last_verdict is not None and last_verdict not in LAST_VERDICTS:
        known = ", ".join(sorted(LAST_VERDICTS))
        errors.append(f"run `{run_name}`: state.json last_verdict must be one of: {known}, or null")

    retry_count = state.get("retry_count")
    if not isinstance(retry_count, int) or retry_count < 0:
        errors.append(f"run `{run_name}`: state.json retry_count must be a non-negative integer")

    blocked = state.get("blocked")
    block_reason = state.get("block_reason")
    if not isinstance(blocked, bool):
        errors.append(f"run `{run_name}`: state.json blocked must be a boolean")
    if block_reason is not None and not isinstance(block_reason, str):
        errors.append(f"run `{run_name}`: state.json block_reason must be a string or null")

    if blocked is True:
        if phase_state != "BLOCKED":
            errors.append(f"run `{run_name}`: blocked runs must use phase_state `BLOCKED`")
        if not isinstance(block_reason, str) or not block_reason.strip():
            errors.append(f"run `{run_name}`: blocked runs must include a non-empty block_reason")
    if blocked is False:
        if phase_state == "BLOCKED":
            errors.append(f"run `{run_name}`: phase_state `BLOCKED` requires blocked=true")
        if isinstance(block_reason, str) and block_reason.strip():
            errors.append(f"run `{run_name}`: block_reason must be null when blocked=false")

    if phase_state in DOCS_REVIEW_STATES:
        if not docs_ready:
            gate_errors.extend(markdown_errors + plan_errors)
            errors.append(
                f"run `{run_name}`: phase_state `{phase_state}` requires complete docs and a structurally valid plan"
            )
        if normalize_plan_status(plan.get("status")) not in REVIEWABLE_PLAN_STATUSES:
            errors.append(
                f"run `{run_name}`: phase_state `{phase_state}` requires plan status in_review or later"
            )

    if phase_state in EXECUTION_READY_STATES:
        if not execution_ready:
            gate_errors.extend(markdown_errors + plan_errors)
            errors.append(
                f"run `{run_name}`: phase_state `{phase_state}` requires the docs-first execution gate to pass"
            )

    expected_gate = PROJECT_PHASE_GATE_MAP.get(project_phase) if isinstance(project_phase, str) else None
    if phase_state == "READY_GATE":
        if expected_gate is None:
            errors.append(
                f"run `{run_name}`: closeout phases without named gates must not use phase_state `READY_GATE`"
            )
        elif last_gate != expected_gate:
            errors.append(
                f"run `{run_name}`: state.json last_gate must be `{expected_gate}` when phase_state is `READY_GATE`"
            )

    return errors, gate_errors


def validate_run_directory(run_dir: Path, strict_gate: bool = False) -> RunValidationResult:
    run_name = run_dir.name
    repo_root = repo_root_for_run(run_dir)
    available_profiles = list_available_profiles(repo_root)
    errors: list[str] = []
    gate_errors: list[str] = []

    missing_files = [name for name in REQUIRED_RUN_FILES if not (run_dir / name).is_file()]
    for name in missing_files:
        message = f"run `{run_name}` is missing required file: {name}"
        errors.append(message)
        gate_errors.append(message)

    if missing_files:
        return RunValidationResult(
            run_name=run_name,
            docs_ready=False,
            plan_reviewed=False,
            execution_ready=False,
            errors=errors,
            gate_errors=gate_errors,
            state={},
            plan={},
        )

    markdown_errors: list[str] = []
    for name in MARKDOWN_GATE_FILES:
        for issue in validate_gate_markdown(run_dir / name):
            markdown_errors.append(f"run `{run_name}`: {issue}")

    plan_errors: list[str] = []
    state_errors: list[str] = []
    plan = load_json_file(run_dir / "plan.json", f"run `{run_name}` plan.json", errors)
    state = load_json_file(run_dir / "state.json", f"run `{run_name}` state.json", errors)

    if plan:
        for issue in validate_plan_structure(run_name, plan, available_profiles):
            plan_errors.append(f"run `{run_name}`: {issue}")

    docs_ready, plan_reviewed, execution_ready = compute_run_readiness(markdown_errors, plan_errors, plan)

    phase_state = ""
    if state:
        phase_state_value = state.get("phase_state")
        if isinstance(phase_state_value, str):
            phase_state = phase_state_value
        state_error_items, state_gate_items = validate_state_structure(
            run_name,
            state,
            plan,
            available_profiles,
            docs_ready,
            execution_ready,
            plan_errors,
            markdown_errors,
        )
        state_errors.extend(state_error_items)
        gate_errors.extend(state_gate_items)

    if strict_gate:
        errors.extend(markdown_errors)
        errors.extend(plan_errors)
        if not execution_ready:
            gate_errors.extend(markdown_errors + plan_errors)
            errors.append(f"run `{run_name}`: docs-first execution gate has not passed")
    elif phase_state in DOCS_REVIEW_STATES or phase_state in EXECUTION_READY_STATES:
        errors.extend(markdown_errors)
        errors.extend(plan_errors)

    errors.extend(state_errors)

    return RunValidationResult(
        run_name=run_name,
        docs_ready=docs_ready,
        plan_reviewed=plan_reviewed,
        execution_ready=execution_ready,
        errors=errors,
        gate_errors=gate_errors,
        state=state,
        plan=plan,
    )


def validate_run_directories(runs_root: Path) -> list[str]:
    errors: list[str] = []
    for run_dir in collect_run_dirs(runs_root):
        errors.extend(validate_run_directory(run_dir, strict_gate=False).errors)
    return errors
