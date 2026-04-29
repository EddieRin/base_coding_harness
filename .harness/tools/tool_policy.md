# Tool Policy

1. Only user-specified tools may be integrated into this harness.
2. Any tool not listed in `allowed_tools.md` is prohibited by default.
3. Agents must not expand the tool list on their own.
4. Agents must not auto-install unauthorized tools.
5. Agents must not create unauthorized tool configuration.
6. Agents must not place unauthorized tools into examples, defaults, hooks, skills, or recommendation lists.
7. High-risk operations must explain scope and impact and wait for confirmation when confirmation is required.
8. Tool execution results must be recorded truthfully in the current task report and must never be fabricated.
9. This template repository must not record the current tool-integration work in `.harness/memory/`.
10. If a tool is authorized only through one interface, agents must not re-expose it through another interface.
11. `agent-browser` is authorized only as a CLI tool and must not be integrated through MCP in this harness.
