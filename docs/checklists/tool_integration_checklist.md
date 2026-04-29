# Tool Integration Checklist

- Is there an explicit user-authorized tool list?
- Does `allowed_tools.md` list only authorized tools?
- Does `tool_registry.yaml` match `allowed_tools.md`?
- Are transport restrictions preserved, such as CLI-only tools not being added through MCP?
- Are there no unauthorized MCP settings, hooks, or automation commands?
- Has the tool-integration work stayed out of template memory files?
- Was `python scripts/check_harness.py` run?
