#!/usr/bin/env python3
"""Validate the Coding Harness template structure and key invariants."""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path


REQUIRED_DIRS = [
    ".harness",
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
    ".cursor/rules/harness.mdc",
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
    if (root / ".harness/bootstrap_record.json").exists():
        error("Template repository must not contain .harness/bootstrap_record.json", errors)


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
    validate_markdown_nonempty(root, errors)
    validate_json_files(root, errors)
    _, registry_tools = validate_yaml_files(root, errors)
    validate_adapter_refs(root, errors)
    validate_allowed_tools_alignment(root, registry_tools, errors)
    validate_template_repo_state(root, errors)
    validate_tool_specific_constraints(root, registry_tools, errors)

    if errors:
        print("Harness check failed:")
        for item in errors:
            print(f"- {item}")
        return 1

    print("Harness check passed.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
