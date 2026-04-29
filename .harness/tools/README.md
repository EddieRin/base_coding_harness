# Tool Governance

This directory is the only tool integration protocol layer in the harness.

Current authorized tool set:

- `agent-browser`, via CLI only
- no MCP tool integrations are preconfigured for it

Use these files in order:

1. `allowed_tools.md`
2. `tool_policy.md`
3. `tool_usage_protocol.md`
4. `tool_registry.yaml`
5. `tool_risk_matrix.md`
6. `prohibited_tools.md`

Adapters must reference this directory instead of maintaining separate tool allowlists.
