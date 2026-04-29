# Allowed Tools

## Current Status

Current template explicitly authorizes one concrete tool.

- `agent-browser` is authorized for local CLI usage.
- `agent-browser` must not be configured, exposed, or consumed through MCP in this harness.
- Future projects may add more tools only after explicit user authorization.
- Adapters must not infer, install, or recommend tools that are not listed here.

## Authorized Tool

- Tool ID: `agent-browser`
- Name: `agent-browser`
- Category: browser automation CLI
- Adapter: local CLI invocation only
- Access Level: high-impact
- Default Enabled: `false`
- Requires Confirmation: `true` for state-changing, credential-bearing, or externally mutating workflows
- Notes: Use `agent-browser ...` shell commands only. Do not add it to `.harness/tools/mcp_servers.example.json`. Do not commit auth state, session tokens, or downloaded secrets into the repository.

## Update Rule

To authorize a tool in a real project:

1. Obtain explicit user approval.
2. Add the tool to this file.
3. Add the same tool to `tool_registry.yaml`.
4. Sync all adapters so they reference the shared policy instead of local lists.

## Future Entry Template

Example placeholder only, not current repository history:

```md
## Tool Entry

- Tool ID: <tool-id>
- Name: <display-name>
- Category: <category>
- Adapter: <adapter-or-integration-surface>
- Access Level: <read-only|limited-write|high-impact>
- Default Enabled: <true|false>
- Requires Confirmation: <true|false>
- Notes: <usage notes and scope boundaries>
```
