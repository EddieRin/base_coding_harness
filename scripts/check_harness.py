#!/usr/bin/env python3
"""Validate the Coding Harness template structure and key invariants."""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

from harness_run_validation import validate_run_directories


REQUIRED_DIRS = [
    ".harness",
    ".harness/phase_profiles",
    ".harness/tools",
    ".harness/memory",
    ".harness/workflows",
    ".harness/runs",
    ".codex",
    ".claude",
    ".cursor/rules",
    "docs",
    "templates",
    "scripts",
    "examples",
]

REQUIRED_FILES = [
    "AGENTS.md",
    "CLAUDE.md",
    "PLANS.md",
    ".harness/protocol.md",
    ".harness/state_machine.md",
    ".harness/bootstrap.md",
    ".harness/tools/allowed_tools.md",
    ".harness/tools/prohibited_tools.md",
    ".harness/tools/tool_policy.md",
    ".harness/tools/tool_registry.yaml",
    ".harness/tools/tool_usage_protocol.md",
    ".harness/tools/tool_risk_matrix.md",
    ".harness/tools/mcp_servers.example.json",
    ".codex/README.md",
    ".claude/README.md",
    ".claude/commands/harness-bootstrap.md",
    ".claude/commands/harness-plan.md",
    ".claude/commands/harness-review.md",
    ".claude/commands/harness-retrospective.md",
    ".claude/commands/harness-tools.md",
    ".claude/commands/harness-verify.md",
    ".cursor/rules/harness.mdc",
    "scripts/check_docs_first.py",
    "scripts/harness_run_validation.py",
    "templates/bootstrap/bootstrap_manifest.example.json",
    "templates/tools/tool_registry.template.yaml",
]

MARKDOWN_LINK_RE = re.compile(r"\[[^\]]+\]\(([^)]+)\)")
FENCE_RE = re.compile(r"^```")
REQUIRED_TOOL_FIELDS = {
    "id",
    "name",
    "category",
    "adapter",
    "access_level",
    "risk_level",
    "default_enabled",
    "requires_confirmation",
    "read_only_supported",
    "allowed_scopes",
    "denied_scopes",
    "common_commands",
    "verification_commands",
    "notes",
}

CLAUDE_RESERVED_COMMAND_NAMES = {
    "add-dir",
    "agents",
    "bug",
    "clear",
    "compact",
    "config",
    "cost",
    "doctor",
    "help",
    "init",
    "login",
    "logout",
    "mcp",
    "memory",
    "model",
    "permissions",
    "plan",
    "pr_comments",
    "review",
    "status",
    "statusline",
    "terminal-setup",
    "vim",
}
REQUIRED_PHASE_PROFILE_FILES = [
    ".harness/phase_profiles/default.yaml",
    ".harness/phase_profiles/ui_feature.yaml",
    ".harness/phase_profiles/backend_feature.yaml",
    ".harness/phase_profiles/bugfix.yaml",
    ".harness/phase_profiles/docs_only.yaml",
    ".harness/phase_profiles/llm_data_task.yaml",
]
OLD_GLOBAL_LIFECYCLE = (
    "INTAKE -> CONTEXT_GATHERING -> PLANNING -> PLAN_REVIEW -> DOCS_READY_GATE -> "
    "EXECUTION -> SELF_VERIFICATION -> REVIEW -> FIX_ITERATION -> RETROSPECTIVE -> ARCHIVE"
)
PHASE_INTERNAL_LIFECYCLE = (
    "INTAKE -> CONTEXT_GATHERING -> PLANNING -> PLAN_REVIEW -> EXECUTION -> "
    "SELF_VERIFICATION -> REVIEW -> FIX_ITERATION -> READY_GATE -> DONE"
)


def error(message: str, errors: list[str]) -> None:
    errors.append(message)


def read_text(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def strip_code_fences(text: str) -> str:
    lines = []
    in_fence = False
    for line in text.splitlines():
        if FENCE_RE.match(line.strip()):
            in_fence = not in_fence
            continue
        if not in_fence:
            lines.append(line)
    return "\n".join(lines)


def parse_tool_registry(path: Path) -> tuple[int, list[dict[str, str]]]:
    text = read_text(path)
    version: int | None = None
    saw_tools = False
    tools: list[dict[str, str]] = []
    current: dict[str, str] | None = None

    for raw_line in text.splitlines():
        stripped = raw_line.strip()
        if not stripped or stripped.startswith("#"):
            continue
        if stripped.startswith("version:"):
            value = stripped.split(":", 1)[1].strip()
            try:
                version = int(value)
            except ValueError as exc:
                raise ValueError(f"{path}: invalid version value {value!r}") from exc
            continue
        if stripped == "tools: []":
            saw_tools = True
            if current:
                tools.append(current)
                current = None
            continue
        if stripped == "tools:":
            saw_tools = True
            continue
        if not saw_tools:
            continue
        if re.match(r"^\s*-\s+", raw_line):
            if current:
                tools.append(current)
            current = {}
            content = re.sub(r"^\s*-\s+", "", raw_line, count=1)
            if ":" in content:
                key, value = content.split(":", 1)
                current[key.strip()] = value.strip()
            continue
        if current is not None and re.match(r"^\s+[A-Za-z0-9_]+:", raw_line):
            key, value = stripped.split(":", 1)
            current[key.strip()] = value.strip()

    if current:
        tools.append(current)

    if version is None:
        raise ValueError(f"{path}: missing version")
    if not saw_tools:
        raise ValueError(f"{path}: missing tools declaration")

    for tool in tools:
        missing = REQUIRED_TOOL_FIELDS - set(tool)
        if missing:
            missing_text = ", ".join(sorted(missing))
            raise ValueError(f"{path}: tool entry missing fields: {missing_text}")

    return version, tools


def validate_required_paths(root: Path, errors: list[str]) -> None:
    for relative in REQUIRED_DIRS:
        path = root / relative
        if not path.is_dir():
            error(f"Missing required directory: {relative}", errors)
    for relative in REQUIRED_FILES:
        path = root / relative
        if not path.is_file():
            error(f"Missing required file: {relative}", errors)


def validate_phased_state_machine_files(root: Path, errors: list[str]) -> None:
    state_machine = root / ".harness/state_machine.md"
    if not state_machine.is_file() or not read_text(state_machine).strip():
        error(".harness/state_machine.md must exist and be non-empty", errors)

    for relative in REQUIRED_PHASE_PROFILE_FILES:
        path = root / relative
        if not path.is_file() or not read_text(path).strip():
            error(f"{relative} must exist and be non-empty", errors)


def validate_template_state(root: Path, errors: list[str]) -> None:
    state_path = root / "templates/run/state.json"
    if not state_path.is_file():
        error("Missing required file: templates/run/state.json", errors)
        return

    try:
        payload = json.loads(read_text(state_path))
    except json.JSONDecodeError as exc:
        error(f"templates/run/state.json must contain valid JSON: {exc}", errors)
        return

    for field in ["project_phase", "phase_state", "active_phase_profile"]:
        if field not in payload:
            error(f"templates/run/state.json must contain `{field}`", errors)


def validate_state_schema_structure(root: Path, errors: list[str]) -> None:
    schema_path = root / ".harness/state_schema.json"
    if not schema_path.is_file():
        error("Missing required file: .harness/state_schema.json", errors)
        return

    try:
        payload = json.loads(read_text(schema_path))
    except json.JSONDecodeError as exc:
        error(f".harness/state_schema.json must contain valid JSON: {exc}", errors)
        return

    properties = payload.get("properties")
    if not isinstance(properties, dict):
        error(".harness/state_schema.json must define object properties", errors)
        return

    for field in ["project_phase", "phase_state"]:
        entry = properties.get(field)
        if not isinstance(entry, dict):
            error(f".harness/state_schema.json must define `{field}`", errors)
            continue
        enum_values = entry.get("enum")
        if not isinstance(enum_values, list) or not enum_values:
            error(f".harness/state_schema.json must define a non-empty enum for `{field}`", errors)


def validate_lifecycle_model(root: Path, errors: list[str]) -> None:
    lifecycle_text = read_text(root / ".harness/lifecycle.md")
    lowered = lifecycle_text.lower()

    if OLD_GLOBAL_LIFECYCLE in lifecycle_text:
        error(".harness/lifecycle.md must not describe the old lifecycle as the unique global flow", errors)
    if PHASE_INTERNAL_LIFECYCLE not in lifecycle_text:
        error(".harness/lifecycle.md must document the phase-internal lifecycle chain", errors)
    if "not the global project flow" not in lowered:
        error(".harness/lifecycle.md must state that phase_state is not the global project flow", errors)


def validate_state_machine_references(root: Path, errors: list[str]) -> None:
    agents_text = read_text(root / "AGENTS.md")
    if ".harness/state_machine.md" not in agents_text:
        error("AGENTS.md must reference .harness/state_machine.md", errors)

    plans_text = read_text(root / "PLANS.md")
    if "phase_profile" not in plans_text and "active_phase_profile" not in plans_text:
        error("PLANS.md must reference phase_profile or active_phase_profile", errors)


def validate_markdown_nonempty(root: Path, errors: list[str]) -> None:
    for path in sorted(root.rglob("*.md")):
        if path.is_file() and not read_text(path).strip():
            error(f"Empty Markdown file: {path.relative_to(root)}", errors)


def validate_json_files(root: Path, errors: list[str]) -> None:
    for path in sorted(root.rglob("*.json")):
        if not path.is_file():
            continue
        try:
            json.loads(read_text(path))
        except json.JSONDecodeError as exc:
            error(f"Invalid JSON in {path.relative_to(root)}: {exc}", errors)


def validate_yaml_files(root: Path, errors: list[str]) -> tuple[int | None, list[dict[str, str]]]:
    for path in sorted(list(root.rglob("*.yaml")) + list(root.rglob("*.yml"))):
        if path.is_file() and not read_text(path).strip():
            error(f"Empty YAML file: {path.relative_to(root)}", errors)

    registry_path = root / ".harness/tools/tool_registry.yaml"
    if not registry_path.is_file():
        return None, []

    try:
        version, tools = parse_tool_registry(registry_path)
    except ValueError as exc:
        error(str(exc), errors)
        return None, []

    if version != 1:
        error("tool_registry.yaml must use version 1", errors)
    return version, tools


def validate_adapter_refs(root: Path, errors: list[str]) -> None:
    claude_entry = read_text(root / "CLAUDE.md")
    if "AGENTS.md" not in claude_entry:
        error("CLAUDE.md must reference AGENTS.md", errors)
    if ".harness/tools/allowed_tools.md" not in claude_entry:
        error("CLAUDE.md must reference .harness/tools/allowed_tools.md", errors)

    for relative in [
        ".codex/README.md",
        ".claude/README.md",
        ".cursor/rules/harness.mdc",
    ]:
        text = read_text(root / relative)
        if ".harness/protocol.md" not in text:
            error(f"{relative} must reference .harness/protocol.md", errors)
        if ".harness/tools/allowed_tools.md" not in text:
            error(f"{relative} must reference .harness/tools/allowed_tools.md", errors)


def validate_claude_commands(root: Path, errors: list[str]) -> None:
    commands_dir = root / ".claude/commands"
    if not commands_dir.is_dir():
        error("Missing required directory: .claude/commands", errors)
        return

    command_names = {path.stem for path in commands_dir.rglob("*.md") if path.is_file()}
    for name in sorted(command_names):
        if name in CLAUDE_RESERVED_COMMAND_NAMES:
            error(
                f".claude/commands/{name}.md conflicts with a Claude built-in or reserved mode name",
                errors,
            )


def validate_allowed_tools_alignment(
    root: Path, registry_tools: list[dict[str, str]], errors: list[str]
) -> None:
    allowed_path = root / ".harness/tools/allowed_tools.md"
    allowed_raw = read_text(allowed_path)
    allowed_text = strip_code_fences(allowed_raw)

    if not registry_tools:
        if "no concrete tools" not in allowed_text.lower():
            error(
                "allowed_tools.md must clearly state that no concrete tools are pre-authorized when the registry is empty",
                errors,
            )
        suspicious_patterns = [
            r"^##\s+Tool\b",
            r"^- Tool ID:",
            r"^- Name:",
        ]
        for pattern in suspicious_patterns:
            if re.search(pattern, allowed_text, flags=re.MULTILINE):
                error(
                    "allowed_tools.md appears to contain concrete tool entries while tool_registry.yaml is empty",
                    errors,
                )
                break
        return

    lower_allowed = allowed_raw.lower()
    for tool in registry_tools:
        tool_id = tool.get("id", "").strip().lower()
        name = tool.get("name", "").strip().lower()
        if tool_id and tool_id not in lower_allowed and name and name not in lower_allowed:
            error(
                f"allowed_tools.md does not mention tool_registry entry: {tool.get('id', '<missing-id>')}",
                errors,
            )


def validate_template_repo_state(root: Path, errors: list[str]) -> None:
    record_path = root / ".harness/bootstrap_record.json"
    if not record_path.exists():
        return

    try:
        payload = json.loads(read_text(record_path))
    except json.JSONDecodeError as exc:
        error(f"Invalid JSON in {record_path.relative_to(root)}: {exc}", errors)
        return

    target = payload.get("target")
    if not isinstance(target, str) or not target.strip():
        error("bootstrap_record.json must contain a non-empty target path", errors)
        return

    if Path(target).resolve() != root.resolve():
        error(
            "Template repository must not contain .harness/bootstrap_record.json unless it is the recorded bootstrap target",
            errors,
        )


def has_registry_tool(registry_tools: list[dict[str, str]], name: str) -> bool:
    target = name.strip().lower()
    for tool in registry_tools:
        if tool.get("id", "").strip().lower() == target:
            return True
        if tool.get("name", "").strip().lower() == target:
            return True
    return False


def validate_tool_specific_constraints(
    root: Path, registry_tools: list[dict[str, str]], errors: list[str]
) -> None:
    if has_registry_tool(registry_tools, "agent-browser"):
        install_script = root / "scripts/install_agent_browser_cli.sh"
        if not install_script.is_file():
            error(
                "scripts/install_agent_browser_cli.sh must exist when agent-browser is authorized",
                errors,
            )
        elif not install_script.read_text(encoding="utf-8").strip():
            error("scripts/install_agent_browser_cli.sh must be non-empty", errors)

        allowed_text = read_text(root / ".harness/tools/allowed_tools.md").lower()
        registry_text = read_text(root / ".harness/tools/tool_registry.yaml").lower()
        mcp_text = read_text(root / ".harness/tools/mcp_servers.example.json").lower()

        if "cli" not in allowed_text or "mcp" not in allowed_text:
            error(
                "allowed_tools.md must describe agent-browser as CLI-only and not via MCP",
                errors,
            )
        if "adapter: cli" not in registry_text:
            error("tool_registry.yaml must declare agent-browser with adapter: cli", errors)
        if "agent-browser" in mcp_text:
            error(
                "agent-browser is CLI-only and must not appear in mcp_servers.example.json",
                errors,
            )


def main() -> int:
    root = Path(__file__).resolve().parent.parent
    errors: list[str] = []

    validate_required_paths(root, errors)
    validate_phased_state_machine_files(root, errors)
    validate_markdown_nonempty(root, errors)
    validate_json_files(root, errors)
    validate_template_state(root, errors)
    validate_state_schema_structure(root, errors)
    _, registry_tools = validate_yaml_files(root, errors)
    validate_lifecycle_model(root, errors)
    validate_state_machine_references(root, errors)
    validate_adapter_refs(root, errors)
    validate_claude_commands(root, errors)
    validate_allowed_tools_alignment(root, registry_tools, errors)
    validate_template_repo_state(root, errors)
    validate_tool_specific_constraints(root, registry_tools, errors)
    errors.extend(validate_run_directories(root / ".harness/runs"))

    if errors:
        print("Harness check failed:")
        for item in errors:
            print(f"- {item}")
        return 1

    print("Harness check passed.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
