# Tool Usage Protocol

1. Confirm the task objective and the exact operation needed.
2. Select only from tools listed in `allowed_tools.md`.
3. Respect interface restrictions from `allowed_tools.md` and `tool_registry.yaml`. A CLI-only tool must not be used through MCP or another transport.
4. Prefer lower-risk and read-only actions before any write or high-impact action.
5. If an operation is high risk or marked as requiring confirmation, obtain confirmation before execution.
6. After execution, record the real outcome in the current task report or run artifacts.
7. Do not call unauthorized tools.
8. Do not claim to have run a tool that was not actually run.

This protocol applies to every adapter and every role.
