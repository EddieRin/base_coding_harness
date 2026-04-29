# Tool Integration

This harness allows tool integration only when the user explicitly authorizes the tool set. That constraint keeps agents from silently widening their execution surface.

## Why Authorization Is Explicit

- Tool choice changes the operational risk of the repository.
- Different projects have different compliance, data, and deployment boundaries.
- Shared adapters stay simpler when the tool contract is centralized instead of duplicated.

## How To Fill `allowed_tools.md`

- Keep the file empty until explicit authorization exists.
- Add one entry per approved tool in the real project.
- Keep the description focused on scope, access level, and approval rules.

## How To Fill `tool_registry.yaml`

- Mirror only the tools listed in `allowed_tools.md`.
- Provide the required metadata fields for each approved tool.
- Keep the registry empty when no tools are authorized.

## Handling Unauthorized Tools

- Treat any unlisted tool as prohibited.
- Do not add it to commands, hooks, skills, examples, or adapters.
- Do not create configuration for it.
- If a future project may need it, record the question in that project's run artifacts rather than auto-integrating it here.

## Enabling Tools In A New Project

1. Approve the concrete tool list.
2. Update `allowed_tools.md`.
3. Update `tool_registry.yaml`.
4. Update the risk matrix.
5. Re-run `python scripts/check_harness.py`.

## Default Template Position

This template currently pre-authorizes `agent-browser` as a CLI-only browser automation tool. It does not preconfigure any MCP server for `agent-browser`.

## Interface Restrictions

- If a tool is authorized only through one transport, keep that restriction explicit in both `allowed_tools.md` and `tool_registry.yaml`.
- For this template, `agent-browser` may be invoked only as a shell CLI such as `agent-browser open <url>`.
- Do not add `agent-browser` to MCP configuration, adapter-local MCP examples, or hidden startup hooks.
