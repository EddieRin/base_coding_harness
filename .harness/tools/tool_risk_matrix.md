# Tool Risk Matrix

Only tools listed in `allowed_tools.md` may be evaluated here.

## Current Status

| Tool ID | Risk Level | Primary Risks | Confirmation Required | Notes |
| --- | --- | --- | --- | --- |
| `agent-browser` | `high` | External site mutations, credential handling, session leakage, downloads, and unintended browser-side effects | `Yes` for state-changing or credential-bearing flows | CLI-only. Not permitted through MCP. Prefer snapshot, get, and screenshot flows before any mutating action. |

## Future Matrix Template

Example placeholder only, not current repository history:

| Tool ID | Risk Level | Primary Risks | Confirmation Required | Notes |
| --- | --- | --- | --- | --- |
| `<tool-id>` | `<low|medium|high>` | `<scope summary>` | `<true|false>` | `<notes>` |
