# Authorized Tools Usage Example

Example only, not current repository history:

1. Obtain explicit approval for the target project's concrete tools.
2. Update `.harness/tools/allowed_tools.md`.
3. Update `.harness/tools/tool_registry.yaml`.
4. Preserve interface restrictions such as CLI-only usage when applicable.
5. Re-run `python scripts/check_harness.py`.

Current template example:

- `agent-browser` is authorized only through the local CLI.
- `agent-browser` must not be added to MCP configuration.
